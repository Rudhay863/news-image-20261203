#!/usr/bin/env python3
"""news-image-20261203: one image summing up Thursday 3 December 2026.

Pure Python 3.13 standard library only. Draws a newspaper front page
(masthead + date, one lead story, six panel stories, a footer strip) with
a hand-written 5x7 bitmap font and a zlib+struct PNG encoder, and writes
it to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).

Deterministic: no randomness, no clock, no network. Two runs produce
identical bytes.
"""

import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 230)
INK = (17, 17, 17)
RED = (176, 30, 36)
BLUE = (29, 78, 137)
TEAL = (14, 116, 110)
GREEN = (31, 111, 63)
PURPLE = (94, 53, 130)
ORANGE = (196, 96, 20)
GREY = (110, 105, 92)
LIGHT = (232, 226, 210)
SKY = (214, 228, 240)
NIGHT = (24, 42, 74)
GOLD = (233, 196, 84)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 characters, '#' = ink.
FONT = {
    "A": (" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "B": ("#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "),
    "C": (" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"),
    "D": ("#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "),
    "E": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"),
    "F": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "),
    "G": (" ####", "#    ", "#    ", "# ###", "#   #", "#   #", " ### "),
    "H": ("#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "I": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "#####"),
    "J": ("  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "),
    "K": ("#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"),
    "L": ("#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"),
    "M": ("#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"),
    "N": ("#   #", "##  #", "##  #", "# # #", "#  ##", "#  ##", "#   #"),
    "O": (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "P": ("#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "),
    "Q": (" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"),
    "R": ("#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"),
    "S": (" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "),
    "T": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    "U": ("#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "V": ("#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "),
    "W": ("#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"),
    "X": ("#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"),
    "Y": ("#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "),
    "Z": ("#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"),
    "0": (" ### ", "#  ##", "# # #", "##  #", "#   #", "#   #", " ### "),
    "1": ("  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    "2": (" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"),
    "3": ("#### ", "    #", "    #", " ### ", "    #", "    #", "#### "),
    "4": ("   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "),
    "5": ("#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "),
    "6": (" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "),
    "7": ("#####", "    #", "   # ", "   # ", "  #  ", "  #  ", "  #  "),
    "8": (" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "),
    "9": (" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "),
    " ": ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
    ".": ("     ", "     ", "     ", "     ", "     ", " ##  ", " ##  "),
    ",": ("     ", "     ", "     ", "     ", " ##  ", " ##  ", " #   "),
    "-": ("     ", "     ", "     ", "#####", "     ", "     ", "     "),
    ":": ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", "     "),
    "'": ("  #  ", "  #  ", "  #  ", "     ", "     ", "     ", "     "),
    "(": ("   ##", "  #  ", " #   ", " #   ", " #   ", "  #  ", "   ##"),
    ")": ("##   ", "  #  ", "   # ", "   # ", "   # ", "  #  ", "##   "),
    "!": ("  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "),
    "?": (" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "),
    "%": ("##  #", "## # ", "   # ", "  #  ", " #   ", "# ## ", "#  ##"),
    "$": ("  #  ", " ####", "# #  ", " ### ", "  # #", "#### ", "  #  "),
    "&": (" ##  ", "#  # ", "#  # ", " #   ", "# # #", "#  # ", " ## #"),
    "/": ("    #", "    #", "   # ", "  #  ", " #   ", "#    ", "#    "),
    "+": ("     ", "  #  ", "  #  ", "#####", "  #  ", "  #  ", "     "),
    "=": ("     ", "     ", "#####", "     ", "#####", "     ", "     "),
    "|": ("  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
}
BLANK = ("     ",) * 7


def glyph(ch):
    return FONT.get(ch.upper(), BLANK)


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x, y, w, c, t=1):
        self.fill_rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill_rect(x, y, t, h, c)

    def rect(self, x, y, w, h, c, t=1):
        self.hline(x, y, w, c, t)
        self.hline(x, y + h - t, w, c, t)
        self.vline(x, y, h, c, t)
        self.vline(x + w - t, y, h, c, t)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def ring(self, cx, cy, r, c, t=2):
        for yy in range(cy - r - 1, cy + r + 2):
            for xx in range(cx - r - 1, cx + r + 2):
                d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
                if abs(d - r) <= t / 2:
                    self.set(xx, yy, c)

    # -- text -------------------------------------------------------------
    def text_w(self, s, scale):
        return len(s) * 6 * scale

    def draw_text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            g = glyph(ch)
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row[col] == "#":
                        self.fill_rect(cx + col * scale, y + r * scale,
                                       scale, scale, c)
            cx += 6 * scale
        return cx

    def text_center(self, cx, y, s, scale, c):
        self.draw_text(cx - self.text_w(s, scale) // 2, y, s, scale, c)

    def wrap(self, text, max_w, scale):
        words = text.split(" ")
        lines, cur = [], ""
        for w in words:
            trial = (cur + " " + w).strip()
            if self.text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, text, max_w, scale, c, leading=None):
        lh = leading or int(7 * scale * 1.35)
        yy = y
        for ln in self.wrap(text, max_w, scale):
            self.draw_text(x, yy, ln, scale, c)
            yy += lh
        return yy


# ---------------------------------------------------------------- icons
def icon_bars(cv, x, y, s, c):
    # bar chart
    hs = (s * 4 // 10, s * 7 // 10, s)
    bw = s // 4
    for i, h in enumerate(hs):
        cv.fill_rect(x + i * (bw + 2), y + s - h, bw, h, c)


def icon_shield(cv, x, y, s, c):
    # shield outline with a check mark
    top, bot = y + 2, y + s - 2
    mid = y + s * 2 // 3
    cv.line(x + 4, top, x + s - 4, top, c)
    cv.line(x + 4, top, x + 4, mid, c)
    cv.line(x + s - 4, top, x + s - 4, mid, c)
    cv.line(x + 4, mid, x + s // 2, bot, c)
    cv.line(x + s - 4, mid, x + s // 2, bot, c)
    cv.line(x + s // 4, y + s // 2, x + s // 2 - 2, y + s * 2 // 3, c)
    cv.line(x + s // 2 - 2, y + s * 2 // 3, x + s * 3 // 4, y + s // 3, c)


def icon_waves(cv, x, y, s, c):
    for r in range(3):
        yy = y + 6 + r * (s // 3)
        prev = None
        for xx in range(x, x + s, 4):
            yv = yy + (3 if ((xx - x) // 8) % 2 == 0 else -3)
            if prev is not None:
                cv.line(prev[0], prev[1], xx, yv, c)
            prev = (xx, yv)


def icon_ball(cv, x, y, s, c):
    cv.ring(x + s // 2, y + s // 2, s // 2 - 2, c, 3)
    cv.fill_rect(x + s // 2 - 2, y + s // 2 - 2, 4, 4, c)
    for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        cv.line(x + s // 2, y + s // 2,
                x + s // 2 + a * (s // 3), y + s // 2 + b * (s // 3), c)


def icon_satellite(cv, x, y, s, c):
    # body diamond, two solar panels, antenna line
    cx, cy = x + s // 2, y + s // 2
    cv.fill_rect(cx - 5, cy - 5, 10, 10, c)
    cv.line(cx - 5, cy, x + 2, y + 2, c)
    cv.line(cx + 5, cy, x + s - 2, y + s - 2, c)
    cv.fill_rect(x, y, 10, 8, c)
    cv.fill_rect(x + s - 10, y + s - 8, 10, 8, c)


def icon_crown(cv, x, y, s, c):
    cv.fill_rect(x, y + s // 2, s, s // 2, c)
    for i in range(3):
        px = x + i * (s // 3)
        cv.fill_rect(px, y + s // 4, s // 4, s // 4, c)


# ---------------------------------------------------------------- lead art
def draw_skyline(cv, x, y, w, h):
    """Night skyline of Riyadh with an interception burst above it."""
    cv.fill_rect(x, y, w, h, NIGHT)
    # stars
    for sx, sy in ((12, 14), (48, 30), (90, 10), (140, 26), (190, 12),
                   (240, 34), (280, 16), (40, 52), (170, 44), (225, 52)):
        cv.fill_rect(x + sx, y + sy, 3, 3, GOLD)
    # moon
    cv.disc(x + w - 52, y + 34, 16, (240, 238, 220))
    cv.disc(x + w - 58, y + 30, 13, NIGHT)
    # burst: interception flash above the tallest tower
    bx, by = x + w // 2 - 20, y + 46
    for dx, dy, ln in ((-1, -1, 34), (1, -1, 30), (-1, 1, 26), (1, 1, 32),
                       (0, -1, 38), (0, 1, 24), (-1, 0, 36), (1, 0, 34)):
        cv.line(bx, by, bx + dx * ln, by + dy * ln, GOLD)
        cv.line(bx, by, bx + dx * (ln - 8), by + dy * (ln - 8), (255, 220, 120))
    cv.disc(bx, by, 10, (255, 214, 90))
    cv.disc(bx, by, 5, (255, 240, 180))
    # smoke puffs drifting from the burst
    for sx, sy, r in ((bx - 46, by + 26, 9), (bx - 60, by + 40, 12),
                      (bx + 52, by + 30, 10), (bx + 70, by + 46, 13)):
        cv.disc(x + (sx - x), y + (sy - y), r, (150, 150, 158))
    # buildings
    base = y + h
    towers = [(0, 56, 96), (62, 52, 132), (120, 58, 74),
              (184, 52, 116), (242, 58, 150)]
    for tx, tw, th in towers:
        cv.fill_rect(x + tx, base - th, tw, th, (10, 20, 40))
        cv.rect(x + tx, base - th, tw, th, (60, 80, 120), 2)
        for wy in range(base - th + 12, base - 10, 18):
            for wx in range(x + tx + 10, x + tx + tw - 8, 16):
                if ((wx * 7 + wy * 13) % 5) < 2:
                    cv.fill_rect(wx, wy, 6, 8, GOLD)
    # ground line
    cv.hline(x, base - 2, w, (60, 80, 120), 3)


# ---------------------------------------------------------------- layout
def draw_panel(cv, x, y, w, h, accent, kicker, headline, body, icon):
    cv.fill_rect(x, y, w, h, (255, 255, 255))
    cv.rect(x, y, w, h, INK, 2)
    cv.fill_rect(x, y, w, 6, accent)
    icon(cv, x + w - 48, y + 13, 30, accent)
    cv.draw_text(x + 14, y + 16, kicker, 2, accent)
    hy = y + 44
    for ln in cv.wrap(headline, w - 28, 3):
        cv.draw_text(x + 14, hy, ln, 3, INK)
        hy += 30
    body_lines = cv.wrap(body, w - 28, 2)
    body_end = hy + 6 + len(body_lines) * 19
    assert body_end <= y + h - 6, f"panel {kicker!r} overflows: {body_lines}"
    cv.para(x + 14, hy + 6, body, w - 28, 2, (40, 40, 40), leading=19)


def render():
    cv = Canvas(W, H, PAPER)
    cv.rect(14, 14, W - 28, H - 28, INK, 3)

    # masthead
    cv.text_center(W // 2, 36, "THE WORLD TODAY", 7, INK)
    cv.hline(48, 98, W - 96, INK, 2)
    cv.text_center(W // 2, 108, "THURSDAY 3 DECEMBER 2026", 3, RED)
    cv.hline(48, 138, W - 96, INK, 2)
    cv.hline(48, 144, W - 96, INK, 1)

    # ---- lead story
    lx, ly, lw, lh = 32, 156, W - 64, 250
    cv.fill_rect(lx, ly, lw, lh, (255, 255, 255))
    cv.rect(lx, ly, lw, lh, INK, 2)
    cv.fill_rect(lx, ly, lw, 6, RED)
    cv.draw_text(lx + 16, ly + 18, "MIDDLE EAST  |  LEAD STORY", 2, RED)
    cv.draw_text(lx + 16, ly + 46, "MISSILE DEBRIS", 5, INK)
    cv.draw_text(lx + 16, ly + 88, "HITS RIYADH TOWER", 5, INK)
    cv.para(lx + 16, ly + 138,
            "A Houthi cruise missile was intercepted over the Saudi "
            "capital early today. Debris fell on an office tower in the "
            "Olaya district, injuring four people as sirens sounded "
            "across the city centre.",
            600, 2, (40, 40, 40), leading=19)
    cv.draw_text(lx + 16, ly + 222, "4 INJURED  |  1 TOWER HIT  |  02:00 LOCAL",
                 2, RED)
    draw_skyline(cv, lx + 640, ly + 16, 300, 218)

    # ---- section label
    cv.text_center(W // 2, 418, "THE WORLD IN BRIEF", 2, INK)
    cv.hline(48, 426, 330, INK, 1)
    cv.hline(W - 48 - 330, 426, 330, INK, 1)

    # ---- grid of six panels
    px, py = 32, 444
    pw, ph, gap = 464, 152, 16
    panels = [
        (BLUE, "UNITED STATES",
         "TRUMP'S $1.5TN BUDGET",
         "President seeks record military spending, citing China. "
         "Pentagon: Beijing tested a space weapon.", icon_bars),
        (RED, "BRITAIN",
         "HARRY AND MEGHAN DENIED",
         "Home Office rules current security 'proportionate' after the "
         "Sussexes' return to the UK in August.",
         icon_shield),
        (GREEN, "MARKETS",
         "SALESFORCE SLIDES 11%",
         "Shares fall on a weak outlook. Nvidia's chief faces senators "
         "over AI chips reaching China.",
         icon_bars),
        (TEAL, "MIGRATION",
         "50 DEAD IN BOAT DISASTER",
         "Dozens more missing after a migrant boat capsizes off "
         "Mauritania. The toll is unclear.",
         icon_waves),
        (ORANGE, "SPORT",
         "CHELSEA WIN; GUKESH DRAW",
         "Two stoppage-time goals beat Palace 2-1. Gukesh draws Game 7; "
         "Sindarov leads by two.",
         icon_ball),
        (PURPLE, "SCIENCE",
         "NASA TRACKS EL NINO",
         "Satellites detect Kelvin waves lifting sea levels along "
         "Southern California during a strong El Nino.",
         icon_satellite),
    ]
    for i, (accent, kicker, head, body, icon) in enumerate(panels):
        x = px + (i % 2) * (pw + gap)
        y = py + (i // 2) * (ph + gap)
        draw_panel(cv, x, y, pw, ph, accent, kicker, head, body, icon)

    # ---- footer strip
    fy = py + 3 * ph + 2 * gap + 12
    cv.fill_rect(32, fy, W - 64, 40, LIGHT)
    cv.rect(32, fy, W - 64, 40, INK, 1)
    cv.para(44, fy + 6,
            "ALSO TODAY: US SUPREME COURT WEIGHS STATE ASSAULT-RIFLE "
            "BANS | OSPREAY VACATES AEW WORLD TITLE | 3 DECEMBER IS THE "
            "INTERNATIONAL DAY OF PERSONS WITH DISABILITIES",
            W - 88, 1, INK, leading=12)
    return cv


def write_png(path, cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    size = write_png(path, render())
    print(f"wrote {path} ({size} bytes, {W}x{H})", file=sys.stderr)
    if size > 1048576:
        print("ERROR: over the 1 MiB gate limit", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

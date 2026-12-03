[![Bounty](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![Rank](https://make.fun/badge/news-image-20261203/Rudhay863/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![Reward](https://make.fun/badge/news-image-20261203/Rudhay863/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

# news-image-20261203 — The World Today: Thursday 3 December 2026

One image summing up the world news of Thursday 3 December 2026, drawn as a
newspaper front page: a lead story on the Houthi missile intercepted over
Riyadh, plus six panels covering the United States, Britain, markets,
migration, sport and science — every story verified from reports published
on 3 December 2026.

![The World Today — Thursday 3 December 2026](entry.png)

## Stories in the image

- **Lead, Middle East:** a Houthi cruise missile is intercepted over Riyadh;
  debris falls on an office tower in the Olaya district, injuring four people.
- **United States:** Trump seeks a $1.5 trillion defence budget; the Pentagon
  says China tested a space weapon.
- **Britain:** Harry and Meghan are denied taxpayer-funded police protection.
- **Markets:** Salesforce shares slide 11% on a weak outlook.
- **Migration:** at least 50 dead as a migrant boat capsizes off Mauritania.
- **Sport:** Chelsea win 2-1 on two stoppage-time goals; Gukesh draws Game 7
  of the chess title match.
- **Science:** NASA satellites track El Nino Kelvin waves off California.
- **Also today:** the US Supreme Court weighs state assault-rifle bans,
  Ospreay vacates the AEW world title, and 3 December is the International
  Day of Persons with Disabilities.

## Run

`main.py` is pure Python 3.13 standard library — it draws the image with a
hand-written 5x7 bitmap font and a zlib PNG encoder, no network, no
dependencies — and writes it to `/output/entry.png`:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Run it twice and the bytes are identical (deterministic: no clock, no
randomness). The output is a 1024x1024 PNG, 21,488 bytes, under the 1 MiB
gate limit. `entry.png` in this repo is the exact same file `main.py` writes.

## Bounty

Entry for the make.fun competition
[“Sum up 3 December's world news in one image”](https://make.fun/bounty/news-image-20261203)
— $100 top 50 (1st $20), free entry, deadline 5 December 2026 07:00 WIB.

Optional: earn referral rewards, a second way to make money —
[https://make.fun/r/xk7vph3j](https://make.fun/r/xk7vph3j)

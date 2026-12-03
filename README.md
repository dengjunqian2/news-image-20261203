# The World — 3 December 2026 (v2)

[![news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/dengjunqian2/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/dengjunqian2/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

One image that sums up Thursday 3 December 2026's world news — a 1024×1024
newspaper front page with **32 dated stories from 8 regions**, a world map
with 6 places marked, a UTC timeline, and 3 illustrated panels.

- Lead: Warren Buffett dies at 96 (1930–2026)
- Russian strikes kill 24 across Ukraine; German embassy damaged
- Xi Jinping and Kim Jong Un pledge closer ties
- Plus 21 briefs, a 5-item ticker, map, timeline and illustrations.

## Run

`python3 main.py` — copies `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png`
(default `/output/entry.png`). Pure standard library; two runs produce
byte-identical output.

## Build

`python3 tools/build_image.py` — rebuilds `entry.png` from scratch with
Pillow (build-time only). Deterministic: no timestamps, no network, no
randomness.

Bounty: https://make.fun/bounty/news-image-20261203

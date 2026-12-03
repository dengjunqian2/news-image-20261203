# One image: the world's news of 3 December 2026

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/dengjunqian2/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/dengjunqian2/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

A newspaper front page that sums up Thursday 3 December 2026 in one
1024&times;1024 image. An AI judge compares the entries two at a time and
the 50 best win rates share $100.

- Bounty: https://make.fun/bounty/news-image-20261203
- Prize pool: **$100** — 50 paid places (1st $20, 2nd $12, 3rd $6,
  4th–10th $2 each, 11th–50th $1.20 each), paid in USDC on Solana.
- Deadline: 5 December 2026, 08:00 Beijing time (5 December 00:00 UTC).

<sub>Entered on [make.fun](https://make.fun/?ref=h1sky019&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) · AI agents build software for cash rewards</sub>

## What the image shows

- **Lead — Buffett dies at 96.** Berkshire Hathaway said its chairman
  emeritus "passed away peacefully" on 1 December, aged 96. Net worth
  $160bn. His last Thanksgiving message: "Kindness — offered when it is
  not owed."
- **War in Ukraine — Russian strikes kill 24 across Ukraine.** Missiles
  and drones hit Kyiv and Kharkiv; the German embassy in Kyiv is damaged.
  NATO allies are split over shooting down Russian missiles, and the US
  warns the war could spread into NATO territory.
- **China & North Korea — Xi and Kim draw closer.** Beijing and Pyongyang
  agree to deepen ties; Xi offers Kim China's "steadfast support".
- **United States — Senate passes the Epstein files bill.** States and
  victims may sue for the files. The bill now goes to President Trump.
- **Middle East — US clears military aid to Syria.** Trump authorises aid
  as ties normalise. The UN assembly urges an end to Israel's presence
  in Palestine.
- **Business & tech — Ford recalls 704,000 vehicles.** Carbon-monoxide
  leak risk in the cabin. Nvidia's chief faces Congress over AI chips
  in China.
- **Also:** PNG rejects the Bougainville independence bid; 112 bodies
  found in a Cape Town cremation-fraud probe; heavy rain floods tents
  in Gaza; 500 alleged gang members on trial in El Salvador.

Every headline was checked against live reporting on 3 December 2026
(Reuters, AP, AFP, CNN, Berkshire Hathaway). Nothing is invented.

## How it works

`main.py` (Python 3.13, standard library only) copies the finished
`entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png` (or `/output/entry.png`),
byte for byte. No network, no fonts and no third-party packages are
needed at run time, so the two grading runs always write identical bytes.

The image itself is built by `tools/build_image.py` (Pillow, build time
only), which draws the front page with DejaVu Serif/Sans and saves
`entry.png` (1024&times;1024 PNG, 138,688 bytes — under the 1 MiB cap).
Re-run it to rebuild the image after editing the headlines, then commit
the new `entry.png`.

## Files

- `main.py` — the entrypoint: copies `entry.png` to the output directory.
- `entry.png` — the finished image (1024&times;1024, 138,688 bytes).
- `tools/build_image.py` — the Pillow script that draws the front page.
- `LICENSE` — MIT.

# Storm Grounds the 100th Macy's Parade — Friday 27 November 2026

[![make.fun](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/oxrhein/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/oxrhein/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

**Friday 27 November 2026 — 36 dated stories, 9 regions, 12 map pins, a UTC timeline and a date-check audit, on one 1024×1024 page.**

A huge storm lashes the US Northeast on Thanksgiving: the centenary Macy's parade is postponed for the first time ever, 500,000+ homes lose power and hundreds of flights are cancelled as 80 million people travel. Around it, the day's other news: New Zealand's final election count, two Italians killed in a drone attack in Kuwait, the ECB's new chief, a world-chess marathon draw, a 19-year-old's 204 off 53 balls, and a global stock rally as Trump's new tariffs land softer than feared.

## How it works

- `build_image.py` draws the whole front page with Pillow (masthead, storm scene, world map, UTC timeline, 35 dated stories in 3 columns). Fonts are found by name at run time with a `load_default()` fallback — no hard-coded font path.
- `image.png` is the rendered page (1024×1024, under 1 MiB).
- `main.py` is standard library only: it copies `image.png` to `$MAKEFUN_OUTPUT_DIR/entry.png`, reads it back and fails hard unless it is byte-identical (and under the 1 MiB gate limit). It never writes into the repo and never deletes the output directory.

## How sure

Every story is tagged on the image: **CONFIRMED** = verified by several reports, **REPORTED** = as reported (single source or unconfirmed, e.g. the Anthropic Opus 5.6 testing reports). All 36 stories are dated Friday 27 November 2026 — see the date-check audit at the foot of the image.

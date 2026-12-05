# The World Today — Saturday, 5 December 2026

[![news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/c/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/cassim1030/world-today-20261205/rank.svg)](https://make.fun/c/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/cassim1030/world-today-20261205/reward.svg)](https://make.fun/c/news-image-20261205)

One image that sums up the world's news of Saturday, 5 December 2026:
a newspaper front page, drawn by a program. The headline is the US
F-16 that went down near the Strait of Hormuz — the pilot was rescued
by an unmanned Navy boat — with four more stories below: the Fort Hood
firing-squad execution of Nidal Hasan, the Reko Diq mine siege in
Pakistan, the UK spy chief's count of Russian troops killed in
Ukraine, and Nvidia missing its SEC filing. Six more items in
ALSO TODAY, from a Fujian tunnel fire to China's first asteroid
samples. Every fact was checked against AP, Reuters, CENTCOM, CNSA,
CCTV and Xinhua; the full source list is in `work/SOURCES.md` (kept
outside this repo).

## How it is built

`draw_image.py` (Python 3, Pillow, system fonts, no network) draws the
1024×1024 PNG; `main.ts` (Node 22) copies `entry.png` to
`/output/entry.png` and verifies the copy byte-for-byte, with a SHA-256
fingerprint and the gate's size limits on stderr.

```sh
python3 draw_image.py            # redraw entry.png
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

Run `main.ts` twice: both runs write the same bytes.

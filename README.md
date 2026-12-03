# The World in One Page — Thursday, 3 December 2026

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/xiaoli-fff/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/xiaoli-fff/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

**40 stories · 10 regions · world map + 8 numbered pins · UTC timeline · trust legend · illustrated**

## What is on the page

One 1024×1024 front page summing up 3 December 2026's world news in a
single image. The lead story is the death of Warren Buffett at 96, with
a drawn illustration strip (skyline, gold sun, suited silhouette) and
three fact chips: 96 years old, 61 years at the helm, took over in 1965.

Below the lead, a schematic world map carries 8 numbered pins marking
key story locations — Beijing, Kyiv, Gaza, Hormuz, Mexico City,
Mauritania, Los Angeles and Tonga — with a key naming each place. A UTC
timeline strip runs the whole day from 00:00 to 24:00 with eight event
ticks. Then 39 dated grid stories span 10 regions (Middle East, Europe,
Asia, India, USA, Latin America, Africa, Oceania, Tech, Sport); every
story shows its date (3 Dec 2026) and UTC time, a small pictogram, and a
trust mark: ● confirmed by 2+ wires, ◐ one source, ○ unconfirmed claim.
The footer explains the trust marks and lists the wire sources.

## Run it

```sh
python3 draw_frontpage.py   # renders entry.png (1024x1024, deterministic)
python3 main.py             # copies entry.png into $MAKEFUN_OUTPUT_DIR
```

`main.py` verifies the copy byte-for-byte (sha256) and exits non-zero on
any mismatch.

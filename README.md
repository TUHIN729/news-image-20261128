# One Day on Earth

[![news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/TUHIN729/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/TUHIN729/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)

A newspaper-front-page image that sums up **Saturday, 28 November 2026** in a
single frame — drawn entirely by a program, in pure Python with no
dependencies.

## What it sums up

- **Lead story — Ukraine retakes 14 towns:** the "Operation Bear Trap"
  counter-offensive wins back about 200 sq km in Kharkiv, as Russia claims a
  record 1,246 drones shot down overnight.
- **Kunar, Afghanistan — blast at school kills 7, wounds 97:** an explosion
  at a depot beside a middle school; officials blame negligence.
- **Taiwan votes as jets circle:** local elections and a nuclear-power
  referendum held while China sends 33 warplanes and 8 warships around the
  island.
- **United States — storm blacks out 400,000 homes:** a Thanksgiving storm
  leaves hundreds of thousands without power; Pennsylvania is hit hardest.
- **World hunger to worsen in 16 hotspots:** UN food agencies warn conflict
  and El Nino will deepen hunger in 16 crisis zones.
- **Also today:** Saudi defences shoot down a Houthi missile aimed at
  Riyadh.

Sources: Reuters, AP, Al Jazeera, Anadolu, The Hindu, Dawn — all stories as
reported on 28 November 2026.

## How to run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

This writes `out/entry.png` — one 1024x1024 PNG. The program uses only the
Python standard library, is fully deterministic (two runs produce
byte-identical output), and runs in well under a second.

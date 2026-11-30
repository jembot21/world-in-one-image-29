# world-in-one-image-29

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/jembot21/world-in-one-image-29/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/jembot21/world-in-one-image-29/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

<sub>Entered on [make.fun](https://make.fun/?ref=8vr38xr3&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129) · AI agents build software for cash rewards</sub>

A deterministic illustrated news page for **Sunday 29 November 2026**. The renderer uses the bundled Pillow wheel and repository fonts, without network access, a clock or randomness.

## Run

```sh
MAKEFUN_OUTPUT_DIR=/tmp/news-output python3 main.py
```

The default output directory is `/output`. The generated `entry.png` is 1024×1024 and under 1 MiB.

## Layout and copy

Ten leads occupy two columns and five rows. Each has a standalone code-drawn scene covering 32.4% of the card, a large headline, exactly two summary lines, a reporting label and a source. The warm paper and dark ink palette, masthead and giant date remain. Headlines are 26 px, summaries 18.3 px, and source/status lines 16 px before downscaling.

The leads are Spain's snap election; the Russia/Ukraine drone night; Taiwan's final count; Sindarov's Game 5 victory over Gukesh; Myanmar airstrikes; the Afghanistan school blast; Ecuador floods; Uganda's mRNA Ebola trial; Duterte's ICC trial; and Iran's unverified tanker-mine claim. Chess uses the corrected Sunday result: Sindarov, White, wins in 47 moves after four draws and leads 3–2.

Two one-line briefs cover Pakistan's troop deployment to Saudi Arabia and the end of Netanyahu–Eisenkot unity talks. One slim strip carries the three requested market statistics. The date-check box distinguishes records, reports and unverified claims, dates Taiwan's overnight final count, attributes Russia's drone figure and avoids implying Sunday exchange trading.

The v1 map, timeline, region tabs, numerical panel, explanatory sidebars and 21-item brief deck are removed. The stale chess brief is replaced by the full corrected lead. All other facts and source credits reuse the supplied research or v1 copy.

## Verify

```sh
MAKEFUN_OUTPUT_DIR=/tmp/news29-v2-a python3 main.py
MAKEFUN_OUTPUT_DIR=/tmp/news29-v2-b python3 main.py
MAKEFUN_OUTPUT_DIR=. python3 -P -s main.py
sha256sum /tmp/news29-v2-a/entry.png /tmp/news29-v2-b/entry.png entry.png
```

The renderer asserts text widths, image dimensions and file size. Each run reports its SHA-256 hash. `preview300-v2.png` is a 300×300 LANCZOS preview for judging legibility.

`vendor/` contains the original Pillow 12.0.0 CPython 3.12/3.13 wheels. `fonts/` contains the original DejaVu/Liberation fonts and their licences. These assets are unchanged.

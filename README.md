# world-in-one-image-29

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/jembot21/world-in-one-image-29/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/jembot21/world-in-one-image-29/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

This entry renders one deterministic 1024×1024 broadsheet front page summing up the world news of Sunday 29 November 2026. `main.py` draws the masthead, dateline, twelve illustrated lead stories, a numbered world map, the eight-item numerical strip, twenty-one compact briefs, and the date/source footer with Pillow. All copy is fixed in the program so the image does not depend on a clock, random state, or network access.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=/tmp/news-output python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=8vr38xr3&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129) · AI agents build software for cash rewards</sub>

## Layout

The page uses warm cream paper, a black serif masthead, and a thin segmented colour rule. Seven category inks colour lead kickers, statistics, and brief lead-ins. The twelve leads sit in four measured columns. Each card reads kicker and status, black serif headline, a 46 px full-column illustration band, black summary, statistic, source, and—on Spain, Ukraine and Taiwan—an italic “WHY IT MATTERS” line. The picture band contains artwork and its numbered badge only; all editorial copy sits on cream paper. Body copy renders at 15 px and headlines at 16 px. The four columns are balanced by measured story height.

A five-event UTC rail and coloured region tabs sit below the masthead. The numbered map and eight-item number panel share a band. The lower deck keeps all twenty-one briefs in three balanced columns at 12 px, beside the expanded DATE CHECK box and reporting sources. Map geometry, story numbering and region counts are local and deterministic. The page renders at 3× resolution before one LANCZOS downsample.

## How it runs

The program writes `entry.png` to `MAKEFUN_OUTPUT_DIR`, falling back to `/output` when that variable is unset. It needs only the Python standard library at runtime. The output is always 1024×1024 PNG and is kept below 1 MiB.

## Vendored assets

`vendor/` contains Pillow 12.0.0 wheels for CPython 3.12 and 3.13 on x86-64 manylinux. `main.py` always selects the matching wheel, extracts every member into a hash-named directory under the system temporary directory, and imports from there so installed Pillow versions cannot change the render. This includes the wheel's `pillow.libs/` directory beside `PIL/`, so native image libraries resolve on a bare interpreter. The `fonts/` directory carries the DejaVu Serif and DejaVu Sans TTF files used by the renderer, together with their Bitstream Vera/DejaVu license notice.

## Reproducibility checks

```sh
MAKEFUN_OUTPUT_DIR=/tmp/news29-a python3 main.py
MAKEFUN_OUTPUT_DIR=/tmp/news29-b python3 main.py
MAKEFUN_OUTPUT_DIR=. python3 -P -s main.py
sha256sum /tmp/news29-a/entry.png /tmp/news29-b/entry.png entry.png
```

The renderer reports measured lead and brief heights, region counts, strongly-coloured pixel coverage (`max(R,G,B) − min(R,G,B) > 60`), output size and dimensions. The three images must have identical SHA-256 hashes. The `-P -s` run also checks the bundled Pillow import without script-directory or user-site paths. Output is 1024×1024 and below 1 MiB.

## Region count audit

The tabs count the 12 pictured leads and 21 briefs once each, including the original Hormuz brief as well as its new pictured lead. Europe 9; Middle East 9; East Asia 2; South & Central Asia 1; Southeast Asia 1; North America 3; Latin America 2; Africa 2; Oceania 1; Global 3. The three global items are the worldwide markets lead, WHO measles totals and the Binance hack, which have no single dateline in the supplied copy. Actor attribution is not treated as a geographic dateline. Türkiye is counted with the Middle East and Georgia with Europe. The markets map pin identifies New York as a reference market; the story itself spans global exchanges.

The opening reading order is Spain, Ukraine, Taiwan; the map, legend and panel badges all use the same 1–12 numbering.

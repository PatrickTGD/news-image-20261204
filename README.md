# Friday, December 4, 2026 — The Day in One Picture

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![make.fun · news-image-20261204 · rank](https://make.fun/badge/news-image-20261204/rank/PatrickTGD/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![make.fun · news-image-20261204 · reward](https://make.fun/badge/news-image-20261204/reward/PatrickTGD/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

An entry for the [make.fun news-image-20261204 bounty](https://make.fun/bounty/news-image-20261204):
sum up Friday 4 December 2026's world news in one image.

## What the image shows

A newspaper-style front page, "The Day in One Picture", dated
Friday, December 4, 2026:

- **Markets slide** — Dow 50,760.79 (-0.77%), S&P 500 7,297.07 (-1.47%),
  Nasdaq 24,186.78 (-2.37%); chip stocks fell 6.4% in a tech-led sell-off.
- **US jobs fall** — Employers cut 6,000 jobs in November (90,000 expected);
  jobless rate 4.0%; the Fed decides rates Dec 8-9.
- **Bitcoin under $50,000** — First time since August 2024, about 60%
  below its October 2025 peak near $126,000, on quantum-computer fears.
- **Nvidia slides ~8%** — It may miss its Dec 4 deadline to file its
  quarterly 10-Q; OpenAI revenue is about $50B, ~20% below its target.
- **Tankers hit in Hormuz** — Iran says three oil tankers struck mines in
  the Strait of Hormuz; Brent crude fell about 3%.
- **Blast at nuclear centre** — Five killed in a fire at Russia's Federal
  Nuclear Centre in Sarov; officials say radiation is normal.
- **London hits a record** — FTSE 100 closed above 11,000 for the first
  time; Houthis hit a Saudi base; Kyiv mourned 13 civilians.

All figures were verified against published reports from Dec 4, 2026
(BLS, Reuters, Semafor, Wall Street Journal, AP, CoinDesk).

## How it works

`main.py` is pure Python 3 standard library — no network, no packages,
no system fonts. It renders the text with an embedded 5x7 bitmap font and
encodes the PNG by hand (zlib + struct), so every run writes byte-identical
output.

Run it:

```sh
MAKEFUN_OUTPUT_DIR=output python3 main.py
```

That writes `output/entry.png` (1024x1024, well under 1 MiB).

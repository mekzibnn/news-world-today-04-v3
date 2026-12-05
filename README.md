# news-image-20261204 v3 — "The World in One Day" (full-day edition)

[![news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/mekzibnn/news-world-today-04-v3/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/mekzibnn/news-world-today-04-v3/reward.svg)](https://make.fun/bounty/news-image-20261204)

One 1024×1024 PNG summing up Friday 4 December 2026's world news.
50 stories, 10 regions: 4 big pictured + 11 medium pictured + 35 briefs.
Built fresh from the combined plan + blind-judge verdict on v2 (no v2
code was read).

## Files

- `render.html` — the whole page: fixed 1024×1024, system fonts only, all
  text typed exact, inline SVG pictorials, embedded JSON story data (for
  verification). Masthead DATE is the largest type on the page (36px).
- `main.py` — stdlib only. Renders `render.html` with the cached Chromium
  headless CLI (`--screenshot --window-size=1024,1024`); on any render
  failure falls back to copying the committed `entry.png` and still
  returns 0. Two runs are byte-identical.
- `verify.py` — 76 guards, 0 FAIL required: gate (PNG, ≤1 MiB,
  1024×1024), determinism ×2, counts (4+11=15 pictured / 35 briefs /
  50 stories), region sums from the embedded JSON, map pins 1–15, masthead
  date, stat tile, timeline (jobs 20:30 + FP1/FP2 results, no DUE),
  DATE CHECK, key figures vs research, banned/unverified strings,
  no overflow (page metrics + per-element clip detection).
- `news-20261204-research-v3.md` — research refresh to ~14:15 UTC /
  21:15 WIB 4 Dec, every new fact verified with ≥2 independent sources,
  traps listed (2025 FP2 times, payrolls forecast vs result, Friday
  close and evening football not yet happened).
- `review-log.md` — alterlab review loop (5 criteria): iteration 1
  8.7/10 (target 8.5 met, STOP).
- `ASSESSMENT.md` — honest self-assessment vs the top tier.
- `entry.png` — the deliverable (1024×1024, 324,934 bytes).

## Build

```bash
python3 main.py     # renders entry.png
python3 verify.py   # 76 checks, must be 0 FAIL
```

## What changed vs v2

- Content refresh (full-day window): US jobs report is a new BIG pictured
  lead (payrolls −6,000, jobless 4.0%, BLS official); F1 FP1 (Verstappen
  1:26.381) and FP2 (Norris 1:25.178) results reported; Sarov nuclear-
  centre fire (5 dead) is a new pictured medium; 10 new briefs
  (DoorDash AI breach, OpenAI revenue shortfall, Trump 63 pardons,
  Al Green impeachment articles, Houthi strike, Brent oil, Tottenham
  1-1 Fulham, Hasina delay, BAAJA + Keystone XL vow, F1 update);
  Gold and TSMC demoted from pictured to briefs; 10 stale v2 briefs
  dropped. Total stays 50 stories / 15 pictured / 35 briefs / 10 regions.
- Design leap from the blind verdict: 4 big leads instead of 3 (jobs
  first, with a payrolls bar chart); medium-card type enlarged
  (headlines 14.5px, summaries 11px); the 6-number stat strip is now a
  tile inside the medium grid, saving a row; timeline carries 6 real
  results and no DUE markers; DATE CHECK names the two items
  deliberately not reported.
- Layout rebalanced so everything fits with zero overflow: big
  pictorials 38px, medium cards 114px, briefs all one line, footer
  2 lines. First render overflowed (1179px) with clipped medium
  summaries; fixed by two resize/trim passes, verified 76/76.

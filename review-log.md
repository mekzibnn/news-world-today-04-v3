# Alterlab review log — news-image-20261204 v3

Rubric: 5 criteria, 0–2 points each, 10 total. Threshold 8.0 (report),
target 8.5. Max 3 iterations. Before scoring, every number/date/name was
checked against `news-20261204-research-v3.md` first (verify.py 76/76
+ manual grep spot-check of 26 key figures + live re-check of the
FP2 result against the Crash.net live blog).

## Iteration 1 — entry.png sha fcc248cd27a5a700dc16f92b1a0a5919d6fe8afda044dfd51d136dd5b4a15dee

- Visual hierarchy and layout: 1.8 — masthead DATE (36px) is the largest
  type on the page; zones read top-to-bottom (masthead → big 4 → medium
  grid → map+timeline → briefs → footer). The jobs lead is first in the
  big-4 row with a red LEAD tag and a payrolls bar chart. The 6-number
  stat strip is integrated as the 12th grid tile, saving a row.
- Typography and readability: 1.7 — big headlines 14px Georgia, medium
  headlines 14.5px / summaries 11px (headlines enlarged vs v2's 14px,
  summaries equal). All 35 briefs one line at 9.5px. At 300px the date,
  title, stat numbers and big headlines survive; medium text dissolves
  (expected at 50-story density).
- Data visualization: 1.8 — jobs payrolls bar chart (Sep +3k / Oct +144k /
  Nov −6k actuals), bitcoin plunge line, 6-number stat tile, world map
  with 15 numbered pins (white-stroked), WIB timeline with 6 real
  results and no DUE markers. Map continents are simplified blobs; pins
  cluster in the US and South Asia.
- Color and accessibility: 1.7 — cream paper, navy/red/black, high
  contrast; red chips on white, gold on navy timeline; pins red-on-navy
  with white numerals. Grayscale preview holds: masthead, big headlines,
  stat tile and map all read. Small red section tags are the
  lowest-contrast element.
- Overall impact: 1.7 — dense newspaper front page, 50 stories, full-day
  coverage (jobs result + both F1 sessions included), no clipping or
  overflow after the resize pass. Density trades against airiness; that
  is the format's cost for breadth.
- **Total: 8.7/10 — above the 8.5 target. STOP (no further iteration).**

Fix history inside this iteration (before scoring): first render
overflowed vertically (1179px) with clipped medium summaries — fixed by
a resize/trim pass (shorter copy, smaller pictorials, tighter leading);
second render overflowed 1049px with 3 clipped cards — fixed by a
second trim pass; third render enlarged medium type to 14.5/11px and
re-trimmed summaries to fit; final render verify.py 76/76, 0 FAIL.

Remaining known gap (not fixable by polish): pictorials are detailed
code-drawn SVG scenes, not realistic imagery; at 300px medium text
dissolves. A realistic-imagery version would need a different build
method (AI image backend), which the plan forbids for text/numbers.

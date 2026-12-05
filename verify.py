#!/usr/bin/env python3
"""news-image-20261204 v3 — verification guards. Must be 0 FAIL.

Checks: gate (PNG, <=1 MiB, 1024x1024), determinism (two main.py runs
byte-identical), counts (4 big + 11 medium = 15 pictured, 35 briefs,
50 stories), region sums from the embedded JSON, map pins 1-15,
masthead date, stat tile, timeline (jobs 20:30 included, FP1/FP2
results present), DATE CHECK, key figures vs the research file,
banned/unverified strings, no overflow (page scrollHeight <= 1024).
"""
import hashlib
import json
import os
import re
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HTML = os.path.join(HERE, "render.html")
RESEARCH = os.path.join(HERE, "news-20261204-research-v3.md")
ENTRY = os.path.join(HERE, "entry.png")

FAILS = []
PASSES = []


def check(name, ok, detail=""):
    if ok:
        PASSES.append(name)
    else:
        FAILS.append(name + (" — " + detail if detail else ""))


def png_size(path):
    with open(path, "rb") as fh:
        data = fh.read(33)
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    w, h = struct.unpack(">II", data[16:24])
    return w, h


def main():
    html = open(HTML, encoding="utf-8").read()
    research = open(RESEARCH, encoding="utf-8").read()

    # --- embedded story data ---
    m = re.search(r'<script type="application/json" id="story-data">(.*?)</script>', html, re.S)
    check("embedded JSON present", bool(m))
    data = json.loads(m.group(1)) if m else {}

    # --- gate: entry.png exists, PNG, <=1 MiB, 1024x1024 ---
    check("entry.png exists", os.path.isfile(ENTRY))
    if os.path.isfile(ENTRY):
        size = os.path.getsize(ENTRY)
        check("entry.png <= 1 MiB", size <= 1048576, f"{size} bytes")
        dims = png_size(ENTRY)
        check("entry.png is PNG 1024x1024", dims == (1024, 1024), str(dims))

    # --- determinism: two runs byte-identical ---
    tmpdir = "/tmp/v3-verify"
    os.makedirs(tmpdir, exist_ok=True)
    hashes = []
    for i in (1, 2):
        outdir = os.path.join(tmpdir, f"run{i}")
        os.makedirs(outdir, exist_ok=True)
        env = dict(os.environ, OUTPUT_DIR=outdir)
        proc = subprocess.run([sys.executable, os.path.join(HERE, "main.py")],
                              env=env, capture_output=True, timeout=180)
        check(f"main.py run {i} exit 0", proc.returncode == 0, proc.stderr.decode()[:200])
        p = os.path.join(outdir, "entry.png")
        if os.path.isfile(p):
            hashes.append(hashlib.sha256(open(p, "rb").read()).hexdigest())
    check("two runs byte-identical", len(hashes) == 2 and hashes[0] == hashes[1],
          str(hashes))
    if len(hashes) == 2:
        entry_hash = hashlib.sha256(open(ENTRY, "rb").read()).hexdigest()
        check("committed entry.png matches fresh render", entry_hash == hashes[0],
              f"committed {entry_hash[:12]} vs fresh {hashes[0][:12]}")

    # --- counts ---
    big = len(re.findall(r'class="big(?: lead)?"', html))
    med = len(re.findall(r'class="med"', html))
    briefs = len(re.findall(r'class="b"', html))
    check("4 big leads", big == 4, f"found {big}")
    check("11 medium cards", med == 11, f"found {med}")
    check("15 pictured (4+11)", big + med == 15, f"found {big + med}")
    check("35 briefs", briefs == 35, f"found {briefs}")
    check("50 stories total", big + med + briefs == 50, f"found {big + med + briefs}")
    check("JSON pictured=15", data.get("pictured") == 15)
    check("JSON briefs=35", data.get("briefs") == 35)
    check("JSON stories=50", data.get("stories") == 50)

    # --- regions sum to 50, 10 regions ---
    regions = data.get("regions", {})
    check("10 regions", len(regions) == 10, f"found {len(regions)}")
    check("region counts sum to 50", sum(regions.values()) == 50,
          f"sum={sum(regions.values())}")
    # pictured regions + brief regions must match region totals
    pic_regions = [c["region"] for c in data.get("big", []) + data.get("medium", [])]
    all_regions = pic_regions + data.get("brief_regions", [])
    from collections import Counter
    counted = dict(Counter(all_regions))
    check("region totals match story lists", counted == regions,
          f"counted={counted} vs regions={regions}")

    # --- map pins 1-15 ---
    pins = re.findall(r'<text class="pinnum"[^>]*>(\d+)</text>', html)
    check("map pins 1-15", sorted(int(p) for p in pins) == list(range(1, 16)),
          f"found {sorted(pins)}")
    check("JSON map_pins=15", data.get("map_pins") == 15)

    # --- masthead date dominant ---
    check("masthead date present", "FRIDAY, 4 DECEMBER 2026" in html)
    mdate = re.search(r"\.masthead \.date \{[^}]*font-size:\s*(\d+)px", html)
    mtitle = re.search(r"\.masthead \.title \{[^}]*font-size:\s*(\d+)px", html)
    check("date font larger than title font",
          bool(mdate and mtitle and int(mdate.group(1)) > int(mtitle.group(1))),
          f"date={mdate.group(1) if mdate else '?'} title={mtitle.group(1) if mtitle else '?'}")

    # --- stat tile + timeline ---
    for fig in data.get("stat_tile", []):
        check(f"stat tile has {fig}", fig in html, "missing from HTML")
    for t in data.get("timeline", []):
        check(f"timeline has {t}", t in html, "missing from HTML")
    check("timeline jobs result present", "US jobs &minus;6,000" in html or "US jobs −6,000" in html)
    check("FP1 result present", "Verstappen tops FP1" in html)
    check("FP2 result present", "Norris tops FP2" in html)
    check("no DUE marker for jobs/F1", "DUE" not in html.split("DATE CHECK")[0].replace("DATE CHECK:", ""),
          "a DUE marker remains in the body")

    # --- DATE CHECK footer ---
    check("DATE CHECK present", "DATE CHECK:" in html)
    check("DATE CHECK mentions evening football not reported",
          "Evening European football" in html)
    check("DATE CHECK mentions Wall St close not yet happened",
          "Wall Street close had not happened" in html)

    # --- key figures vs research file ---
    figures = ["−6,000", "4.0%", "−14%", "$51,085", "$2 trillion", "19 dead",
               "160 hurt", "+3.7°C", "6.00%", "5,366", "6,025", "12,254",
               "850 seats", "500 troops", "1:26.381", "1:25.178", "$3,753.76",
               "92.94", "181,000", "$265bn", "10,000 jobs", "177–65",
               "9 Apr 2027", "03:14 WIB", "63 pardons", "€4.98bn"]
    for fig in figures:
        check(f"figure {fig} in research file", fig in research, "missing from research")

    # --- banned / unverified strings ---
    banned = ["1:23.083", "90,000 payrolls",
              "jobs report DUE", "F1 practice DUE"]
    for bad in banned:
        if bad == "DUE":
            continue  # handled above (body must not carry DUE)
        check(f"banned string absent: {bad}", bad not in html, "found in HTML")

    # --- overflow: render with --dump-dom, read #metrics ---
    chrome = os.path.expanduser(
        "~/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome")
    if os.path.isfile(chrome):
        proc = subprocess.run(
            [chrome, "--headless", "--disable-gpu", "--no-sandbox",
             "--dump-dom", "file://" + HTML],
            capture_output=True, timeout=120)
        dom = proc.stdout.decode("utf-8", "replace")
        mm = re.search(r'<div id="metrics"[^>]*>(.*?)</div>', dom)
        if mm:
            try:
                metrics = json.loads(mm.group(1))
                check("page height <= 1024 (no vertical overflow)",
                      metrics.get("pageScrollHeight", 9999) <= 1024,
                      f"scrollHeight={metrics.get('pageScrollHeight')}")
                check("page width <= 1024 (no horizontal overflow)",
                      metrics.get("pageScrollWidth", 9999) <= 1024,
                      f"scrollWidth={metrics.get('pageScrollWidth')}")
                clipped = metrics.get("clipped", [])
                check("no clipped card/brief content", len(clipped) == 0,
                      "; ".join(clipped[:6]))
            except json.JSONDecodeError:
                check("metrics JSON parses", False, mm.group(1)[:120])
        else:
            check("metrics element in dumped DOM", False, "not found")
    else:
        check("chromium available for overflow check", False, "not found")

    # --- briefs one line: no <br> inside briefs, no clipped overflow marker ---
    brief_html = re.findall(r'<div class="b">.*?</div>', html)
    check("no <br> inside briefs", all("<br" not in b for b in brief_html))

    print(f"PASS {len(PASSES)}  FAIL {len(FAILS)}")
    for name in PASSES:
        print("  PASS " + name)
    for name in FAILS:
        print("  FAIL " + name)
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())

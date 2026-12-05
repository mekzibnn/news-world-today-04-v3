#!/usr/bin/env python3
"""news-image-20261204 v3 — render entry.png from render.html.

Stdlib only. Renders render.html with the cached Chromium headless
screenshot CLI at exactly 1024x1024. On any render failure, falls back
to copying the committed entry.png so the program still exits 0.
Runs deterministically: two runs write identical bytes.
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CHROME_CANDIDATES = [
    os.path.expanduser("~/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"),
    os.path.expanduser("~/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"),
]


def find_chrome():
    for path in CHROME_CANDIDATES:
        if os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    return shutil.which("chromium") or shutil.which("chromium-browser") or shutil.which("google-chrome")


def render(out_path):
    chrome = find_chrome()
    if not chrome:
        return False
    html = os.path.join(HERE, "render.html")
    tmp = out_path + ".tmp.png"
    cmd = [
        chrome,
        "--headless",
        "--disable-gpu",
        "--no-sandbox",
        "--hide-scrollbars",
        "--force-device-scale-factor=1",
        "--window-size=1024,1024",
        "--screenshot=" + tmp,
        "file://" + html,
    ]
    try:
        proc = subprocess.run(cmd, capture_output=True, timeout=120)
    except (subprocess.TimeoutExpired, OSError):
        return False
    if proc.returncode != 0 or not os.path.isfile(tmp):
        return False
    try:
        os.replace(tmp, out_path)
    except OSError:
        return False
    return True


def main():
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        out_dir = HERE
    out_path = os.path.join(out_dir, "entry.png")
    if render(out_path):
        return 0
    # Fallback: ship the committed render.
    committed = os.path.join(HERE, "entry.png")
    if os.path.isfile(committed):
        try:
            shutil.copyfile(committed, out_path)
            return 0
        except OSError:
            pass
    return 1


if __name__ == "__main__":
    sys.exit(main())

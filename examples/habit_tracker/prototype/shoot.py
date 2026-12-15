"""Save a screenshot of each version of main-screen.html beside it, at a phone's width and at a desktop's, for the
owner (tasks 211 and 253): version-<x>-360.png at 360px wide, then version-<x>.png at 1280px.

Run from the repo root:
    uv run --no-project --with playwright python examples/habit_tracker/prototype/shoot.py
"""
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
PAGE = (HERE / "main-screen.html").as_uri()
# phone first; the 1280px picture keeps the name task 211 gave it
WIDTHS = {360: "-360", 1280: ""}
HEIGHT = 900

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    for key in "ABC":
        for width, suffix in WIDTHS.items():
            page.set_viewport_size({"width": width, "height": HEIGHT})
            page.goto(f"{PAGE}?variant={key}")
            # the whole page in one viewport, so the fixed switcher sits below the content, not on it
            height = page.evaluate("document.documentElement.scrollHeight")
            page.set_viewport_size({"width": width, "height": max(HEIGHT, height)})
            name = f"version-{key.lower()}{suffix}.png"
            page.screenshot(path=HERE / name)
            print(f"saved {name}")
    browser.close()

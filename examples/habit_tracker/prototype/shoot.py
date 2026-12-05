"""Save a screenshot of each version of main-screen.html beside it, for the owner (task 211).

Run from the repo root:
    uv run --no-project --with playwright python examples/habit_tracker/prototype/shoot.py
"""
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
PAGE = (HERE / "main-screen.html").as_uri()

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    for key in "ABC":
        page.set_viewport_size({"width": 1280, "height": 900})
        page.goto(f"{PAGE}?variant={key}")
        # the whole page in one viewport, so the fixed switcher sits below the content, not on it
        height = page.evaluate("document.documentElement.scrollHeight")
        page.set_viewport_size({"width": 1280, "height": max(900, height)})
        page.screenshot(path=HERE / f"version-{key.lower()}.png")
        print(f"saved version-{key.lower()}.png")
    browser.close()

"""Compare the history page's pictures before and after task 253's one line in web/app/look.css.

Run from the repo root:
    uv run --no-project --with pillow python examples/habit_tracker/scenarios/records/253-compare-pictures.py

Before the line the page is 1199px wide at 360px, so its whole-page picture is 1199px wide; the eye sees its first
360px. The script prints, for each width, the pictures' sizes, how many pixels of the part a screen shows differ, and
what the part beyond the screen holds.
"""
from pathlib import Path

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent

for width in (360, 1280):
    before = Image.open(HERE / f"253-history-{width}-before.png").convert("RGB")
    after = Image.open(HERE / f"253-history-{width}-after.png").convert("RGB")
    print(f"{width}px: before {before.size[0]}x{before.size[1]}, after {after.size[0]}x{after.size[1]}")
    shown = (0, 0, min(width, after.size[0]), min(before.size[1], after.size[1]))
    diff = ImageChops.difference(before.crop(shown), after.crop(shown))
    changed = sum(1 for p in diff.getdata() if p != (0, 0, 0))
    most = max(max(p) for p in diff.getdata())
    print(f"  pixels that differ in the {shown[2]}x{shown[3]} a screen shows: {changed}, "
          f"by at most {most} of 255 in a colour channel, within the box {diff.getbbox()}")
    if before.size[0] > width:
        beyond = before.crop((width, 0, before.size[0], before.size[1]))
        colours = beyond.getcolors(maxcolors=1 << 16) or []
        top = sorted(colours, reverse=True)[:3]
        print(f"  before, beyond {width}px: {beyond.size[0]}px of page, its colours (count, rgb): {top}")

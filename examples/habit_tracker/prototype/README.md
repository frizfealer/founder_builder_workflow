# Prototype: the main screen, three versions (throwaway)

Three versions of the habit tracker's main screen, switchable with `?variant=A|B|C`, on a page of
their own. The product has no page yet, so this uses the prototype skill's last resort (a new page,
`.claude/skills/prototype/UI.md`, sub-shape B) rather than versions placed inside an existing page.
It picks the look and nothing more; the slice that builds the chosen look removes this folder.

**Open it:** double-click `main-screen.html`, or from the repo root run
`open examples/habit_tracker/prototype/main-screen.html`. Flip versions with the bar at the bottom
or the left and right arrow keys. Check-ins for today can be ticked in every version; they live in
memory only, and a reload starts over.

**Screenshots:** each version at a phone's width, `version-a-360.png`, `version-b-360.png`,
`version-c-360.png` (360px), and at a desktop's, `version-a.png`, `version-b.png`, `version-c.png`
(1280px), made by
`uv run --no-project --with playwright python examples/habit_tracker/prototype/shoot.py`.

**Check:** `uv run --no-project --with playwright python examples/habit_tracker/prototype/check.py`
exits 0 when task 211's testable points hold.

## The data

The same made-up data in every version: six habits and 90 days ending on a fixed today, Saturday
5 December 2026. Two habits start late (one on day 22, one on day 49), every habit but one stops
for a six-day trip, one stops for two weeks, and two of six are done today.

## The three versions

| | Layout | What the eye meets first |
|---|---|---|
| A, Today list | One narrow centred column: a row per habit with a large round check button, its run of days, and 13 small bars, one per week | Today: the date as the headline and six buttons to check in |
| B, Habit sheet | One wide sheet: habits down the side, the 90 days across, a stroke for a kept day and a dot for a missed one, a bar per day on top for how many were kept, the share kept on the right | The pattern of all six habits over 90 days; today is the shaded last column |
| C, Day calendar | Two panes: a Monday-first calendar of the 90 days, each day a ring with one part per habit, and a panel for the chosen day | Each day as a whole; the panel shows today until another day is chosen |

## The look

What the screen holds (the habits, a check-in for today, the history of past days, runs of days)
is what the reference app's public store page describes for its main screen; task 208's reference
description did not exist yet. No name, icon, picture or text of the reference app is used, and
no version keeps its look: none uses a card per habit or a grid of tiles per habit.

Design plan, from `.claude/skills/frontend-design/`:

- Colour: ink `#1F2B38`, muted `#66727F`, line `#D6DCD9`, paper `#F1F4F2`, sheet `#FBFCFB`,
  today `#E2A72E`, and six habit colours of equal weight (moss, indigo, sea, ochre, brick, plum).
- Type: one family, Avenir Next (on every Mac; Segoe UI or the system face elsewhere), tabular
  figures, sentence case throughout.
- Layout: left-aligned text; each version spends its boldness in one place: A the check buttons,
  B the tally strokes, C the day rings.
- Reviewed against the skill's list of generated defaults: no cream and terracotta, no near-black
  with one bright accent, no identical rounded cards with soft shadows, no capitals for labels, no
  monospace for numbers. The first draft had a "Month" label over B's month row; it said nothing
  the months did not, so it was cut.

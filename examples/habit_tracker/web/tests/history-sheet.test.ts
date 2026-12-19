// The sheet of the history view (app/history-sheet.tsx), rendered as the browser gets it once the server has answered:
// the parts of version B that spec.md names ("Build step 3, slice 2", points 3, 4 and 6).
import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, test } from "vitest";
import { HistorySheet } from "../app/history-sheet";
import type { HistoryView } from "../lib/habits";
import { daysFrom } from "./days";

/** A page of the history view from `first` to `last`, with Read done on `readDone` and Walk on `walkDone`. */
function page(first: string, last: string, today: string, readDone: string[], walkDone: string[]): HistoryView {
  const habit = (id: string, name: string, colour: "green" | "blue", done: string[]) => ({
    id, name, colour, icon: "book" as const, readOnly: false, tracking: { mode: "yes-or-no" as const },
    days: daysFrom(first, last).map((date) => ({ date, done: done.includes(date) })),
  });
  return {
    today, first, last, earlier: null, later: null,
    habits: [habit("r", "Read", "green", readDone), habit("w", "Walk", "blue", walkDone)],
  };
}

const render = (view: HistoryView) =>
  renderToStaticMarkup(createElement(HistorySheet, { view, saving: false, tap: () => {} }));

/** The day buttons of a habit's row, by their name and whether they are pressed (done). */
function dayButtons(html: string, habit: string): { name: string; pressed: boolean; classes: string }[] {
  const row = html.match(new RegExp(`role="group" aria-label="${habit}".*?</div>`))![0];
  return [...row.matchAll(/<button type="button" class="([^"]*)" aria-pressed="(true|false)" aria-label="([^"]*)"/g)]
    .map(([, classes, pressed, name]) => ({ name, pressed: pressed === "true", classes }));
}

const TODAYS_PAGE = page("2025-12-06", "2026-03-05", "2026-03-05", ["2026-03-02", "2026-03-03"], ["2026-03-04"]);

describe("the sheet of the history view", () => {
  test("test_one_row_per_habit_with_a_button_per_day_named_by_its_full_date", () => {
    const html = render(TODAYS_PAGE);

    const read = dayButtons(html, "Read");
    expect(read).toHaveLength(90);
    expect(read[0].name).toBe("Read, Saturday 6 December 2025");
    expect(read.at(-1)!.name).toBe("Read, Thursday 5 March 2026");
    expect(read.filter((day) => day.pressed).map((day) => day.name))
      .toEqual(["Read, Monday 2 March 2026", "Read, Tuesday 3 March 2026"]);
    expect(dayButtons(html, "Walk").filter((day) => day.pressed).map((day) => day.name))
      .toEqual(["Walk, Wednesday 4 March 2026"]);
    expect(html).toContain('title="Monday 2 March 2026"');
  });

  test("test_a_read_only_habit_is_marked_and_shows_its_days_which_take_no_tap", () => {
    const [read, walk] = TODAYS_PAGE.habits;
    const html = render({ ...TODAYS_PAGE, habits: [read, { ...walk, readOnly: true }] });
    const rows = ["Read", "Walk"].map((name) => html.match(new RegExp(`role="group" aria-label="${name}".*?</div>`))![0]);

    expect(rows.map((row) => row.includes("Read-only"))).toEqual([false, true]);
    expect(rows.map((row) => row.match(/ disabled=""/g)?.length ?? 0)).toEqual([0, 90]);
    expect(dayButtons(html, "Walk").filter((day) => day.pressed).map((day) => day.name))
      .toEqual(["Walk, Wednesday 4 March 2026"]);
  });

  test("test_a_stroke_for_a_done_day_a_dot_for_a_day_not_done_and_today_shaded", () => {
    const read = dayButtons(render(TODAYS_PAGE), "Read");

    expect(read.find((day) => day.name.endsWith("Monday 2 March 2026"))!.classes).toBe("day done monday");
    expect(read.find((day) => day.name.endsWith("Wednesday 4 March 2026"))!.classes).toBe("day not-done");
    expect(read.at(-1)!.classes).toBe("day not-done today");
    expect(read.filter((day) => day.classes.includes("today"))).toHaveLength(1);
  });

  test("test_dates_across_the_top_months_mondays_and_today", () => {
    const html = render(TODAYS_PAGE);
    const dates = [...html.matchAll(/<div class="sheet-row sheet-dates" aria-hidden="true">(.*?)<\/div>/g)]
      .map(([, row]) => [...row.matchAll(/>([^<]+)</g)].map(([, text]) => text));

    expect(dates).toEqual([
      ["Today"],
      ["Dec 2025", "Jan 2026", "Feb", "Mar", "Done"],
      ["8", "15", "22", "29", "5", "12", "19", "26", "2", "9", "16", "23", "2"],
    ]);
  });

  test("test_page_without_today_has_no_today_column", () => {
    const html = render(page("2025-03-05", "2025-03-10", "2026-03-05", ["2025-03-05"], []));

    expect(html).not.toContain(">Today<");
    expect(dayButtons(html, "Read").map((day) => day.name)[0]).toBe("Read, Wednesday 5 March 2025");
    expect(dayButtons(html, "Read").some((day) => day.classes.includes("today"))).toBe(false);
  });

  test("test_month_starting_soon_after_the_first_day_takes_the_years_place", () => {
    const html = render(page("2025-11-28", "2026-02-25", "2026-03-05", [], []));

    expect(html).not.toContain(">Nov");
    expect(html).toContain(">Dec 2025<");
  });

  test("test_bar_per_day_for_how_many_habits_were_done_and_each_habits_share", () => {
    const html = render(TODAYS_PAGE);

    const counts = [...Array(86).fill(0), 1, 1, 1, 0];
    expect(html).toContain(`aria-label="Habits done each day, oldest first: ${counts.join(", ")}"`);
    // Read is done on 2 of the 90 days shown, Walk on 1.
    expect(html).toContain('2%<span class="sr-only"> of these days done</span>');
    expect(html).toContain('1%<span class="sr-only"> of these days done</span>');
  });

  test("test_no_habit_shows_no_sheet", () => {
    const html = render({ ...TODAYS_PAGE, habits: [] });

    expect(html).not.toContain("sheet");
    expect(html).toContain("No habit yet");
  });
});

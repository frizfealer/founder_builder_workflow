// The body of the page at / (app/todays-habits.tsx), rendered as the browser gets it once the server has answered: the
// invitation to create a habit when there is none (use case 3), and otherwise the list of today's habits.
import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, test } from "vitest";
import { TodaysHabits } from "../app/todays-habits";
import type { HabitDays } from "../lib/habits";

const NEW_HABIT_BUTTON = createElement("button", { type: "button" }, "New habit");

function render(habits: HabitDays[]): string {
  return renderToStaticMarkup(
    createElement(TodaysHabits, {
      habits, saving: false, tap: () => {}, edit: () => {}, reorder: () => {}, newHabitButton: NEW_HABIT_BUTTON,
    }));
}

const READ: HabitDays = {
  id: "00000000-0000-4000-8000-000000000002",
  name: "Read",
  colour: "green",
  icon: "book",
  days: [{ date: "2026-03-05", done: false }],
  weeks: [{ start: "2025-12-08", done: 0 }, { start: "2025-12-15", done: 7 }, { start: "2026-03-02", done: 3 }],
  streak: { current: 4, best: 5 },
};

/** The text of the line under the habit's name as a screen reader and a scenario read it, its `textContent`. */
function streakLine(page: string): string {
  const line = page.match(/<p class="streak">(.*?)<\/p>/)![1];
  return line.replace(/<[^>]*>/g, "");
}

/** The same line as the eye sees it, without the text for screen readers only. */
function streakLineSeen(page: string): string {
  const line = page.match(/<p class="streak">(.*?)<\/p>/)![1];
  return line.replace(/<span class="sr-only">.*?<\/span>/g, "").replace(/<[^>]*>/g, "");
}

describe("the page once the server has answered", () => {
  test("test_user_with_no_habit_is_invited_to_create_one_with_the_new_habit_button", () => {
    const page = render([]);

    expect(page).toMatch(
      /<section class="invitation"[^>]*><h2[^>]*>Start your first habit<\/h2>.*New habit<\/button><\/section>/);
    expect(page).not.toContain("<ul");
  });

  test("test_user_with_a_habit_sees_the_list_and_no_invitation", () => {
    const page = render([READ]);

    expect(page).toContain('<ul class="habits" aria-label="Today&#x27;s habits">');
    expect(page).toContain('aria-label="Read"');
    expect(page).not.toContain("Start your first habit");
  });
});

describe("the line under a habit's name (spec.md, \"Build step 3, slice 3\", points 1 and 2)", () => {
  test("test_row_shows_current_and_best_streak_side_by_side", () => {
    const page = render([READ]);

    expect(streakLine(page)).toBe("4 days in a row, best run 5");
    expect(streakLineSeen(page)).toBe("4 days in a row, best run 5");
  });

  test("test_row_with_a_streak_of_one_day_says_day", () => {
    const page = render([{ ...READ, streak: { current: 1, best: 1 } }]);

    expect(streakLine(page)).toBe("1 day in a row, best run 1");
  });

  test("test_row_with_a_streak_of_0_shows_not_kept_yesterday_and_gives_0_to_screen_readers", () => {
    const page = render([{ ...READ, streak: { current: 0, best: 3 } }]);

    expect(streakLineSeen(page)).toBe("Not kept yesterday, best run 3");
    expect(streakLine(page)).toBe("Not kept yesterday: 0 days in a row, best run 3");
  });
});

describe("the dates under the week bars (spec.md, \"Build step 3, slice 1\", point 7)", () => {
  test("test_row_shows_the_first_weeks_monday_at_the_left_and_this_week_at_the_right", () => {
    const page = render([READ]);

    expect(page).toContain('<div class="week-dates" aria-hidden="true"><span>8 Dec</span><span>this week</span></div>');
  });
});

describe("the controls of a row (spec.md, \"Build step 3, slice 4\", points 1 and 4)", () => {
  test("test_row_has_a_handle_to_move_it_and_an_edit_button_named_by_the_habit", () => {
    const page = render([READ, { ...READ, id: "00000000-0000-4000-8000-000000000003", name: "Walk" }]);

    expect(page).toMatch(/<button type="button" class="handle" aria-label="Move Read" aria-describedby="move-hint"/);
    expect(page).toMatch(/<button type="button" class="edit" aria-label="Edit Walk">Edit<\/button>/);
    expect(page).toContain(
      '<p id="move-hint" class="sr-only">Drag a habit by its handle, or press the up or down arrow key on the handle, ' +
      "to move it in the list.</p>");
  });
});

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
    createElement(TodaysHabits, { habits, saving: false, tap: () => {}, newHabitButton: NEW_HABIT_BUTTON }));
}

const READ: HabitDays = {
  id: "00000000-0000-4000-8000-000000000002",
  name: "Read",
  colour: "green",
  icon: "book",
  days: [{ date: "2026-03-05", done: false }],
  weeks: [{ start: "2026-03-02", done: 0 }],
};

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

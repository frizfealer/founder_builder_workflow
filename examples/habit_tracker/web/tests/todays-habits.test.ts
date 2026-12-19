// The body of the page at / (app/todays-habits.tsx), rendered as the browser gets it once the server has answered: the
// invitation to create a habit when there is none (use case 3), and otherwise the list of today's habits.
import { createElement, isValidElement, type ReactNode } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, test } from "vitest";
import { TodaysHabits } from "../app/todays-habits";
import type { HabitDays } from "../lib/habits";

const NEW_HABIT_BUTTON = createElement("button", { type: "button" }, "New habit");

function render(habits: HabitDays[]): string {
  return renderToStaticMarkup(
    createElement(TodaysHabits, {
      habits, saving: false, tap: () => {}, enterAmount: () => {}, edit: () => {}, archive: () => {}, reorder: () => {}, newHabitButton: NEW_HABIT_BUTTON,
    }));
}

const READ: HabitDays = {
  id: "00000000-0000-4000-8000-000000000002",
  name: "Read",
  colour: "green",
  icon: "book",
  readOnly: false,
  tracking: { mode: "yes-or-no" },
  days: [{ date: "2026-03-05", done: false }],
  weeks: [{ start: "2025-12-08", done: 0 }, { start: "2025-12-15", done: 7 }, { start: "2026-03-02", done: 3 }],
  streak: { current: 4, best: 5 },
  categories: [],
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

describe("a read-only habit's row (rule 7)", () => {
  test("test_it_is_marked_its_button_takes_no_tap_and_it_can_be_archived_and_not_edited", () => {
    const [working, readOnly] = [render([READ]), render([{ ...READ, readOnly: true }])];
    const button = /<button type="button" class="check"[^>]*>/;

    expect(working.match(button)![0]).not.toContain("disabled");
    expect(working).not.toContain("Read-only");
    expect(working).toContain('aria-label="Edit Read"');
    expect(readOnly.match(button)![0]).toContain('disabled=""');
    expect(readOnly).toContain(">Read-only</p>");
    expect(readOnly).toContain('aria-label="Archive Read"');
    expect(readOnly).not.toContain('aria-label="Edit Read"');
    expect(readOnly).toContain("4 days in a row, best run 5");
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

type KeyHandler = (event: { key: string; preventDefault: () => void }) => void;

/**
 * The keydown handler of each handle, by the handle's name, as "Move Read". These tests run without a DOM to dispatch
 * a key in, so the list is rendered once on the server, each component expanded into the elements it returns, and the
 * handlers are taken from the handles' elements: the ones React gives the browser.
 */
function handleKeys(habits: HabitDays[], saving: boolean, reorder: (habitIds: string[]) => void) {
  const handlers = new Map<string, KeyHandler>();
  function walk(node: ReactNode) {
    if (Array.isArray(node)) return node.forEach(walk);
    if (!isValidElement(node)) return;
    const props = node.props as { "aria-label"?: string; onKeyDown?: KeyHandler; children?: ReactNode };
    if (typeof node.type === "function") return walk((node.type as (props: unknown) => ReactNode)(props));
    if (props["aria-label"]?.startsWith("Move ")) handlers.set(props["aria-label"], props.onKeyDown!);
    walk(props.children);
  }
  function Probe() {
    walk(TodaysHabits({ habits, saving, tap: () => {}, enterAmount: () => {}, edit: () => {}, archive: () => {}, reorder, newHabitButton: NEW_HABIT_BUTTON }));
    return null;
  }
  renderToStaticMarkup(createElement(Probe));
  return handlers;
}

const THREE = ["Read", "Walk", "Stretch"].map(
  (name, n) => ({ ...READ, id: `00000000-0000-4000-8000-00000000001${n}`, name }));
const [READ_ID, WALK_ID, STRETCH_ID] = THREE.map((habit) => habit.id);

function pressOn(handle: string, key: string, { saving = false } = {}): string[][] {
  const calls: string[][] = [];
  handleKeys(THREE, saving, (habitIds) => calls.push(habitIds)).get(handle)!({ key, preventDefault: () => {} });
  return calls;
}

describe("the arrow keys on a row's handle (spec.md, \"Build step 3, slice 4\", point 4)", () => {
  test("test_arrow_down_moves_the_habit_one_place_down", () => {
    expect(pressOn("Move Read", "ArrowDown")).toEqual([[WALK_ID, READ_ID, STRETCH_ID]]);
  });

  test("test_arrow_up_moves_the_habit_one_place_up", () => {
    expect(pressOn("Move Stretch", "ArrowUp")).toEqual([[READ_ID, STRETCH_ID, WALK_ID]]);
  });

  test("test_arrow_keys_move_nothing_past_the_top_or_the_bottom_of_the_list", () => {
    expect(pressOn("Move Read", "ArrowUp")).toEqual([]);
    expect(pressOn("Move Stretch", "ArrowDown")).toEqual([]);
  });

  test("test_another_key_moves_nothing", () => {
    expect(pressOn("Move Walk", "Enter")).toEqual([]);
  });

  test("test_arrow_keys_move_nothing_while_a_change_is_being_saved", () => {
    expect(pressOn("Move Walk", "ArrowDown", { saving: true })).toEqual([]);
  });
});

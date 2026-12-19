// The dialog "Edit habit" (app/edit-habit.tsx; use case 6; rule 5c; spec.md, "Build step 3, slice 4", point 1),
// rendered as the browser gets it once it is open.
import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, test } from "vitest";
import { EditHabitDialog } from "../app/edit-habit";
import { READY_MADE_CATEGORIES } from "../lib/categories";

const CATEGORIES = [
  ...READY_MADE_CATEGORIES.map((name) => ({ name, readyMade: true })),
  { name: "Languages", readyMade: false },
];

function render(habit: { name: string; colour: "blue"; icon: string; categories?: string[] }): string {
  return renderToStaticMarkup(createElement(EditHabitDialog, {
    habit: { categories: [], tracking: { mode: "yes-or-no" }, ...habit },
    choices: { categories: CATEGORIES, add: async () => null },
    save: async () => null,
    archive: async () => null,
    onClose: () => {},
  }));
}

describe("the dialog Edit habit", () => {
  test("test_starts_from_the_habits_name_colour_and_icon", () => {
    const page = render({ name: "Read", colour: "blue", icon: "pen" });

    expect(page).toMatch(/<dialog class="habit-dialog" aria-labelledby="edit-habit-title">/);
    expect(page).toContain('<h2 id="edit-habit-title">Edit habit</h2>');
    expect(page).toMatch(/<input id="habit-name"[^>]* value="Read"\/>/);
    expect(page).toMatch(/<input type="radio" name="colour" checked="" value="blue"/);
    expect(page).toMatch(/<input type="radio" name="icon" checked="" value="pen"/);
    expect(page.match(/checked=""/g)).toHaveLength(2);
  });

  test("test_an_emoji_icon_is_in_the_emoji_field", () => {
    const page = render({ name: "Run", colour: "blue", icon: "🏃" });

    expect(page).toMatch(/<input id="habit-emoji"[^>]* value="🏃"\/>/);
    expect(page.match(/checked=""/g)).toHaveLength(1);
  });

  test("test_offers_name_colour_icon_and_categories_and_no_choice_of_tracking_mode_with_archive_cancel_and_save", () => {
    const page = render({ name: "Read", colour: "blue", icon: "book" });

    expect(page.match(/<legend>[^<]*<\/legend>/g))
      .toEqual(["<legend>Colour</legend>", "<legend>Icon</legend>", "<legend>Categories</legend>"]);
    expect(page.match(/<label class="field-label"[^>]*>[^<]*<\/label>/g)!.map((label) => label.replace(/<[^>]*>/g, "")))
      .toEqual(["Name", "Or an emoji", "New category"]);
    expect(page.match(/<button[^>]*>[^<]*<\/button>/g)!.map((button) => button.replace(/<[^>]*>/g, "")))
      .toEqual(["Add", "Archive", "Cancel", "Save"]);
    expect(page).not.toMatch(/tracking|yes or no|count|measure/i);
  });

  test("test_offers_every_category_and_checks_the_habits_own", () => {
    const page = render({ name: "Read", colour: "blue", icon: "book", categories: ["evening", "Languages"] });

    const offered = [...page.matchAll(/<input type="checkbox" name="categories"[^>]*value="([^"]*)"/g)].map((m) => m[1]);
    expect(offered).toEqual([...READY_MADE_CATEGORIES, "Languages"]);
    const checked = [...page.matchAll(/<input type="checkbox" name="categories" checked="" value="([^"]*)"/g)]
      .map((m) => m[1]);
    expect(checked).toEqual(["evening", "Languages"]);
  });
});

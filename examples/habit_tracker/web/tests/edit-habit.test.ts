// The dialog "Edit habit" (app/edit-habit.tsx; use case 6; rule 5c; spec.md, "Build step 3, slice 4", point 1),
// rendered as the browser gets it once it is open.
import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, test } from "vitest";
import { EditHabitDialog } from "../app/edit-habit";

function render(habit: { name: string; colour: "blue"; icon: string }): string {
  return renderToStaticMarkup(createElement(EditHabitDialog, {
    habit, save: async () => null, archive: async () => null, onClose: () => {},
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

  test("test_offers_name_colour_and_icon_and_no_choice_of_tracking_mode_with_archive_cancel_and_save", () => {
    const page = render({ name: "Read", colour: "blue", icon: "book" });

    expect(page.match(/<legend>[^<]*<\/legend>/g)).toEqual(["<legend>Colour</legend>", "<legend>Icon</legend>"]);
    expect(page.match(/<label class="field-label"[^>]*>[^<]*<\/label>/g)!.map((label) => label.replace(/<[^>]*>/g, "")))
      .toEqual(["Name", "Or an emoji"]);
    expect(page.match(/<button[^>]*>[^<]*<\/button>/g)!.map((button) => button.replace(/<[^>]*>/g, "")))
      .toEqual(["Archive", "Cancel", "Save"]);
    expect(page).not.toMatch(/tracking|yes or no|count|measure/i);
  });
});

// The offer to pay (app/full-version.tsx; rule 8a; spec.md, section (b), row "Price") and the list to choose which
// habits stay active from (app/choose-habits.tsx; rule 8), rendered as the browser gets them once they are open.
import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, test } from "vitest";
import { ChooseHabitsDialog } from "../app/choose-habits";
import { FullVersion, OfferDialog } from "../app/full-version";
import type { HabitLook } from "../lib/habits";

const offer = (open: boolean) => renderToStaticMarkup(createElement(OfferDialog, { open, onClose: () => {} }));
const pricesIn = (page: string) => page.match(/\d+ US dollars[^<]*/g);

describe("the offer to pay", () => {
  test("test_shows_the_monthly_and_the_yearly_price_and_no_other", () => {
    const page = offer(true);

    expect(page).toContain('<h2 id="offer-title">The full version</h2>');
    expect(pricesIn(page)).toEqual(["3 US dollars a month", "20 US dollars a year"]);
    expect(page).not.toMatch(/lifetime|once|for ever/i);
  });

  test("test_can_be_closed_and_leads_to_no_payment_page_yet", () => {
    const page = offer(true);

    expect(page.match(/<button.*?<\/button>/g)).toEqual(["<button>Not now</button>"]);
    expect(page).not.toContain("<a ");
  });

  test("test_no_price_is_on_the_page_while_the_offer_is_closed", () => {
    expect(pricesIn(offer(false))).toBeNull();
  });

  test("test_settings_show_the_same_two_prices", () => {
    expect(pricesIn(renderToStaticMarkup(createElement(FullVersion)))).toEqual(pricesIn(offer(true)));
  });
});

describe("the list to choose which habits stay active from", () => {
  test("test_offers_each_habit_by_name_with_none_chosen_and_nothing_to_save_yet", () => {
    const habits: HabitLook[] = ["Read", "Walk", "Water", "Stretch"].map((name, i) => (
      { id: String(i), name, colour: "green", icon: "book" }));

    const page = renderToStaticMarkup(
      createElement(ChooseHabitsDialog, { habits, save: async () => null, onClose: () => {} }));

    expect([...page.matchAll(/<label><input type="checkbox"\/>.*?<span>(.*?)<\/span><\/label>/g)].map((match) => match[1]))
      .toEqual(["Read", "Walk", "Water", "Stretch"]);
    expect(page).toContain("0 of 3 chosen");
    expect(page).toMatch(/<button[^>]* disabled="">Keep these 3<\/button>/);
  });
});

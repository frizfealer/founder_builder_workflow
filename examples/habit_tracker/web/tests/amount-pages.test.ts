// How the pages show and send the amounts of habits tracked by count and by measure (rules 5a to 5d; spec.md, "Build
// step 6"): the main screen and the history view, each page's own code run against the product as a signed-in user
// (tests/open-page.ts); the amount editor and the habit's form, rendered as the browser gets them; and what the buttons
// beside a number write.
import { createElement, isValidElement, type ComponentType, type ReactNode } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { afterEach, describe, expect, test, vi } from "vitest";
import { open, OpenPage } from "./open-page";
import { AmountForm, type EditedDay } from "../app/amount-editor";
import { EditHabitDialog } from "../app/edit-habit";
import HistoryPage from "../app/history/page";
import { HistorySheet } from "../app/history-sheet";
import { ModalDialog, NewHabitDialog, trackingToAsk } from "../app/new-habit";
import TodayPage from "../app/page";
import { stepped, Stepper } from "../app/stepper";
import { TodaysHabits } from "../app/todays-habits";
import type { AmountTracking, Tracking } from "../lib/tracking";
import { newUser, setClock } from "./users";
import type { Visitor } from "./visitor";

afterEach(() => vi.unstubAllGlobals());

const NOW = "2026-03-05T12:00:00Z";
const TODAY = "2026-03-05";
const MONDAY = "2026-03-02";
const ADD_ONE: AmountTracking = { mode: "count", goal: 8, onTap: "add-one" };
const ENTER_TOTAL: AmountTracking = { mode: "count", goal: 8, onTap: "enter-total" };
const KM: AmountTracking = { mode: "measure", goal: 10, unit: "km" };

async function userWith(tracking: Tracking, amount = 0, date = TODAY): Promise<{ user: Visitor; id: string }> {
  const user = await newUser("amount-pages", NOW, []);
  const { id } = (await user.call("POST", "/api/habits", { name: "Water", colour: "blue", icon: "glass", tracking })).body.habits[0];
  if (amount > 0) await store(user, id, amount, 0, date);
  return { user, id };
}

async function store(user: Visitor, id: string, amount: number, was: number, date = TODAY) {
  expect((await user.call("PUT", `/api/habits/${id}/days/${date}`, { amount, was })).status).toBe(200);
}

const storedToday = async (user: Visitor) => (await user.today()).habits[0].days.at(-1)!.amount;

/**
 * Clicks the one button named `name` that `part` of the page holds. With no DOM to click in, the part is rendered once,
 * each component expanded into the elements it returns, and the handler is taken from the button's element.
 */
function click<Props extends object>(part: ComponentType<Props>, props: Props, name: string) {
  const handlers: (() => void)[] = [];
  function look(node: ReactNode): void {
    if (Array.isArray(node)) return node.forEach(look);
    if (!isValidElement<{ "aria-label"?: string; onClick?: () => void; children?: ReactNode }>(node)) return;
    if (typeof node.type === "function") return look((node.type as (props: unknown) => ReactNode)(node.props));
    if (node.type === "button" && node.props["aria-label"] === name) handlers.push(node.props.onClick!);
    look(node.props.children);
  }
  function Probe() {
    look(createElement(part, props));
    return null;
  }
  renderToStaticMarkup(createElement(Probe));
  expect(handlers, `buttons named ${name}`).toHaveLength(1);
  handlers[0]();
}

/** Clicks a button of the list of today's habits: by a habit's name, its round button. */
const clickInList = (page: OpenPage, name: string) => click(TodaysHabits, page.find(TodaysHabits), name);
const clickDay = (page: OpenPage, name: string) => click(HistorySheet, page.find(HistorySheet), name);

describe("a tap on today's button on the main screen", () => {
  test("test_a_count_set_to_add_one_adds_one_to_what_the_server_holds_and_opens_nothing", async () => {
    const { user, id } = await userWith(ADD_ONE, 3);
    const page = await open(TodayPage, user);
    // Another tab has entered 5 since this one was loaded.
    await store(user, id, 5, 3);

    clickInList(page, "Water");

    await vi.waitFor(() => expect(page.html()).toContain("<span>6 of 8</span>"));
    expect(page.html()).not.toContain('class="amount-editor"');
    expect(await storedToday(user)).toBe(6);
  });

  test.each([
    { tracking: ENTER_TOTAL, label: "Total" },
    { tracking: KM, label: "Amount" },
  ])("test_a_tap_opens_the_editor_for_today_and_stores_nothing_until_saved: $tracking.mode", async ({ tracking, label }) => {
    const { user } = await userWith(tracking, 3);
    const page = await open(TodayPage, user);

    clickInList(page, "Water");

    const editor = page.html();
    expect(editor).toContain('aria-labelledby="amount-habit amount-day"');
    expect(editor).toContain("Today, Thursday 5 March 2026");
    expect(editor).toContain(`<label for="amount">${label}</label>`);
    expect(await storedToday(user)).toBe(3);

    expect(await page.find(AmountForm).save("6", 3)).toBeNull();

    expect(page.html()).not.toContain('class="amount-editor"');
    expect(page.html()).toContain(`<span>6 of ${tracking.goal}`);
    expect(await storedToday(user)).toBe(6);
  });

  test("test_the_button_enter_total_opens_the_editor_of_a_count_set_to_add_one", async () => {
    const { user } = await userWith(ADD_ONE, 8);
    const page = await open(TodayPage, user);

    clickInList(page, "Enter total of Water");

    expect(page.html()).toContain("Today, Thursday 5 March 2026");
    expect(await page.find(AmountForm).save("5", 8)).toBeNull();
    expect(page.html()).toContain("<span>5 of 8</span>");
    expect(await storedToday(user)).toBe(5);
  });

  test("test_a_yes_or_no_habit_is_marked_done_and_undone_as_before", async () => {
    const user = await newUser("amount-pages", NOW, ["Read"]);
    const page = await open(TodayPage, user);

    clickInList(page, "Read");
    await vi.waitFor(() => expect(page.html()).toContain("Done today"));
    clickInList(page, "Read");
    await vi.waitFor(() => expect(page.html()).toContain("Not done today"));

    expect(page.html()).not.toContain("habit-amount");
  });
});

describe("a save of the amount editor", () => {
  test("test_an_amount_not_accepted_keeps_the_editor_open_with_what_is_accepted", async () => {
    const { user } = await userWith(KM, 3);
    const page = await open(TodayPage, user);
    clickInList(page, "Water");

    expect(await page.find(AmountForm).save("5.125", 3))
      .toMatchObject({ problem: "Not saved: an amount is a number, 0 or more, with up to two decimals." });

    expect(page.html()).toContain('class="amount-editor"');
    expect(await storedToday(user)).toBe(3);
  });

  test("test_an_amount_changed_in_another_tab_is_shown_and_kept_until_the_user_saves_again", async () => {
    const { user, id } = await userWith(KM, 3);
    const page = await open(TodayPage, user);
    clickInList(page, "Water");
    await store(user, id, 7.5, 3);

    const refused = await page.find(AmountForm).save("4", 3);

    expect(refused).toMatchObject({
      now: 7.5,
      problem: "Not saved: the amount has changed to 7.5 km since you opened this. Save again to replace it.",
    });
    expect(await storedToday(user)).toBe(7.5);
    expect(page.html()).toContain("<span>7.5 of 10 km</span>");
    expect(await page.find(AmountForm).save("4", 7.5)).toBeNull();
    expect(await storedToday(user)).toBe(4);
  });

  test("test_a_save_that_fails_says_so_and_stores_nothing", async () => {
    const { user } = await userWith(KM, 3);
    const page = await open(TodayPage, user);
    clickInList(page, "Water");
    expect((await user.call("PUT", "/api/test/failing-check-ins", { on: true })).status).toBe(200);
    try {
      expect(await page.find(AmountForm).save("4", 3))
        .toMatchObject({ problem: "The amount was not saved. Please try again." });
    } finally {
      expect((await user.call("PUT", "/api/test/failing-check-ins", { on: false })).status).toBe(200);
    }

    expect(await storedToday(user)).toBe(3);
  });

  test("test_an_editor_left_open_past_midnight_saves_the_day_it_names", async () => {
    const { user } = await userWith(KM, 3);
    const page = await open(TodayPage, user);
    clickInList(page, "Water");
    await setClock("2026-03-06T00:10:00Z");

    expect(await page.find(AmountForm).save("4", 3)).toBeNull();

    expect(page.html()).toContain("A new day has begun. The amount was saved for Thursday 5 March.");
    expect((await user.today()).habits[0].days.slice(-2).map((day) => day.amount)).toEqual([4, 0]);
  });
});

describe("while a save of the amount editor is on its way", () => {
  test("test_the_editor_cannot_be_cancelled_until_the_answer", async () => {
    const { user } = await userWith(KM, 3);
    const page = await open(TodayPage, user);
    clickInList(page, "Water");
    expect(page.find(ModalDialog).locked).toBe(false);

    const answer = page.find(AmountForm).save("5.125", 3);

    expect(page.find(ModalDialog).locked).toBe(true);
    expect(page.html()).toContain('<button type="button" disabled="">Cancel</button>');
    expect(await answer).not.toBeNull();
    expect(page.find(ModalDialog).locked).toBe(false);
    expect(page.html()).toContain('<button type="button">Cancel</button>');
  });

  test("test_its_answer_does_not_close_an_editor_opened_after_it", async () => {
    const { user } = await userWith(KM, 3, MONDAY);
    const page = await open(HistoryPage, user);
    clickDay(page, "Water, Monday 2 March 2026");

    const answer = page.find(AmountForm).save("6", 3);
    page.find(ModalDialog).onClose();
    clickDay(page, "Water, Tuesday 3 March 2026");
    expect(await answer).toBeNull();

    expect(page.html()).toContain("Monday 2 March 2026: 6 of 10 km");
    expect(page.html()).toContain('<p id="amount-day" class="amount-day">Tuesday 3 March 2026</p>');
  });
});

describe("a tap on a day in the history view", () => {
  test.each([{ tracking: ADD_ONE }, { tracking: KM }])(
    "test_a_tap_opens_the_editor_for_that_day: $tracking.mode", async ({ tracking }) => {
      const { user } = await userWith(tracking, 3, MONDAY);
      const page = await open(HistoryPage, user);

      clickDay(page, "Water, Monday 2 March 2026");

      expect(page.html()).toContain('<p id="amount-day" class="amount-day">Monday 2 March 2026</p>');
      expect(await page.find(AmountForm).save(String(tracking.goal), 3)).toBeNull();

      expect(page.html()).not.toContain('class="amount-editor"');
      expect(page.html()).toMatch(
        new RegExp(`class="day done monday" aria-pressed="true" aria-label="Water, Monday 2 March 2026"[^>]* title="Monday 2 March 2026: ${tracking.goal} of ${tracking.goal}`));
    });

  test("test_a_day_below_its_goal_is_partly_filled_and_says_so", async () => {
    const { user } = await userWith(KM, 5.25, MONDAY);

    const html = (await open(HistoryPage, user)).html();

    expect(html).toMatch(/class="day partly-filled monday" aria-pressed="false" aria-label="Water, Monday 2 March 2026"/);
    expect(html).toContain('title="Monday 2 March 2026: 5.25 of 10 km, partly filled"');
    expect(html).toContain('title="Tuesday 3 March 2026: 0 of 10 km"');
    expect(html.match(/partly-filled/g)).toHaveLength(1);
  });

  test("test_a_yes_or_no_habits_day_is_marked_at_once", async () => {
    const user = await newUser("amount-pages", NOW, ["Read"]);
    const page = await open(HistoryPage, user);

    clickDay(page, "Read, Monday 2 March 2026");

    await vi.waitFor(() => expect(page.html()).toContain('class="day done monday"'));
    expect(page.html()).not.toContain("amount-editor");
  });
});

describe("a habit's row on the main screen", () => {
  test("test_a_day_below_its_goal_fills_the_ring_in_part_and_is_read_as_partly_filled", async () => {
    const { user, id } = await userWith(ADD_ONE, 3);

    const html = (await open(TodayPage, user)).html();

    expect(html).toContain(`aria-pressed="false" aria-label="Water" aria-describedby="amount-${id}"`);
    expect(html).toContain('style="--filled:37%"');
    expect(html).toContain('<span>3 of 8</span><span class="sr-only">Partly filled today</span>');
    expect(html).toContain('<span class="sr-only">Not done today</span>');
    expect(html).toContain("<li><span>Thursday 5 March 2026: not done</span><span>, 3 of 8, partly filled</span></li>");
    expect(html).toMatch(/<button type="button" aria-haspopup="dialog" aria-label="Enter total of Water">Enter total<\/button>/);
  });

  test("test_a_day_at_its_goal_is_done_and_no_longer_partly_filled", async () => {
    const { user } = await userWith(KM, 10);

    const html = (await open(TodayPage, user)).html();

    expect(html).toContain('aria-pressed="true" aria-label="Water"');
    expect(html).toContain("<span>10 of 10 km</span>");
    expect(html).toContain("1 of 1 done today");
    expect(html.toLowerCase()).not.toContain("partly filled");
  });

  test.each([
    { amount: 1, goal: 200, filled: 8 },
    { amount: 0.01, goal: 10, filled: 8 },
    { amount: 0, goal: 200, filled: 0 },
  ])("test_the_ring_shows_any_amount_however_small_and_nothing_for_none: $amount of $goal", async ({ amount, goal, filled }) => {
    const { user } = await userWith({ ...KM, goal }, amount);

    const html = (await open(TodayPage, user)).html();

    expect(html).toContain(`style="--filled:${filled}%"`);
  });

  test.each([0, 3, 8, 9])("test_todays_amount_is_the_only_element_with_its_exact_text: %d of 8", async (amount) => {
    const { user } = await userWith(ADD_ONE, amount);

    const html = (await open(TodayPage, user)).html();

    expect(html.split(`>${amount} of 8<`)).toHaveLength(2);
  });
});

describe("the amount editor", () => {
  const day: EditedDay = {
    habit: { id: "w", name: "Water", colour: "blue", icon: "glass", tracking: KM }, date: MONDAY, amount: 5.25, isToday: false,
  };
  const render = (edited: EditedDay) =>
    renderToStaticMarkup(createElement(AmountForm, { day: edited, save: async () => null, saving: false, cancel: () => {} }));

  test("test_it_shows_the_habit_the_day_the_amount_with_its_unit_and_the_progress", () => {
    const html = render(day);

    expect(html).toMatch(/<h2 id="amount-habit">.*<span>Water<\/span><\/h2><p id="amount-day" class="amount-day">Monday 2 March 2026<\/p>/);
    expect(html).toMatch(/<label for="amount">Amount<\/label><span id="amount-unit">in km<\/span>/);
    expect(html).toMatch(/<input id="amount"[^>]*value="5.25"\/>/);
    expect(html).toContain('role="progressbar" aria-label="Progress towards the goal" aria-valuemin="0" aria-valuemax="100" aria-valuenow="52"');
    expect(html).toContain("52% of the goal of 10 km");
    const buttons = [...html.matchAll(/<button type="[a-z]+"(?: aria-label="([^"]*)")?[^>]*>(.*?)<\/button>/g)];
    expect(buttons.map(([, label, text]) => label ?? text)).toEqual(
      ["Minus one", "Add one", "Add five", "Set to the goal", "Return to 0", "Cancel", "Save"]);
  });

  test.each([
    { amount: 0.29, goal: 0.29, percent: 100 },
    { amount: 9.99, goal: 10, percent: 99 },
    { amount: 9, goal: 8, percent: 112 },
  ])("test_progress_is_a_percentage_rounded_down: $amount of $goal is $percent", ({ amount, goal, percent }) => {
    expect(render({ ...day, amount, habit: { ...day.habit, tracking: { ...KM, goal } } }))
      .toContain(`${percent}% of the goal of ${goal} km</p>`);
  });

  test("test_the_buttons_step_the_number_typed_and_never_below_0", () => {
    expect([stepped("5", -1, 0), stepped("0", -1, 0), stepped("0.5", -1, 0), stepped("8.2", -1, 0)])
      .toEqual(["4", "0", "0", "7.2"]);
    expect([stepped("5.25", 1, 0), stepped("3", 5, 0), stepped("", 1, 0), stepped("five", 1, 0)])
      .toEqual(["6.25", "8", "1", "1"]);
    // A goal is not stepped down below 1, nor up to it from under it; an empty field becomes 1, as 0 is no goal.
    expect([stepped("2", -1, 1), stepped("1", -1, 1), stepped("0.5", -1, 1), stepped("", -1, 1), stepped("0", -1, 1)])
      .toEqual(["1", "1", "0.5", "1", "1"]);
  });

  test.each([
    { name: "Minus one", sent: "4.25" },
    { name: "Add one", sent: "6.25" },
    { name: "Add five", sent: "10.25" },
    { name: "Set to the goal", sent: "10" },
    { name: "Return to 0", sent: "0" },
  ])("test_a_button_writes_its_number_in_the_field_and_save_sends_it: $name", async ({ name, sent }) => {
    const save = vi.fn(async () => null);
    const editor = new OpenPage(() => AmountForm({ day, save, saving: false, cancel: () => {} }));

    if (name.endsWith("one")) click(Stepper, editor.find(Stepper), name);
    else editor.find<{ onClick: () => void }>("button", { children: name }).onClick();

    expect(editor.find(Stepper).text).toBe(sent);
    expect(save).not.toHaveBeenCalled();
    editor.find<{ onSubmit: (event: object) => void }>("form").onSubmit({ preventDefault: () => {} });
    expect(save).toHaveBeenCalledExactlyOnceWith(sent, 5.25);
  });
});

describe("the habit's form", () => {
  const choices = { categories: [], add: async () => null };
  const names = (html: string) => [...html.matchAll(/<legend>(.*?)<\/legend>|<label class="field-label"[^>]*>(.*?)<\/label>/g)]
    .map(([, legend, label]) => legend ?? label);

  test("test_a_new_habit_chooses_among_three_modes_with_yes_or_no_checked", () => {
    const html = renderToStaticMarkup(
      createElement(NewHabitDialog, { open: true, choices, create: async () => null, onClose: () => {} }));

    expect([...html.matchAll(/<input type="radio" name="tracking"( checked="")? value="([^"]*)"\/><span>([^<]*)/g)]
      .map(([, checked, value, label]) => [value, label, checked !== undefined]))
      .toEqual([["yes-or-no", "Yes or no", true], ["count", "Count", false], ["measure", "Measure", false]]);
    expect(names(html)).toEqual(["Name", "Tracking", "Colour", "Icon", "Or an emoji", "Categories", "New category"]);
  });

  test.each([
    { tracking: ENTER_TOTAL, fields: ["Daily goal", "On tap"] },
    { tracking: KM, fields: ["Unit", "Daily goal"] },
  ])("test_editing_a_habit_offers_its_settings_and_no_mode: $tracking.mode", ({ tracking, fields }) => {
    const html = renderToStaticMarkup(createElement(EditHabitDialog, {
      habit: { name: "Water", colour: "blue", icon: "glass", tracking: trackingToAsk(tracking), categories: [] }, choices,
      save: async () => null, archive: async () => null, onClose: () => {},
    }));

    expect(names(html)).toEqual(["Name", ...fields, "Colour", "Icon", "Or an emoji", "Categories", "New category"]);
    expect(html).toMatch(new RegExp(`<input id="habit-goal"[^>]* value="${tracking.goal}"/>`));
    if (tracking.mode === "measure") expect(html).toMatch(/<input id="habit-unit"[^>]* value="km"\/>/);
    else expect(html).toContain('<input type="radio" name="on-tap" checked="" value="enter-total"/>');
    expect(html).not.toContain('name="tracking"');
  });
});

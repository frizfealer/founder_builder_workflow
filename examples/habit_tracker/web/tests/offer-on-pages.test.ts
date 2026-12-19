// The pages that show the full version's prices: the settings, and the offer to pay that the main screen and the list of
// archived habits open when the server refuses one more active habit (rules 8 and 8a). Each page's own code runs against
// the product, whose HTTP API it asks as a signed-in user. There is no browser here, so OpenPage below plays React for
// the page component alone, keeping its state and running its effects; what the page holds is rendered by React itself.
// The buttons to the payment page, which the settings and the offer share, are played the same way, by themselves. So is
// what the same pages show once a payment has ended: the warning, the choice of three and the settings (rule 7).
import pg from "pg";
import { isValidElement, type ComponentType, type ReactElement, type ReactNode } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { afterAll, afterEach, describe, expect, inject, test, vi } from "vitest";
import ArchivedPage from "../app/archived/page";
import { ChooseHabitsDialog } from "../app/choose-habits";
import { ConfirmDialog } from "../app/confirm";
import { FullVersion, ManagePayment, OfferDialog, PayButtons } from "../app/full-version";
import { NewHabitDialog, type HabitAsked } from "../app/new-habit";
import TodayPage from "../app/page";
import { ReadOnlyWarning } from "../app/read-only-warning";
import SettingsPage from "../app/settings/page";
import { TodaysHabits } from "../app/todays-habits";
import { cancelWhileRetried } from "./stripe";
import { newUser } from "./users";
import type { Visitor } from "./visitor";

const database = new pg.Pool({ connectionString: inject("databaseUrl") });
afterAll(() => database.end());

type Hooks = {
  useState: (start: unknown) => [unknown, (next: unknown) => void];
  useEffect: (effect: () => void, deps: unknown[]) => void;
};

/** The hooks of the page being rendered by an OpenPage, or null while React itself renders. */
const playing = vi.hoisted(() => ({ hooks: null as Hooks | null }));

vi.mock("react", async (importReact) => {
  const react = await importReact<typeof import("react")>();
  return {
    ...react,
    useState: (start: unknown) => (playing.hooks ?? react).useState(start),
    useEffect: (effect: () => void, deps: unknown[]) => (playing.hooks ?? react).useEffect(effect, deps),
  };
});

class OpenPage {
  private readonly states: unknown[] = [];
  private readonly effects: unknown[][] = [];

  constructor(private readonly page: () => ReactNode) {}

  /** What the page holds now, after the effects that are due. */
  private tree(): ReactNode {
    const due: (() => void)[] = [];
    let stateCount = 0;
    let effectCount = 0;
    playing.hooks = {
      useState: (start) => {
        const at = stateCount++;
        if (!(at in this.states)) this.states[at] = typeof start === "function" ? start() : start;
        return [this.states[at], (next) => {
          this.states[at] = typeof next === "function" ? next(this.states[at]) : next;
        }];
      },
      useEffect: (effect, deps) => {
        const at = effectCount++;
        if (this.effects[at]?.every((dep, i) => Object.is(dep, deps[i]))) return;
        this.effects[at] = deps;
        due.push(effect);
      },
    };
    try {
      return this.page();
    } finally {
      playing.hooks = null;
      for (const effect of due) effect();
    }
  }

  html(): string {
    return renderToStaticMarkup(this.tree());
  }

  /** The props of the one element the page itself holds of this component or tag, and with these props. */
  find<Props>(type: ComponentType<Props> | string, having: Record<string, unknown> = {}): Props {
    const found: ReactElement<Props>[] = [];
    const look = (node: ReactNode) => {
      if (Array.isArray(node)) node.forEach(look);
      if (!isValidElement<Record<string, unknown>>(node)) return;
      if (node.type === type && Object.entries(having).every(([name, value]) => node.props[name] === value)) {
        found.push(node as ReactElement<Props>);
      }
      look(node.props.children as ReactNode);
    };
    look(this.tree());
    expect(found, `elements found on the page: ${this.html()}`).toHaveLength(1);
    return found[0].props;
  }
}

/** Makes every request a page sends by its path go to the product as `user`'s. */
function actAs(user: Visitor) {
  const overNetwork = fetch;
  vi.stubGlobal("fetch", async (asked: string | URL, init?: RequestInit) => {
    // The page asks by path; the visitor, which then asks the product, by whole address.
    if (typeof asked !== "string") return overNetwork(asked, init);
    const body = init?.body === undefined ? undefined : JSON.parse(init.body as string);
    const answer = await user.call(init?.method ?? "GET", asked, body);
    return Response.json(answer.body, { status: answer.status });
  });
}

async function open(page: () => ReactNode, user: Visitor): Promise<OpenPage> {
  actAs(user);
  const opened = new OpenPage(page);
  await vi.waitFor(() => expect(opened.html()).toContain("<h1>"));
  return opened;
}

afterEach(() => vi.unstubAllGlobals());

const NOW = "2026-03-05T12:00:00Z";
const PRICES = ["3 US dollars a month", "20 US dollars a year"];
const pricesOn = (page: OpenPage) => page.html().match(/\d+ US dollars[^<]*/g);
const namesOn = async (user: Visitor) => (await user.today()).habits.map((habit) => habit.name);

/** A user whose payment is made and whose event Stripe has not sent. */
async function payingUser(habits: string[]): Promise<Visitor> {
  const user = await newUser("offer-on-pages", NOW, habits);
  await user.call("PUT", "/api/test/stripe", { accepts: true, sendsEvents: false });
  const { paymentPage } = (await user.call("POST", "/api/payment", { period: "month" })).body;
  await user.open((await user.call("POST", paymentPage)).location!);
  return user;
}

const COOK: HabitAsked = { name: "Cook", colour: "green", icon: "book", categories: [] };

describe("the pages that show the full version's prices", () => {
  test("test_settings_show_the_same_two_prices", async () => {
    const page = await open(SettingsPage, await newUser("offer-on-pages", NOW, []));

    expect(page.html()).toContain("<h1>Settings</h1>");
    expect(pricesOn(page)).toEqual(PRICES);
  });

  test("test_a_fourth_habit_created_closes_its_form_and_opens_the_offer", async () => {
    const user = await newUser("offer-on-pages", NOW, ["Read", "Walk", "Water"]);
    const page = await open(TodayPage, user);
    page.find<{ onClick: () => void }>("button", { children: "New habit" }).onClick();
    expect(page.find(NewHabitDialog).open).toBe(true);
    expect(pricesOn(page)).toBeNull();

    await page.find(NewHabitDialog).create(COOK);

    expect(page.find(NewHabitDialog).open).toBe(false);
    expect(pricesOn(page)).toEqual(PRICES);
    page.find(OfferDialog).onClose();
    expect(pricesOn(page)).toBeNull();
    expect(await namesOn(user)).toEqual(["Read", "Walk", "Water"]);
  });

  test("test_a_habit_created_within_the_limit_opens_no_offer", async () => {
    const user = await newUser("offer-on-pages", NOW, ["Read", "Walk"]);
    const page = await open(TodayPage, user);

    await page.find(NewHabitDialog).create(COOK);

    expect(pricesOn(page)).toBeNull();
    expect(await namesOn(user)).toEqual(["Cook", "Read", "Walk"]);
  });

  test("test_a_fourth_habit_restored_opens_the_offer_and_closing_it_the_list_to_choose_from", async () => {
    const user = await newUser("offer-on-pages", NOW, ["Stretch"]);
    await user.call("POST", `/api/habits/${(await user.today()).habits[0].id}/archive`);
    for (const name of ["Water", "Walk", "Read"]) await user.call("POST", "/api/habits", { ...COOK, name });
    const page = await open(ArchivedPage, user);
    page.find<{ onClick: () => void }>("button", { "aria-label": "Restore Stretch" }).onClick();
    expect(pricesOn(page)).toBeNull();

    page.find(ConfirmDialog).confirm();

    await vi.waitFor(() => expect(pricesOn(page)).toEqual(PRICES));
    expect(page.find(ChooseHabitsDialog).habits).toBeNull();
    page.find(OfferDialog).onClose();
    await vi.waitFor(() => expect(page.find(ChooseHabitsDialog).habits?.map((habit) => habit.name))
      .toEqual(["Read", "Walk", "Water", "Stretch"]));
    expect(pricesOn(page)).toBeNull();
    expect(await namesOn(user)).toEqual(["Read", "Walk", "Water"]);
  });
});

/** A browser's window, as far as the buttons to the payment page use it; `show` tells them the page is shown. */
function stubWindow() {
  const assign = vi.fn<(address: string) => void>();
  const browser = Object.assign(new EventTarget(), { location: { assign } });
  vi.stubGlobal("window", browser);
  const show = ({ persisted }: { persisted: boolean }) =>
    browser.dispatchEvent(Object.assign(new Event("pageshow"), { persisted }));
  return { assign, show };
}

const click = (buttons: OpenPage, button: string) =>
  buttons.find<{ onClick: () => void }>("button", { children: button }).onClick();
const disabledOn = (buttons: OpenPage) => ["Pay monthly", "Pay yearly"].map(
  (button) => buttons.find<{ disabled: boolean }>("button", { children: button }).disabled);

describe("paying from the pages", () => {
  test.each([
    { button: "Pay monthly", price: "3 US dollars a month" },
    { button: "Pay yearly", price: "20 US dollars a year" },
  ])("test_the_button_leads_to_the_payment_page_for_its_price: $button", async ({ button, price }) => {
    const user = await newUser("offer-on-pages", NOW, []);
    actAs(user);
    const { assign } = stubWindow();
    const buttons = new OpenPage(() => PayButtons({}));

    click(buttons, button);

    await vi.waitFor(() => expect(assign).toHaveBeenCalledOnce());
    expect((await user.open(assign.mock.calls[0][0])).body).toContain(price);
  });

  test("test_the_buttons_stay_disabled_on_the_way_to_the_payment_page_until_the_browser_shows_the_page_again", async () => {
    actAs(await newUser("offer-on-pages", NOW, []));
    const { assign, show } = stubWindow();
    const buttons = new OpenPage(() => PayButtons({}));
    expect(disabledOn(buttons)).toEqual([false, false]);

    click(buttons, "Pay monthly");

    expect(disabledOn(buttons)).toEqual([true, true]);
    await vi.waitFor(() => expect(assign).toHaveBeenCalledOnce());
    expect(disabledOn(buttons)).toEqual([true, true]);
    show({ persisted: false });
    expect(disabledOn(buttons)).toEqual([true, true]);
    show({ persisted: true });
    expect(disabledOn(buttons)).toEqual([false, false]);
  });

  test("test_a_payment_refused_says_why_and_leads_nowhere", async () => {
    actAs(await payingUser([]));
    const { assign } = stubWindow();
    const buttons = new OpenPage(() => PayButtons({}));

    click(buttons, "Pay yearly");

    await vi.waitFor(() => expect(buttons.html()).toContain(
      "The payment page was not opened: your payment is being confirmed, so there is no need to pay again."));
    expect(assign).not.toHaveBeenCalled();
    expect(disabledOn(buttons)).toEqual([false, false]);
  });

  test.each([
    { sendsEvents: false, says: "Your payment is being confirmed." },
    { sendsEvents: true, says: "You have the full version" },
  ])("test_settings_stop_offering_to_pay_when_the_user_has_paid_in_another_tab: $says", async ({ sendsEvents, says }) => {
    const user = await newUser("offer-on-pages", NOW, []);
    const page = await open(SettingsPage, user);
    await user.call("PUT", "/api/test/stripe", { accepts: true, sendsEvents });
    const { paymentPage } = (await user.call("POST", "/api/payment", { period: "month" })).body;
    await user.call("POST", paymentPage);
    expect(pricesOn(page)).toEqual(PRICES);
    const { assign } = stubWindow();
    const shown = page.find(FullVersion);
    const { onAlreadyPaid } = new OpenPage(() => FullVersion(shown)).find(PayButtons);

    click(new OpenPage(() => PayButtons({ onAlreadyPaid })), "Pay yearly");

    await vi.waitFor(() => expect(page.html()).toContain(says));
    expect(pricesOn(page)).toBeNull();
    expect(page.html()).not.toContain(">Pay ");
    expect(assign).not.toHaveBeenCalled();
  });

  test("test_settings_say_the_payment_is_being_confirmed_then_that_the_account_has_the_full_version", async () => {
    const user = await payingUser([]);
    const page = await open(SettingsPage, user);
    expect(page.html()).toContain("Your payment is being confirmed.");
    expect(pricesOn(page)).toBeNull();
    expect(page.html()).not.toContain("<button");

    await user.call("PUT", "/api/test/stripe", { accepts: true });

    await vi.waitFor(() => expect(page.html()).toContain("You have the full version"), { timeout: 5000 });
    expect(pricesOn(page)).toBeNull();
    expect(page.html()).not.toContain(">Pay ");
  });

  test("test_one_more_habit_while_the_payment_is_being_confirmed_opens_no_offer", async () => {
    const user = await payingUser(["Read", "Walk", "Water"]);
    const today = await open(TodayPage, user);

    expect(await today.find(NewHabitDialog).create(COOK))
      .toBe("The habit was not created: your payment is being confirmed, so try again in a moment.");
    expect(pricesOn(today)).toBeNull();

    const [habit] = (await user.today()).habits;
    await user.call("POST", `/api/habits/${habit.id}/archive`);
    await user.call("POST", "/api/habits", COOK);
    const archived = await open(ArchivedPage, user);
    archived.find<{ onClick: () => void }>("button", { "aria-label": "Restore Read" }).onClick();
    archived.find(ConfirmDialog).confirm();
    await vi.waitFor(() => expect(archived.html())
      .toContain("Read was not restored: your payment is being confirmed, so try again in a moment."));
    expect(pricesOn(archived)).toBeNull();
  });
});

/** A user who has paid, with five active habits, Read the oldest, whose subscription Stripe then reported as `ended`. */
async function userWhosePayment(ended: "lapsed" | "cancelled"): Promise<Visitor> {
  const user = await newUser("offer-on-pages", NOW, []);
  await user.call("PUT", "/api/test/stripe", { accepts: true });
  const { paymentPage } = (await user.call("POST", "/api/payment", { period: "month" })).body;
  await user.call("POST", paymentPage);
  for (const name of ["Read", "Walk", "Water", "Swim", "Stretch"]) await user.call("POST", "/api/habits", { ...COOK, name });
  expect((await user.call("POST", "/api/test/stripe/report", { subscription: ended })).status).toBe(200);
  return user;
}

const WARNING = "Some of your habits are read-only";
const readOnlyOn = async (user: Visitor) =>
  (await user.today()).habits.filter((habit) => habit.readOnly).map((habit) => habit.name).sort();

describe("the pages once a payment has ended", () => {
  test("test_the_warning_says_nothing_was_deleted_shows_no_price_and_its_way_to_pay_opens_the_offer", async () => {
    const page = await open(TodayPage, await userWhosePayment("lapsed"));
    expect(page.html()).toContain(WARNING);
    expect(page.html()).toContain("Nothing was deleted.");
    expect(pricesOn(page)).toBeNull();

    page.find(ReadOnlyWarning).pay();

    expect(pricesOn(page)).toEqual(PRICES);
  });

  test("test_the_three_chosen_from_all_active_habits_keep_working_and_the_warning_goes", async () => {
    const user = await userWhosePayment("lapsed");
    const page = await open(TodayPage, user);
    page.find(ReadOnlyWarning).choose();
    const { habits, save } = page.find(ChooseHabitsDialog);
    expect(page.html()).toContain("Choose which 3 habits keep working");
    expect(habits!.map((habit) => habit.name)).toEqual(["Stretch", "Swim", "Water", "Walk", "Read"]);

    const ids = habits!.map((habit) => habit.id);
    expect(await save({ chosen: [ids[0], ids[1], ids[4]], others: [ids[2], ids[3]] })).toBeNull();

    expect(page.find(ChooseHabitsDialog).habits).toBeNull();
    expect(page.html()).not.toContain(WARNING);
    expect(await readOnlyOn(user)).toEqual(["Walk", "Water"]);
    expect((await open(TodayPage, user)).html()).not.toContain(WARNING);
  });

  test("test_a_choice_made_meanwhile_in_another_tab_is_kept_and_shown", async () => {
    const user = await userWhosePayment("lapsed");
    const page = await open(TodayPage, user);
    page.find(ReadOnlyWarning).choose();
    const { habits, save } = page.find(ChooseHabitsDialog);
    const ids = habits!.map((habit) => habit.id);
    await user.call("PUT", "/api/habits/working", { chosen: ids.slice(0, 3) });

    expect(await save({ chosen: ids.slice(2), others: ids.slice(0, 2) })).toBeNull();

    expect(page.html()).toContain("Your habits have changed since the list was shown, so your choice was not saved.");
    expect(page.html()).not.toContain(WARNING);
    expect(await readOnlyOn(user)).toEqual(["Read", "Walk"]);
  });

  test("test_a_tap_on_a_page_opened_before_the_lapse_says_why_it_was_not_saved_and_shows_the_habit_read_only", async () => {
    const user = await userWhosePayment("cancelled");
    const page = await open(TodayPage, user);
    expect(page.html()).not.toContain("Read-only");
    await user.call("POST", "/api/test/stripe/report", { subscription: "lapsed" });

    const { habits, tap } = page.find(TodaysHabits);
    tap(habits[0].id, true);

    await vi.waitFor(() => expect(page.html())
      .toContain("The check-in was not saved: the habit is read-only on the free version."));
    expect(page.html()).toContain("Read-only");
  });

  test("test_a_read_only_habit_is_archived_after_a_question", async () => {
    const user = await userWhosePayment("lapsed");
    const page = await open(TodayPage, user);
    const { habits, archive } = page.find(TodaysHabits);

    archive(habits[0]);
    expect(page.find(ConfirmDialog).question).toMatch(/^Archive Stretch\? It keeps its days\./);
    expect(await namesOn(user)).toContain("Stretch");
    page.find(ConfirmDialog).confirm();

    await vi.waitFor(() => expect(page.find(ConfirmDialog).question).toBeNull());
    expect(page.find(TodaysHabits).habits.map((habit) => habit.name)).toEqual(["Swim", "Water", "Walk", "Read"]);
  });

  test("test_restoring_a_habit_past_the_limit_brings_the_offer_and_no_list_that_archives_the_read_only_ones", async () => {
    const user = await userWhosePayment("lapsed");
    await user.call("POST", `/api/habits/${(await user.today()).habits[0].id}/archive`);
    const page = await open(ArchivedPage, user);
    page.find<{ onClick: () => void }>("button", { "aria-label": "Restore Stretch" }).onClick();
    page.find(ConfirmDialog).confirm();
    await vi.waitFor(() => expect(pricesOn(page)).toEqual(PRICES));

    page.find(OfferDialog).onClose();

    await vi.waitFor(() => expect(page.html())
      .toContain("Stretch was not restored: the free version allows 3 active habits."));
    expect(page.find(ChooseHabitsDialog).habits).toBeNull();
    expect(await namesOn(user)).toEqual(["Swim", "Water", "Walk", "Read"]);
  });

  test("test_settings_say_until_which_day_a_cancelled_full_version_lasts_and_then_offer_it_again", async () => {
    const user = await userWhosePayment("cancelled");
    const page = await open(SettingsPage, user);

    expect(page.html()).toContain("You have the full version: you can have any number of active habits.");
    expect(page.html()).toContain("The full version lasts until Sunday 5 April 2026.");
    expect(pricesOn(page)).toBeNull();

    await user.call("POST", "/api/test/stripe/report", { subscription: "lapsed" });
    expect(pricesOn(await open(SettingsPage, user))).toEqual(PRICES);
  });

  test("test_settings_offer_no_second_payment_while_the_card_is_tried_for_a_cancelled_subscription", async () => {
    const user = await userWhosePayment("cancelled");
    const opened = await open(SettingsPage, user);
    // Stripe's event goes to the product as signed, not as a request of the page's.
    vi.unstubAllGlobals();
    await cancelWhileRetried(database, user);

    const page = await open(SettingsPage, user);

    expect(page.html()).toContain("Your subscription is cancelled, but Stripe is still trying your card");
    expect(pricesOn(page)).toBeNull();
    // A page opened before shows the same once it is told that there is nothing to pay or manage as it did.
    opened.find(ManagePayment).onNothingToManage();
    await vi.waitFor(() => expect(opened.html()).toEqual(page.html()));
  });

  test("test_manage_payment_leads_to_stripe_s_page_for_it", async () => {
    const user = await userWhosePayment("cancelled");
    const page = await open(SettingsPage, user);
    const { assign } = stubWindow();
    const shown = page.find(ManagePayment);

    click(new OpenPage(() => ManagePayment(shown)), "Manage payment");

    await vi.waitFor(() => expect(assign).toHaveBeenCalledOnce());
    expect((await user.open(assign.mock.calls[0][0])).body).toContain("<h1>Manage payment</h1>");
  });
});

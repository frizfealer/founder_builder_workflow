// The pages that show the full version's prices: the settings, and the offer to pay that the main screen and the list of
// archived habits open when the server refuses one more active habit (rules 8 and 8a). Each page's own code runs against
// the product, whose HTTP API it asks as a signed-in user. There is no browser here, so OpenPage below plays React for
// the page component alone, keeping its state and running its effects; what the page holds is rendered by React itself.
// The buttons to the payment page, which the settings and the offer share, are played the same way, by themselves.
import { isValidElement, type ComponentType, type ReactElement, type ReactNode } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { afterEach, describe, expect, test, vi } from "vitest";
import ArchivedPage from "../app/archived/page";
import { ChooseHabitsDialog } from "../app/choose-habits";
import { ConfirmDialog } from "../app/confirm";
import { OfferDialog, PayButtons } from "../app/full-version";
import { NewHabitDialog, type HabitAsked } from "../app/new-habit";
import TodayPage from "../app/page";
import SettingsPage from "../app/settings/page";
import { newUser } from "./users";
import type { Visitor } from "./visitor";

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

/** Opens a page of the product as `user`, and waits until its heading is shown. */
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

describe("paying from the pages", () => {
  test.each([
    { button: "Pay monthly", price: "3 US dollars a month" },
    { button: "Pay yearly", price: "20 US dollars a year" },
  ])("test_the_button_leads_to_the_payment_page_for_its_price: $button", async ({ button, price }) => {
    const user = await newUser("offer-on-pages", NOW, []);
    actAs(user);
    const assign = vi.fn<(address: string) => void>();
    vi.stubGlobal("window", { location: { assign } });
    const buttons = new OpenPage(PayButtons);

    buttons.find<{ onClick: () => void }>("button", { children: button }).onClick();

    await vi.waitFor(() => expect(assign).toHaveBeenCalledOnce());
    expect((await user.open(assign.mock.calls[0][0])).body).toContain(price);
    await vi.waitFor(() => expect(buttons.find("button", { children: button })).toHaveProperty("disabled", false));
  });

  test("test_a_payment_refused_says_why_and_leads_nowhere", async () => {
    actAs(await payingUser([]));
    const assign = vi.fn();
    vi.stubGlobal("window", { location: { assign } });
    const buttons = new OpenPage(PayButtons);

    buttons.find<{ onClick: () => void }>("button", { children: "Pay yearly" }).onClick();

    await vi.waitFor(() => expect(buttons.html()).toContain(
      "The payment page was not opened: your payment is being confirmed, so there is no need to pay again."));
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
    expect(page.html()).not.toContain("<button");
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

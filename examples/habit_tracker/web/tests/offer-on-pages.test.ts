// The pages that show the full version's prices: the settings, and the offer to pay that the main screen and the list of
// archived habits open when the server refuses one more active habit (rules 8 and 8a). Each page's own code runs against
// the product, whose HTTP API it asks as a signed-in user. There is no browser here, so OpenPage below plays React for
// the page component alone, keeping its state and running its effects; what the page holds is rendered by React itself.
import { isValidElement, type ComponentType, type ReactElement, type ReactNode } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { afterEach, describe, expect, test, vi } from "vitest";
import ArchivedPage from "../app/archived/page";
import { ChooseHabitsDialog } from "../app/choose-habits";
import { ConfirmDialog } from "../app/confirm";
import { OfferDialog } from "../app/full-version";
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

/** Opens a page of the product as `user`, and waits until its heading is shown. */
async function open(page: () => ReactNode, user: Visitor): Promise<OpenPage> {
  const overNetwork = fetch;
  vi.stubGlobal("fetch", async (asked: string | URL, init?: RequestInit) => {
    // The page asks by path; the visitor, which then asks the product, by whole address.
    if (typeof asked !== "string") return overNetwork(asked, init);
    const body = init?.body === undefined ? undefined : JSON.parse(init.body as string);
    const answer = await user.call(init?.method ?? "GET", asked, body);
    return Response.json(answer.body, { status: answer.status });
  });
  const opened = new OpenPage(page);
  await vi.waitFor(() => expect(opened.html()).toContain("<h1>"));
  return opened;
}

afterEach(() => vi.unstubAllGlobals());

const NOW = "2026-03-05T12:00:00Z";
const PRICES = ["3 US dollars a month", "20 US dollars a year"];
const pricesOn = (page: OpenPage) => page.html().match(/\d+ US dollars[^<]*/g);
const namesOn = async (user: Visitor) => (await user.today()).habits.map((habit) => habit.name);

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

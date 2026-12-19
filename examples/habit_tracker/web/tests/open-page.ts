// A page of the product opened without a browser, for the tests of what a page does with the HTTP API's answers: the
// page's own code runs against the product, and what it holds is rendered by React itself. A test imports this module
// before the page, so that the page gets the hooks played here.
import { isValidElement, type ComponentType, type ReactElement, type ReactNode } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { expect, vi } from "vitest";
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

/**
 * A page component kept open: its state is kept and its effects run as React would, for the page component and the hooks it
 * calls, and not for the components it holds, whose props a test reads with `find`.
 */
export class OpenPage {
  private readonly states: unknown[] = [];
  private readonly effects: unknown[][] = [];

  constructor(private readonly page: () => ReactNode) {}

  /** What the page holds now. The effects then due run after it is rendered, so a state they set shows at the next call. */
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

/** Makes every request a page sends by its path go to the product as `user`'s, until vi.unstubAllGlobals(). */
export function actAs(user: Visitor) {
  const overNetwork = fetch;
  vi.stubGlobal("fetch", async (asked: string | URL, init?: RequestInit) => {
    // The page asks by path; the visitor, which then asks the product, by whole address.
    if (typeof asked !== "string") return overNetwork(asked, init);
    const body = init?.body === undefined ? undefined : JSON.parse(init.body as string);
    const answer = await user.call(init?.method ?? "GET", asked, body);
    return Response.json(answer.body, { status: answer.status });
  });
}

export async function open(page: () => ReactNode, user: Visitor): Promise<OpenPage> {
  actAs(user);
  const opened = new OpenPage(page);
  await vi.waitFor(() => expect(opened.html()).toContain("<h1>"));
  return opened;
}

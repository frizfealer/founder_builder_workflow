// A browser, as the product's own tests play one over the HTTP API: its cookies, which are its sign-in, its address and
// its time zone, which the page sends with each request.
import { randomInt } from "node:crypto";
import { expect, inject } from "vitest";
import type { ShownDay, Tracking } from "../lib/tracking";

export type TodayView = {
  email: string | null;
  today: string;
  timeZone: string;
  habits: {
    id: string;
    name: string;
    colour: string;
    icon: string;
    tracking: Tracking;
    days: ShownDay[];
    weeks: { start: string; done: number }[];
    streak: { current: number; best: number };
    categories: string[];
    readOnly: boolean;
  }[];
  categories: { name: string; readyMade: boolean }[];
  readOnlyWarning: boolean;
};

export type Answer = { status: number; body: any; location: string | null; setCookies: string[] };

// Better Auth counts sign-in requests by the address they come from. Each test file loads this module afresh, so it
// takes a network of its own, and its visitors never share an address, nor a count, with another file's.
const NETWORK = `10.${randomInt(256)}.${randomInt(256)}`;
let visitors = 0;

export class Visitor {
  readonly cookies = new Map<string, string>();
  private readonly address = `${NETWORK}.${++visitors}`;

  constructor(readonly timeZone = "Asia/Tokyo", readonly product = inject("baseUrl")) {}

  async call(method: string, pathOrUrl: string, body?: unknown): Promise<Answer> {
    const headers: Record<string, string> = {
      origin: this.product,
      "x-forwarded-for": this.address,
      "time-zone": this.timeZone,
    };
    if (body !== undefined) headers["content-type"] = "application/json";
    if (this.cookies.size > 0) headers.cookie = [...this.cookies].map(([name, value]) => `${name}=${value}`).join("; ");
    const response = await fetch(new URL(pathOrUrl, this.product), {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
      redirect: "manual",
    });
    const setCookies = response.headers.getSetCookie();
    for (const cookie of setCookies) {
      const [pair] = cookie.split(";");
      const name = pair.slice(0, pair.indexOf("="));
      const value = pair.slice(pair.indexOf("=") + 1);
      if (value === "" || /max-age=0(;|$)/i.test(cookie)) this.cookies.delete(name);
      else this.cookies.set(name, value);
    }
    const text = await response.text();
    let parsed: unknown = text;
    try {
      parsed = JSON.parse(text);
    } catch {
      // not JSON, such as a redirect's empty body
    }
    const location = response.headers.get("location");
    // A redirect's address, made whole where the product gave only its path, as a browser reads it.
    const whole = location === null ? null : new URL(location, this.product).href;
    return { status: response.status, body: parsed, location: whole, setCookies };
  }

  async today(): Promise<TodayView> {
    const { status, body } = await this.call("GET", "/api/today");
    expect(status, JSON.stringify(body)).toBe(200);
    return body;
  }

  /** Asks for a sign-in link to be sent to `email`, and gives back the link in the email that arrives. */
  async askForLink(email: string): Promise<string> {
    const asked = await this.call("POST", "/api/auth/sign-in/magic-link", {
      email, callbackURL: "/", errorCallbackURL: "/?failed=email",
    });
    expect(asked.status, JSON.stringify(asked.body)).toBe(200);
    const emails: { to: string; text: string }[] = (await this.call("GET", "/api/test/emails")).body.emails;
    const last = emails.filter((sent) => sent.to === email).at(-1);
    const link = last?.text.match(/https?:\/\/\S+/)?.[0];
    if (!link) throw new Error(`no link arrived at ${email}`);
    return link;
  }

  /** Opens a link from an email; gives back where the product sent the browser. */
  async open(link: string): Promise<Answer> {
    return this.call("GET", link);
  }

  async signInByLink(email: string): Promise<void> {
    const opened = await this.open(await this.askForLink(email));
    expect(opened.location, "sent back to the habit tracker, signed in").toBe(`${this.product}/`);
  }

  /** Signs in with Google, which the stand-in makes confirm `account`, or refuse when it is null. */
  async signInWithGoogle(account: { email: string; name: string } | null): Promise<Answer> {
    expect((await this.call("PUT", "/api/test/google", { account })).status).toBe(200);
    const started = await this.call("POST", "/api/auth/sign-in/social", {
      provider: "google", callbackURL: "/", errorCallbackURL: "/?failed=google",
    });
    expect(started.status, JSON.stringify(started.body)).toBe(200);
    const atGoogle = await this.call("GET", started.body.url);
    expect(atGoogle.status).toBe(302);
    return this.call("GET", atGoogle.location!);
  }

  signedIn(): boolean {
    return [...this.cookies.keys()].some((name) => name.endsWith("session_token"));
  }
}

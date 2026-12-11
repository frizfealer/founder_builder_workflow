// Sign-in (build order step 2; decisions.md section (b), row "Account"; rule 1; AD-7) through the HTTP API, on fresh
// databases (AD-4). Most tests use the product as `npm run start:local` starts it, with the stand-ins for Google and
// the email service, its fixed user turned off so that a request with no sign-in is refused as live, and the clock
// moved through its movable clock (AD-5). Those of the live product's refusals use the second product, started with
// the test switches setting off. Each visitor keeps its own cookies and comes from an address of its own.
import { readFileSync } from "node:fs";
import pg from "pg";
import { afterAll, beforeAll, describe, expect, inject, test } from "vitest";

const baseUrl = inject("baseUrl");
const liveLikeUrl = inject("liveLikeUrl");
const database = new pg.Pool({ connectionString: inject("databaseUrl") });
const liveLikeDatabase = new pg.Pool({ connectionString: inject("liveLikeDatabaseUrl") });
afterAll(() => Promise.all([database.end(), liveLikeDatabase.end()]));

type TodayView = {
  email: string | null;
  today: string;
  timeZone: string;
  habits: { id: string; name: string; days: { date: string; done: boolean }[] }[];
};

type Answer = { status: number; body: any; location: string | null; setCookies: string[] };

let visitors = 0;

/** A browser: its cookies, its address and its time zone, which the page sends with each request. */
class Visitor {
  readonly cookies = new Map<string, string>();
  private readonly address = `192.0.2.${++visitors}`;

  constructor(readonly timeZone = "Asia/Tokyo", readonly product = baseUrl) {}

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

async function setClock(now: string) {
  expect((await new Visitor().call("PUT", "/api/test/clock", { now })).status).toBe(200);
}

/** The account row of the person signed in with `email`, as stored. */
async function storedAccount(email: string) {
  const { rows } = await database.query(
    `SELECT a.id, a.time_zone FROM accounts a JOIN auth_users u ON u.id = a.user_id WHERE u.email = $1`,
    [email]);
  return rows;
}

async function storedDays(habitId: string): Promise<string[]> {
  const { rows } = await database.query(
    "SELECT to_char(day, 'YYYY-MM-DD') AS day FROM day_records WHERE habit_id = $1 ORDER BY day", [habitId]);
  return rows.map((row) => row.day);
}

const isRefused = (answer: Answer) => answer.status === 401;

describe("a request with no signed-in account, as on the live product", () => {
  test("test_every_endpoint_of_habits_check_ins_and_the_account_answers_401", async () => {
    const visitor = new Visitor("Asia/Tokyo", liveLikeUrl);
    const fixedHabit = (await liveLikeDatabase.query("SELECT id FROM habits")).rows[0].id;
    const before = (await liveLikeDatabase.query("SELECT time_zone FROM accounts")).rows;

    const answers = [
      await visitor.call("GET", "/api/today"),
      await visitor.call("PUT", "/api/account", { timeZone: "Asia/Tokyo" }),
      await visitor.call("PUT", `/api/habits/${fixedHabit}/days/2026-12-10`, { done: true }),
      await visitor.call("PUT", `/api/habits/${fixedHabit}/days/2026-12-10`, { done: false }),
    ];

    expect(answers.map((answer) => answer.status)).toEqual([401, 401, 401, 401]);
    expect((await liveLikeDatabase.query("SELECT time_zone FROM accounts")).rows).toEqual(before);
    expect((await liveLikeDatabase.query("SELECT count(*)::int AS n FROM day_records")).rows[0].n).toBe(0);
  });

  test("test_no_test_switch_and_no_stand_in_answers_without_the_setting", async () => {
    const visitor = new Visitor("Asia/Tokyo", liveLikeUrl);

    const answers = [
      await visitor.call("PUT", "/api/test/fixed-user", { on: true }),
      await visitor.call("PUT", "/api/test/google", { account: { email: "ana@example.com", name: "Ana" } }),
      await visitor.call("GET", "/api/test/google/authorize?redirect_uri=http://localhost/&state=x"),
      await visitor.call("POST", "/api/test/google/token"),
      await visitor.call("GET", "/api/test/emails"),
      await visitor.call("PUT", "/api/test/clock", { now: "2026-03-02T12:00:00Z" }),
    ];

    expect(answers.map((answer) => answer.status)).toEqual([404, 404, 404, 404, 404, 404]);
    expect(isRefused(await visitor.call("GET", "/api/today"))).toBe(true);
  });

  test("test_sign_in_with_google_goes_to_google_itself_without_the_setting", async () => {
    const visitor = new Visitor("Asia/Tokyo", liveLikeUrl);

    const started = await visitor.call("POST", "/api/auth/sign-in/social", { provider: "google", callbackURL: "/" });

    expect(started.status).toBe(200);
    const google = new URL(started.body.url);
    expect(google.origin + google.pathname).toBe("https://accounts.google.com/o/oauth2/v2/auth");
    expect(google.searchParams.get("client_id")).toBe(inject("liveLikeGoogleClientId"));
    expect(google.searchParams.get("redirect_uri")).toBe(`${liveLikeUrl}/api/auth/callback/google`);
  });

  test("test_refused_request_is_logged_with_its_time", async () => {
    await new Visitor("Asia/Tokyo", liveLikeUrl).call("GET", "/api/today");

    const lines = readFileSync(inject("liveLikeServerLog"), "utf8").split("\n");
    expect(lines).toContainEqual(
      expect.stringMatching(/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z request refused, no signed-in account: GET \/api\/today$/));
  });
});

describe("sign-in, with the stand-ins for Google and the email service", () => {
  beforeAll(async () => {
    expect((await new Visitor().call("PUT", "/api/test/fixed-user", { on: false })).status).toBe(200);
  });
  afterAll(async () => {
    expect((await new Visitor().call("PUT", "/api/test/fixed-user", { on: true })).status).toBe(200);
  });

  test("test_fixed_user_is_served_only_while_its_switch_is_on", async () => {
    const visitor = new Visitor();
    expect(isRefused(await visitor.call("GET", "/api/today"))).toBe(true);

    await visitor.call("PUT", "/api/test/fixed-user", { on: true });
    let fixed: TodayView;
    try {
      fixed = await visitor.today();
    } finally {
      await visitor.call("PUT", "/api/test/fixed-user", { on: false });
    }

    expect(fixed.email).toBeNull();
    expect(fixed.habits.map((habit) => habit.name)).toEqual(["Read"]);
    expect(isRefused(await visitor.call("GET", "/api/today"))).toBe(true);
  });

  test("test_sign_in_by_a_link_sent_by_email", async () => {
    const visitor = new Visitor();

    await visitor.signInByLink("link.one@example.com");

    const view = await visitor.today();
    expect(view.email).toBe("link.one@example.com");
    expect(view.habits.map((habit) => habit.name)).toEqual(["Read"]);
  });

  test("test_the_email_holds_the_link_and_how_long_it_works", async () => {
    const link = await new Visitor().askForLink("link.text@example.com");

    const { emails } = (await new Visitor().call("GET", "/api/test/emails")).body;
    const email = emails.at(-1);
    expect(email.to).toBe("link.text@example.com");
    expect(email.subject).toBe("Your sign-in link for the habit tracker");
    expect(email.text).toContain("It works once, for 15 minutes.");
    expect(link.startsWith(`${baseUrl}/api/auth/magic-link/verify?token=`)).toBe(true);
  });

  test("test_a_link_signs_in_once", async () => {
    const first = new Visitor();
    const link = await first.askForLink("link.once@example.com");
    await first.open(link);
    expect(first.signedIn()).toBe(true);

    const second = new Visitor();
    const again = await second.open(link);

    expect(again.location).toBe(`${baseUrl}/?failed=email&error=INVALID_TOKEN`);
    expect(second.signedIn()).toBe(false);
    expect(isRefused(await second.call("GET", "/api/today"))).toBe(true);
  });

  test("test_a_link_stops_working_15_minutes_after_it_was_sent", async () => {
    const visitor = new Visitor();
    await setClock("2026-06-01T10:00:00Z");
    const early = await visitor.askForLink("link.early@example.com");
    const late = await visitor.askForLink("link.late@example.com");

    await setClock("2026-06-01T10:14:59Z");
    await visitor.open(early);
    expect(visitor.signedIn(), "a link opened 14:59 after it was sent signs in").toBe(true);

    const other = new Visitor();
    await setClock("2026-06-01T10:15:01Z");
    const opened = await other.open(late);
    expect(opened.location).toBe(`${baseUrl}/?failed=email&error=INVALID_TOKEN`);
    expect(other.signedIn()).toBe(false);
  });

  test("test_sign_in_with_google", async () => {
    const visitor = new Visitor();

    const back = await visitor.signInWithGoogle({ email: "google.one@example.com", name: "Google One" });

    expect(back.location).toBe(`${baseUrl}/`);
    expect((await visitor.today()).email).toBe("google.one@example.com");
  });

  test("test_google_that_does_not_confirm_signs_no_one_in", async () => {
    const visitor = new Visitor();

    const back = await visitor.signInWithGoogle(null);

    expect(back.location).toContain(`${baseUrl}/?failed=google&error=`);
    expect(visitor.signedIn()).toBe(false);
    expect(isRefused(await visitor.call("GET", "/api/today"))).toBe(true);
  });

  test("test_same_email_by_a_link_then_google_is_one_account", async () => {
    const byLink = new Visitor();
    await byLink.signInByLink("same.one@example.com");
    const first = await byLink.today();
    await byLink.call("PUT", "/api/account", { timeZone: "Europe/Paris" });

    const withGoogle = new Visitor("America/New_York");
    await withGoogle.signInWithGoogle({ email: "Same.One@example.com", name: "Same One" });
    const second = await withGoogle.today();

    expect(second.habits.map((habit) => habit.id)).toEqual(first.habits.map((habit) => habit.id));
    expect(second.timeZone).toBe("Europe/Paris");
    expect(await storedAccount("same.one@example.com")).toHaveLength(1);
  });

  test("test_same_email_with_google_then_a_link_is_one_account", async () => {
    const withGoogle = new Visitor();
    await withGoogle.signInWithGoogle({ email: "same.two@example.com", name: "Same Two" });
    const first = await withGoogle.today();

    const byLink = new Visitor();
    await byLink.signInByLink("Same.Two@Example.com");
    const second = await byLink.today();

    expect(second.habits.map((habit) => habit.id)).toEqual(first.habits.map((habit) => habit.id));
    expect(await storedAccount("same.two@example.com")).toHaveLength(1);
  });

  test("test_sign_out_ends_the_sign_in", async () => {
    const visitor = new Visitor();
    await visitor.signInByLink("sign.out@example.com");
    const kept = new Map(visitor.cookies);

    const out = await visitor.call("POST", "/api/auth/sign-out", {});

    expect(out.status).toBe(200);
    expect(isRefused(await visitor.call("GET", "/api/today"))).toBe(true);
    // The session is ended on the server too, not only its cookie in this browser.
    const withOldCookies = new Visitor();
    for (const [name, value] of kept) withOldCookies.cookies.set(name, value);
    expect(isRefused(await withOldCookies.call("GET", "/api/today"))).toBe(true);
  });

  test("test_sign_in_lasts_30_days_from_the_last_visit", async () => {
    const visitor = new Visitor();
    await setClock("2026-07-01T09:00:00Z");
    await visitor.signInByLink("thirty.days@example.com");

    // A visit on the day of the sign-in counts too, not only one a day or more later.
    await setClock("2026-07-01T21:00:00Z");
    await visitor.today();
    await setClock("2026-07-31T09:01:00Z");
    expect((await visitor.call("GET", "/api/today")).status, "29 days 12:01 after the last visit").toBe(200);

    await setClock("2026-08-30T09:02:00Z");
    expect((await visitor.call("GET", "/api/today")).status, "30 days and a minute after the last visit").toBe(401);
  });

  test("test_new_accounts_time_zone_is_the_browsers_and_the_user_can_change_it", async () => {
    const visitor = new Visitor("Asia/Tokyo");
    await visitor.signInByLink("time.zone@example.com");
    expect((await visitor.today()).timeZone).toBe("Asia/Tokyo");

    const changed = await visitor.call("PUT", "/api/account", { timeZone: "America/New_York" });

    expect(changed.status).toBe(200);
    expect((await visitor.today()).timeZone).toBe("America/New_York");
    expect((await storedAccount("time.zone@example.com"))[0].time_zone).toBe("America/New_York");
  });

  test("test_second_account_reads_and_changes_none_of_the_first_accounts_data", async () => {
    await setClock("2026-08-03T12:00:00Z");
    const ana = new Visitor("Asia/Tokyo");
    await ana.signInByLink("ana.first@example.com");
    const anasHabit = (await ana.today()).habits[0].id;
    expect((await ana.call("PUT", `/api/habits/${anasHabit}/days/2026-08-03`, { done: true })).status).toBe(200);
    const bo = new Visitor("Europe/Paris");
    await bo.signInByLink("bo.second@example.com");

    const bosView = await bo.today();
    const undo = await bo.call("PUT", `/api/habits/${anasHabit}/days/2026-08-03`, { done: false });
    const mark = await bo.call("PUT", `/api/habits/${anasHabit}/days/2026-08-03`, { done: true });
    await bo.call("PUT", "/api/account", { timeZone: "America/New_York" });

    expect(bosView.habits.map((habit) => habit.id)).not.toContain(anasHabit);
    expect(JSON.stringify(bosView)).not.toContain("ana.first");
    expect([undo.status, mark.status]).toEqual([404, 404]);
    expect(await storedDays(anasHabit)).toEqual(["2026-08-03"]);
    const anaAfter = await ana.today();
    expect(anaAfter.timeZone).toBe("Asia/Tokyo");
    expect(anaAfter.habits[0].days.at(-1)).toEqual({ date: "2026-08-03", done: true });
    expect((await storedAccount("ana.first@example.com"))[0].time_zone).toBe("Asia/Tokyo");
    expect((await bo.today()).timeZone).toBe("America/New_York");
  });

  test("test_every_stored_row_belongs_to_an_account", async () => {
    const { rows } = await database.query(
      `SELECT (SELECT count(*)::int FROM habits WHERE account_id IS NULL) AS habits_without,
              (SELECT count(*)::int FROM accounts WHERE user_id IS NULL AND id <> '00000000-0000-4000-8000-000000000001')
                AS accounts_without_person`);
    expect(rows[0]).toEqual({ habits_without: 0, accounts_without_person: 0 });
  });

  test("test_sign_ins_failed_sign_ins_and_refusals_are_logged_without_an_address_a_name_or_a_link", async () => {
    const serverLog = inject("serverLog");
    const logBefore = readFileSync(serverLog).length;
    const byLink = new Visitor();
    const link = await byLink.askForLink("log.link@example.com");
    await byLink.open(link);
    await new Visitor().open(link);
    await new Visitor().signInWithGoogle({ email: "log.google@example.com", name: "Log Person" });
    await new Visitor().signInWithGoogle(null);
    const stranger = new Visitor();
    await stranger.call("GET", "/api/today");
    await stranger.call("PUT", "/api/habits/ana@example.com/days/x", { done: true });

    const log = readFileSync(serverLog);
    const lines = log.toString("utf8").split("\n");
    const time = String.raw`^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z `;
    // Only the lines this test caused count as its events; every line of the log is checked for what it must not hold.
    const events = log.subarray(logBefore).toString("utf8").split("\n").filter((line) => new RegExp(time).test(line));

    expect(events).toContainEqual(expect.stringMatching(new RegExp(`${time}signed in, by a link sent by email$`)));
    expect(events).toContainEqual(expect.stringMatching(new RegExp(`${time}signed in, with Google$`)));
    expect(events).toContainEqual(
      expect.stringMatching(new RegExp(`${time}sign-in failed, by a link sent by email: INVALID_TOKEN$`)));
    expect(events).toContainEqual(expect.stringMatching(new RegExp(`${time}sign-in failed, with Google: \\w+$`)));
    expect(events).toContainEqual(
      expect.stringMatching(new RegExp(`${time}request refused, no signed-in account: GET /api/today$`)));
    expect(events).toContainEqual(expect.stringMatching(
      new RegExp(`${time}request refused, no signed-in account: PUT /api/habits/\\{habitId\\}/days/\\{date\\}$`)));
    for (const line of lines) {
      expect(line).not.toMatch(/@|example\.com|magic-link|token=|Google One|Same One|Log Person/);
    }
  });
});

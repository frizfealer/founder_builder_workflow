// The check-in of one habit for today, through the HTTP API (AD-2), on the fresh database of this run (AD-4), with the
// clock moved through the API's movable clock (AD-5). The tests share the run's one fixed user and its habit, so each
// works on days of its own and sets the account's time zone it needs; the first reads the fixed user as made.
import pg from "pg";
import { afterAll, describe, expect, inject, test, vi } from "vitest";
import { checkInToday, DayEnded } from "../app/check-in";

const baseUrl = inject("baseUrl");
const database = new pg.Pool({ connectionString: inject("databaseUrl") });
afterAll(() => database.end());

type TodayView = {
  today: string;
  timeZone: string;
  habits: { id: string; name: string; days: { date: string; done: boolean }[] }[];
};

async function call(method: string, path: string, body?: unknown) {
  const response = await fetch(`${baseUrl}${path}`, {
    method,
    headers: body === undefined ? undefined : { "content-type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  return { status: response.status, body: await response.json() };
}

async function setClock(now: string) {
  expect((await call("PUT", "/api/test/clock", { now })).status).toBe(200);
}

async function setTimeZone(timeZone: string) {
  expect((await call("PUT", "/api/account", { timeZone })).status).toBe(200);
}

/** GET /api/today, as a page load or a reload asks for it. */
async function load(): Promise<TodayView> {
  const { status, body } = await call("GET", "/api/today");
  expect(status).toBe(200);
  return body;
}

async function tap(habitId: string, date: string, done: boolean) {
  return call("PUT", `/api/habits/${habitId}/days/${date}`, { done });
}

function isDone(view: TodayView, date: string): boolean | undefined {
  return view.habits[0].days.find((day) => day.date === date)?.done;
}

async function storedAmounts(habitId: string, date: string): Promise<string[]> {
  const { rows } = await database.query(
    "SELECT amount FROM day_records WHERE habit_id = $1 AND day = $2", [habitId, date]);
  return rows.map((row) => String(row.amount));
}

async function theHabit(): Promise<string> {
  return (await load()).habits[0].id;
}

describe("the check-in of one habit for today", () => {
  test("test_load_shows_the_fixed_users_one_habit", async () => {
    const view = await load();
    expect(view.timeZone).toBe("America/New_York");
    expect(view.habits.map((habit) => habit.name)).toEqual(["Read"]);
  });

  test("test_check_in_kept_after_a_reload_and_held_in_the_database", async () => {
    await setTimeZone("America/New_York");
    await setClock("2026-01-05T12:00:00-05:00");
    const habitId = await theHabit();
    expect(isDone(await load(), "2026-01-05")).toBe(false);

    const answer = await tap(habitId, "2026-01-05", true);

    expect(answer.status).toBe(200);
    expect(isDone(answer.body, "2026-01-05")).toBe(true);
    const reloaded = await load();
    expect(reloaded.today).toBe("2026-01-05");
    expect(isDone(reloaded, "2026-01-05")).toBe(true);
    expect(await storedAmounts(habitId, "2026-01-05")).toEqual(["1"]);
  });

  test("test_second_tap_undoes_the_check_in", async () => {
    await setTimeZone("America/New_York");
    await setClock("2026-01-15T12:00:00-05:00");
    const habitId = await theHabit();
    await tap(habitId, "2026-01-15", true);

    const answer = await tap(habitId, "2026-01-15", false);

    expect(answer.status).toBe(200);
    expect(isDone(await load(), "2026-01-15")).toBe(false);
    expect(await storedAmounts(habitId, "2026-01-15")).toEqual([]);
  });

  test("test_tap_from_a_tab_that_is_behind_keeps_the_day_done", async () => {
    // spec.md, rule 5.
    await setTimeZone("America/New_York");
    await setClock("2026-01-25T12:00:00-05:00");
    const habitId = await theHabit();
    await tap(habitId, "2026-01-25", true);

    const second = await tap(habitId, "2026-01-25", true);

    expect(isDone(second.body, "2026-01-25")).toBe(true);
    expect(await storedAmounts(habitId, "2026-01-25")).toEqual(["1"]);
  });

  test("test_clock_moved_a_day_forward_shows_yesterdays_check_in", async () => {
    await setTimeZone("America/New_York");
    await setClock("2026-02-05T12:00:00-05:00");
    const habitId = await theHabit();
    await tap(habitId, "2026-02-05", true);

    await setClock("2026-02-06T12:00:00-05:00");

    const view = await load();
    expect(view.today).toBe("2026-02-06");
    expect(isDone(view, "2026-02-06")).toBe(false);
    expect(isDone(view, "2026-02-05")).toBe(true);
  });

  test("test_day_ends_at_midnight_in_the_accounts_time_zone", async () => {
    // spec.md, rule 1.
    await setTimeZone("Asia/Tokyo");
    await setClock("2026-03-02T23:30:00+09:00");
    const habitId = await theHabit();
    expect((await load()).today).toBe("2026-03-02");
    await tap(habitId, "2026-03-02", true);

    await setClock("2026-03-03T00:10:00+09:00");

    const view = await load();
    expect(view.today).toBe("2026-03-03");
    expect(isDone(view, "2026-03-03")).toBe(false);
    expect(isDone(view, "2026-03-02")).toBe(true);
  });

  test("test_check_in_keeps_its_date_when_the_time_zone_changes", async () => {
    // spec.md, rule 1: a check-in is a date, not a moment.
    await setTimeZone("Asia/Tokyo");
    // 08:00 on 20 March in Tokyo is 19:00 on 19 March in New York: a check-in kept as a moment would move a day back
    await setClock("2026-03-20T08:00:00+09:00");
    const habitId = await theHabit();
    await tap(habitId, "2026-03-20", true);
    await setClock("2026-03-21T12:00:00-04:00");

    await setTimeZone("America/New_York");

    const view = await load();
    expect(view.timeZone).toBe("America/New_York");
    expect(view.today).toBe("2026-03-21");
    expect(isDone(view, "2026-03-20")).toBe(true);
    expect(isDone(view, "2026-03-19")).toBe(false);
  });

  test("test_tap_for_today_on_a_day_that_has_ended_is_refused", async () => {
    // A tap on the list of today's habits, from a page still showing 9 April after midnight.
    await setTimeZone("America/New_York");
    await setClock("2026-04-10T00:10:00-04:00");
    const habitId = await theHabit();

    const answer = await call("PUT", `/api/habits/${habitId}/days/2026-04-09`, { done: true, forToday: true });
    const wrongBody = await call("PUT", `/api/habits/${habitId}/days/2026-04-10`, { done: true, forToday: "yes" });

    expect(answer.status).toBe(409);
    expect(answer.body.error).toBe("that day is no longer today");
    expect(wrongBody.status).toBe(400);
    expect(await storedAmounts(habitId, "2026-04-09")).toEqual([]);
    expect((await call("PUT", `/api/habits/${habitId}/days/2026-04-10`, { done: true, forToday: true })).status)
      .toBe(200);
  });

  test("test_tap_from_a_page_left_open_past_midnight_stores_nothing_and_shows_the_new_today", async () => {
    await setTimeZone("America/New_York");
    await setClock("2026-04-12T00:10:00-04:00");
    const habitId = await theHabit();

    // The requests as the page at / sends them (app/check-in.ts), to the product of this run.
    const toProduct = globalThis.fetch;
    vi.stubGlobal("fetch", (path: string, init: RequestInit) => toProduct(`${baseUrl}${path}`, init));
    let ended: unknown;
    try {
      ended = await checkInToday(habitId, "2026-04-11", { done: true }).then(() => null, (error: unknown) => error);
    } finally {
      vi.unstubAllGlobals();
    }

    expect(ended).toBeInstanceOf(DayEnded);
    expect((ended as DayEnded).today.today).toBe("2026-04-12");
    expect(await storedAmounts(habitId, "2026-04-11")).toEqual([]);
    expect(await storedAmounts(habitId, "2026-04-12")).toEqual([]);
  });

  test("test_check_in_fails_while_a_test_forces_it", async () => {
    await setTimeZone("America/New_York");
    await setClock("2026-04-15T12:00:00-04:00");
    const habitId = await theHabit();
    expect((await call("PUT", "/api/test/failing-check-ins", { on: true })).status).toBe(200);
    let answer;
    try {
      answer = await tap(habitId, "2026-04-15", true);
    } finally {
      expect((await call("PUT", "/api/test/failing-check-ins", { on: false })).status).toBe(200);
    }

    expect(answer.status).toBe(503);
    expect(isDone(await load(), "2026-04-15")).toBe(false);
    expect(await storedAmounts(habitId, "2026-04-15")).toEqual([]);
    expect((await tap(habitId, "2026-04-15", true)).status).toBe(200);
  });

  test("test_tap_on_an_unknown_habit_is_refused", async () => {
    await setClock("2026-04-20T12:00:00-04:00");
    const view = await load();

    const answer = await tap("00000000-0000-4000-8000-0000000000ff", view.today, true);

    expect(answer.status).toBe(404);
  });

  test("test_unknown_time_zone_is_refused", async () => {
    await setTimeZone("America/New_York");

    const answer = await call("PUT", "/api/account", { timeZone: "Mars/Olympus" });

    expect(answer.status).toBe(400);
    expect((await load()).timeZone).toBe("America/New_York");
  });

  test("test_clock_refuses_a_time_without_an_offset", async () => {
    // A time with no offset would mean the server's own time zone.
    const answer = await call("PUT", "/api/test/clock", { now: "2026-05-01T12:00:00" });

    expect(answer.status).toBe(400);
  });
});

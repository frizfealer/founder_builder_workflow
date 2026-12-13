// The history view and past days (use cases 3 and 4; spec.md, rule 4 and "Build step 3, slice 2"), through the HTTP API
// (AD-2) on this run's fresh database (AD-4), with "today" from the movable clock (AD-5). Each test signs up a user of
// its own, through the stand-in for the email service, so it reads no other test's habits.
import pg from "pg";
import { afterAll, describe, expect, inject, test } from "vitest";
import { Visitor } from "./visitor";

const database = new pg.Pool({ connectionString: inject("databaseUrl") });
afterAll(() => database.end());

type HistoryView = {
  today: string;
  first: string;
  last: string;
  earlier: string | null;
  later: string | null;
  habits: { id: string; name: string; days: { date: string; done: boolean }[] }[];
};

let users = 0;

async function setClock(now: string) {
  expect((await new Visitor().call("PUT", "/api/test/clock", { now })).status).toBe(200);
}

/** A user who signs up at `now`, in `timeZone`, with these habits, the first named first in the list. */
async function newUser(now: string, habits: string[], timeZone = "UTC"): Promise<Visitor> {
  await setClock(now);
  const user = new Visitor(timeZone);
  users += 1;
  await user.signInByLink(`past.days.${users}@example.com`);
  for (const name of [...habits].reverse()) {
    expect((await user.call("POST", "/api/habits", { name, colour: "green", icon: "book" })).status).toBe(201);
  }
  return user;
}

async function history(user: Visitor, end?: string): Promise<HistoryView> {
  const { status, body } = await user.call("GET", end === undefined ? "/api/history" : `/api/history?end=${end}`);
  expect(status, JSON.stringify(body)).toBe(200);
  return body;
}

async function habitId(user: Visitor, name: string): Promise<string> {
  return (await history(user)).habits.find((habit) => habit.name === name)!.id;
}

function mark(user: Visitor, habit: string, date: string, done = true) {
  return user.call("PUT", `/api/habits/${habit}/days/${date}`, { done });
}

const doneDays = (view: HistoryView, name: string) =>
  view.habits.find((habit) => habit.name === name)!.days.filter((day) => day.done).map((day) => day.date);

async function storedAmounts(habit: string): Promise<{ day: string; amount: string }[]> {
  const { rows } = await database.query(
    "SELECT to_char(day, 'YYYY-MM-DD') AS day, amount::text FROM day_records WHERE habit_id = $1 ORDER BY day",
    [habit]);
  return rows;
}

describe("the history view", () => {
  test("test_opens_on_the_90_days_ending_today_with_every_habit_day_by_day", async () => {
    const user = await newUser("2026-03-05T12:00:00Z", ["Read", "Walk"]);
    const read = await habitId(user, "Read");
    const walk = await habitId(user, "Walk");
    for (const day of ["2026-03-02", "2026-03-03"]) expect((await mark(user, read, day)).status).toBe(200);
    expect((await mark(user, walk, "2026-03-04")).status).toBe(200);

    const view = await history(user);

    expect([view.today, view.first, view.last, view.earlier, view.later])
      .toEqual(["2026-03-05", "2025-12-06", "2026-03-05", "2025-12-05", null]);
    expect(view.habits.map((habit) => habit.name)).toEqual(["Read", "Walk"]);
    for (const habit of view.habits) {
      expect(habit.days).toHaveLength(90);
      expect([habit.days[0].date, habit.days.at(-1)!.date]).toEqual(["2025-12-06", "2026-03-05"]);
    }
    expect(doneDays(view, "Read")).toEqual(["2026-03-02", "2026-03-03"]);
    expect(doneDays(view, "Walk")).toEqual(["2026-03-04"]);
  });

  test("test_steps_back_90_days_at_a_time_to_one_year_before_today_and_forward_again", async () => {
    const user = await newUser("2026-03-05T12:00:00Z", ["Read"]);
    expect((await mark(user, await habitId(user, "Read"), "2025-03-05")).status).toBe(200);

    const pages = [await history(user)];
    while (pages.at(-1)!.earlier !== null) pages.push(await history(user, pages.at(-1)!.earlier!));

    expect(pages.map((page) => [page.first, page.last])).toEqual([
      ["2025-12-06", "2026-03-05"],
      ["2025-09-07", "2025-12-05"],
      ["2025-06-09", "2025-09-06"],
      ["2025-03-11", "2025-06-08"],
      ["2025-03-05", "2025-03-10"],
    ]);
    const earliest = pages.at(-1)!;
    expect(earliest.habits[0].days.map((day) => day.date)[0]).toBe("2025-03-05");
    expect(doneDays(earliest, "Read")).toEqual(["2025-03-05"]);

    const forward = [earliest];
    while (forward.at(-1)!.later !== null) forward.push(await history(user, forward.at(-1)!.later!));
    expect(forward.map((page) => page.last)).toEqual(pages.map((page) => page.last).reverse());
  });

  test("test_shows_no_day_older_than_one_year_before_today_and_no_future_day", async () => {
    const user = await newUser("2026-03-05T12:00:00Z", ["Read"]);

    const future = await history(user, "2026-06-01");
    const old = await history(user, "2024-01-01");
    const notADay = await user.call("GET", "/api/history?end=2026-02-30");

    expect([future.first, future.last, future.later]).toEqual(["2025-12-06", "2026-03-05", null]);
    expect([old.first, old.last, old.earlier]).toEqual(["2025-03-05", "2025-03-05", null]);
    expect(notADay.status).toBe(400);
  });

  test("test_is_refused_with_no_one_signed_in", async () => {
    const visitor = new Visitor("UTC", inject("liveLikeUrl"));

    expect((await visitor.call("GET", "/api/history")).status).toBe(401);
  });
});

describe("marking or clearing a past day", () => {
  test("test_past_day_is_marked_and_cleared_through_the_one_record_of_its_day", async () => {
    const user = await newUser("2026-03-05T12:00:00Z", ["Read"]);
    const read = await habitId(user, "Read");

    const marked = await mark(user, read, "2026-03-02");
    const again = await mark(user, read, "2026-03-02");

    expect([marked.status, again.status]).toEqual([200, 200]);
    expect(doneDays(await history(user), "Read")).toEqual(["2026-03-02"]);
    expect(await storedAmounts(read)).toEqual([{ day: "2026-03-02", amount: "1" }]);

    const cleared = await mark(user, read, "2026-03-02", false);

    expect(cleared.status).toBe(200);
    expect(doneDays(await history(user), "Read")).toEqual([]);
    expect(await storedAmounts(read)).toEqual([]);
  });

  test("test_day_one_year_before_today_can_change_and_the_day_before_it_cannot", async () => {
    const user = await newUser("2026-03-05T12:00:00Z", ["Read"]);
    const read = await habitId(user, "Read");

    const oldest = await mark(user, read, "2025-03-05");
    const older = await mark(user, read, "2025-03-04");

    expect(oldest.status).toBe(200);
    expect(older.status).toBe(422);
    expect(older.body.error).toBe("only a day from one year before today to today can be changed");
    expect(await storedAmounts(read)).toEqual([{ day: "2025-03-05", amount: "1" }]);
    expect((await mark(user, read, "2025-03-05", false)).status).toBe(200);
    expect((await mark(user, read, "2025-03-04", false)).status).toBe(422);
  });

  test("test_no_future_day_can_change", async () => {
    const user = await newUser("2026-03-05T12:00:00Z", ["Read"]);
    const read = await habitId(user, "Read");

    const tomorrow = await mark(user, read, "2026-03-06");
    const later = await mark(user, read, "2027-01-01");

    expect([tomorrow.status, later.status]).toEqual([422, 422]);
    expect(await storedAmounts(read)).toEqual([]);
  });

  test("test_when_today_is_29_february_the_oldest_day_is_28_february_of_the_year_before", async () => {
    const user = await newUser("2028-02-29T12:00:00Z", ["Read"]);
    const read = await habitId(user, "Read");

    const oldest = await mark(user, read, "2027-02-28");
    const older = await mark(user, read, "2027-02-27");

    expect([oldest.status, older.status]).toEqual([200, 422]);
    expect(await storedAmounts(read)).toEqual([{ day: "2027-02-28", amount: "1" }]);
    const earliest = await history(user, "2027-01-01");
    expect([earliest.first, earliest.earlier]).toEqual(["2027-02-28", null]);
    expect(doneDays(earliest, "Read")).toEqual(["2027-02-28"]);
  });

  test("test_day_before_the_habit_was_created_shows_not_done_and_can_change", async () => {
    const user = await newUser("2026-03-05T12:00:00Z", ["Read"]);
    const read = await habitId(user, "Read");
    expect((await history(user)).habits[0].days.find((day) => day.date === "2026-03-02")).toEqual(
      { date: "2026-03-02", done: false });

    const marked = await mark(user, read, "2026-03-02");

    expect(marked.status).toBe(200);
    expect(doneDays(await history(user), "Read")).toEqual(["2026-03-02"]);
  });

  test("test_today_is_the_accounts_by_the_servers_clock_whatever_the_page_sends", async () => {
    // 00:30 on 6 March in Tokyo is 10:30 on 5 March in New York: 6 March is today for one account and the future for
    // the other, whatever day either page sends.
    const tokyo = await newUser("2026-03-06T00:30:00+09:00", ["Read"], "Asia/Tokyo");
    const newYork = await newUser("2026-03-06T00:30:00+09:00", ["Read"], "America/New_York");

    const inTokyo = await mark(tokyo, await habitId(tokyo, "Read"), "2026-03-06");
    const inNewYork = await mark(newYork, await habitId(newYork, "Read"), "2026-03-06");

    expect([inTokyo.status, inNewYork.status]).toEqual([200, 422]);
    expect([(await history(tokyo)).today, (await history(newYork)).today]).toEqual(["2026-03-06", "2026-03-05"]);
  });
});

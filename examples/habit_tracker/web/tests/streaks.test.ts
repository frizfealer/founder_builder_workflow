// Each habit's current and best streak (use case 5; spec.md, rules 3 and 13, and "Build step 3, slice 3"), through the
// HTTP API (AD-2) on this run's fresh database (AD-4), with "today" from the movable clock (AD-5). Each test signs up a
// user of its own, through the stand-in for the email service, so it reads no other test's habits. The habit is
// created on the test's today, so every earlier day done also shows that a day before the habit was created counts
// (spec.md, "Build step 3, slice 3", point 3).
import { describe, expect, test } from "vitest";
import { Visitor, type TodayView } from "./visitor";

let users = 0;

async function setClock(now: string) {
  expect((await new Visitor().call("PUT", "/api/test/clock", { now })).status).toBe(200);
}

/** A user who signs up at `now`, in `timeZone`, with these habits, the first named first in the list. */
async function newUser(now: string, habits: string[], timeZone = "UTC"): Promise<Visitor> {
  await setClock(now);
  const user = new Visitor(timeZone);
  users += 1;
  await user.signInByLink(`streaks.${users}@example.com`);
  for (const name of [...habits].reverse()) {
    expect((await user.call("POST", "/api/habits", { name, colour: "green", icon: "book" })).status).toBe(201);
  }
  return user;
}

const habitOf = (view: TodayView, name: string) => view.habits.find((habit) => habit.name === name)!;

/** Marks the habit done, or clears it, on each day, and gives the TodayView the last answer carried. */
async function mark(user: Visitor, name: string, days: string[], done = true): Promise<TodayView> {
  const id = habitOf(await user.today(), name).id;
  let answer: TodayView | undefined;
  for (const day of days) {
    const { status, body } = await user.call("PUT", `/api/habits/${id}/days/${day}`, { done });
    expect(status, JSON.stringify(body)).toBe(200);
    answer = body;
  }
  return answer!;
}

async function streakOf(user: Visitor, name: string) {
  return habitOf(await user.today(), name).streak;
}

/** The days from `first` to `last`, written YYYY-MM-DD. */
function daysFrom(first: string, last: string): string[] {
  const days = [];
  for (let day = new Date(`${first}T00:00:00Z`); day <= new Date(`${last}T00:00:00Z`);
    day.setUTCDate(day.getUTCDate() + 1)) {
    days.push(day.toISOString().slice(0, 10));
  }
  return days;
}

// Thursday 5 March 2026, the today of features/05-streaks.feature and features/04-past-days.feature.
const THURSDAY_5_MARCH = "2026-03-05T12:00:00Z";

describe("the current streak (rule 3)", () => {
  test("test_current_streak_counts_days_in_a_row_that_end_today", async () => {
    const user = await newUser(THURSDAY_5_MARCH, ["Read"]);

    await mark(user, "Read", ["2026-03-02", "2026-03-03", "2026-03-04", "2026-03-05"]);

    expect(await streakOf(user, "Read")).toEqual({ current: 4, best: 4 });
  });

  test("test_unfinished_day_does_not_break_the_streak", async () => {
    const user = await newUser(THURSDAY_5_MARCH, ["Read"]);

    await mark(user, "Read", ["2026-03-02", "2026-03-03", "2026-03-04"]);

    expect(await streakOf(user, "Read")).toEqual({ current: 3, best: 3 });
  });

  test("test_day_not_done_before_today_breaks_the_streak", async () => {
    const user = await newUser(THURSDAY_5_MARCH, ["Read"]);

    await mark(user, "Read", ["2026-03-01", "2026-03-02", "2026-03-03"]);

    expect(await streakOf(user, "Read")).toEqual({ current: 0, best: 3 });
  });

  test("test_habit_never_done_has_streaks_of_0", async () => {
    const user = await newUser(THURSDAY_5_MARCH, ["Read"]);

    expect(await streakOf(user, "Read")).toEqual({ current: 0, best: 0 });
  });

  test("test_each_habit_has_its_own_streak", async () => {
    const user = await newUser(THURSDAY_5_MARCH, ["Read", "Walk"]);

    await mark(user, "Read", ["2026-03-04", "2026-03-05"]);
    await mark(user, "Walk", ["2026-03-01"]);

    expect(await streakOf(user, "Read")).toEqual({ current: 2, best: 2 });
    expect(await streakOf(user, "Walk")).toEqual({ current: 0, best: 1 });
  });
});

describe("the best streak (rule 13)", () => {
  test("test_best_streak_is_the_longest_run_of_days_stored_beside_the_current_streak", async () => {
    const user = await newUser(THURSDAY_5_MARCH, ["Read"]);

    await mark(user, "Read", daysFrom("2026-02-09", "2026-02-13"));
    await mark(user, "Read", ["2026-03-04", "2026-03-05"]);

    expect(await streakOf(user, "Read")).toEqual({ current: 2, best: 5 });
  });

  test("test_best_streak_counts_a_run_older_than_the_week_bars_and_the_history_page", async () => {
    const user = await newUser(THURSDAY_5_MARCH, ["Read"]);

    await mark(user, "Read", daysFrom("2025-03-05", "2025-03-11"));

    expect(await streakOf(user, "Read")).toEqual({ current: 0, best: 7 });
  });
});

describe("a past day marked or cleared", () => {
  test("test_marked_past_day_counts_in_the_streak_at_once", async () => {
    const user = await newUser(THURSDAY_5_MARCH, ["Read"]);
    await mark(user, "Read", ["2026-03-02", "2026-03-04"]);
    expect(await streakOf(user, "Read")).toEqual({ current: 1, best: 1 });

    const answer = await mark(user, "Read", ["2026-03-03"]);

    expect(habitOf(answer, "Read").streak).toEqual({ current: 3, best: 3 });
    expect(await streakOf(user, "Read")).toEqual({ current: 3, best: 3 });
  });

  test("test_cleared_past_day_breaks_the_streak_and_lowers_the_best_at_once", async () => {
    const user = await newUser(THURSDAY_5_MARCH, ["Read"]);
    await mark(user, "Read", ["2026-03-02", "2026-03-03", "2026-03-04"]);

    const answer = await mark(user, "Read", ["2026-03-03"], false);

    expect(habitOf(answer, "Read").streak).toEqual({ current: 1, best: 1 });
    expect(await streakOf(user, "Read")).toEqual({ current: 1, best: 1 });
  });
});

describe("today from the one clock (AD-5)", () => {
  test("test_streak_breaks_once_the_clock_passes_a_day_not_done", async () => {
    const user = await newUser(THURSDAY_5_MARCH, ["Read"]);
    await mark(user, "Read", ["2026-03-04", "2026-03-05"]);

    await setClock("2026-03-06T12:00:00Z");
    const nextDay = await streakOf(user, "Read");
    await setClock("2026-03-07T12:00:00Z");
    const dayAfter = await streakOf(user, "Read");

    expect(nextDay).toEqual({ current: 2, best: 2 });
    expect(dayAfter).toEqual({ current: 0, best: 2 });
  });

  test("test_today_is_the_accounts_in_its_time_zone", async () => {
    // 00:30 on 6 March in Tokyo is 10:30 on 5 March in New York: for the account in Tokyo, 5 March, not done, has
    // ended and broken the streak; for the one in New York it is today, still open.
    const tokyo = await newUser("2026-03-06T00:30:00+09:00", ["Read"], "Asia/Tokyo");
    const newYork = await newUser("2026-03-06T00:30:00+09:00", ["Read"], "America/New_York");
    await mark(tokyo, "Read", ["2026-03-03", "2026-03-04"]);
    await mark(newYork, "Read", ["2026-03-03", "2026-03-04"]);

    expect(await streakOf(tokyo, "Read")).toEqual({ current: 0, best: 2 });
    expect(await streakOf(newYork, "Read")).toEqual({ current: 2, best: 2 });
  });
});

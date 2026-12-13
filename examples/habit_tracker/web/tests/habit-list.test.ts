// Editing, archiving, restoring, deleting and ordering habits (use case 6; rules 5c and 14; spec.md, "Build step 3,
// slice 4"), through the HTTP API (AD-2) on this run's fresh database (AD-4). Each test signs up users of its own, so it
// reads no other test's habits.
import pg from "pg";
import { afterAll, describe, expect, inject, test, vi } from "vitest";
import { checkInToday } from "../app/check-in";
import { Refused } from "../app/client";
import { newUser } from "./users";
import { Visitor, type TodayView } from "./visitor";

const database = new pg.Pool({ connectionString: inject("databaseUrl") });
afterAll(() => database.end());

const NOW = "2026-03-05T12:00:00Z";
const TODAY = "2026-03-05";
const MONDAY = "2026-03-02";

type Habit = { id: string; name: string; colour: string; icon: string };

let emails = 0;

/** A user with these habits, the first named first in the list of today's habits, all green with the book. */
function userWith(habits: string[]): Promise<Visitor> {
  emails += 1;
  return newUser(`habit-list.${emails}`, NOW, habits);
}

const namesIn = (view: { habits: { name: string }[] }) => view.habits.map((habit) => habit.name);

async function idOf(user: Visitor, name: string): Promise<string> {
  return (await user.today()).habits.find((habit) => habit.name === name)!.id;
}

async function archived(user: Visitor): Promise<Habit[]> {
  const { status, body } = await user.call("GET", "/api/habits/archived");
  expect(status, JSON.stringify(body)).toBe(200);
  return body.habits;
}

async function historyNames(user: Visitor): Promise<string[]> {
  return namesIn((await user.call("GET", "/api/history")).body);
}

async function markDone(user: Visitor, habitId: string, date: string) {
  expect((await user.call("PUT", `/api/habits/${habitId}/days/${date}`, { done: true })).status).toBe(200);
}

async function storedDays(habitId: string): Promise<string[]> {
  const { rows } = await database.query(
    "SELECT to_char(day, 'YYYY-MM-DD') AS day FROM day_records WHERE habit_id = $1 ORDER BY day", [habitId]);
  return rows.map((row) => row.day);
}

/** Runs `act`, which sends requests as the page does (app/client.ts), with the user's sign-in, to this run's product. */
async function asThePage<T>(user: Visitor, act: () => Promise<T>): Promise<T> {
  const toProduct = globalThis.fetch;
  const cookie = [...user.cookies].map(([name, value]) => `${name}=${value}`).join("; ");
  vi.stubGlobal("fetch", (path: string, init: RequestInit) =>
    toProduct(`${user.product}${path}`, { ...init, headers: { ...(init.headers as Record<string, string>), cookie } }));
  try {
    return await act();
  } finally {
    vi.unstubAllGlobals();
  }
}

const edit = (user: Visitor, habitId: string, body: unknown) => user.call("PUT", `/api/habits/${habitId}`, body);
const archive = (user: Visitor, habitId: string) => user.call("POST", `/api/habits/${habitId}/archive`);
const restore = (user: Visitor, habitId: string) => user.call("POST", `/api/habits/${habitId}/restore`);
const remove = (user: Visitor, habitId: string) => user.call("DELETE", `/api/habits/${habitId}`);
const order = (user: Visitor, habitIds: unknown) => user.call("PUT", "/api/habits/order", { habitIds });

describe("editing a habit (use case 6; rule 5c)", () => {
  test("test_edit_changes_name_colour_and_icon_and_keeps_the_habits_place_and_days", async () => {
    const user = await userWith(["Water", "Read", "Walk"]);
    const read = await idOf(user, "Read");
    await markDone(user, read, MONDAY);

    const answer = await edit(user, read, { name: "Read a book", colour: "blue", icon: "pen" });

    expect(answer.status, JSON.stringify(answer.body)).toBe(200);
    const view: TodayView = answer.body;
    expect(namesIn(view)).toEqual(["Water", "Read a book", "Walk"]);
    expect((await user.today()).habits[1]).toMatchObject({ id: read, name: "Read a book", colour: "blue", icon: "pen" });
    expect(await storedDays(read)).toEqual([MONDAY]);
  });

  test("test_edit_takes_an_emoji_as_the_icon", async () => {
    const user = await userWith(["Run"]);

    const answer = await edit(user, await idOf(user, "Run"), { name: "Run", colour: "red", icon: "🏃" });

    expect(answer.status).toBe(200);
    expect(answer.body.habits[0]).toMatchObject({ name: "Run", colour: "red", icon: "🏃" });
  });

  test("test_edit_follows_the_name_rules_of_creation_and_changes_nothing_when_refused", async () => {
    const user = await userWith(["Read"]);
    const read = await idOf(user, "Read");

    const answers = [
      await edit(user, read, { name: "   ", colour: "blue", icon: "book" }),
      await edit(user, read, { name: "a".repeat(51), colour: "blue", icon: "book" }),
      await edit(user, read, { name: "Read", colour: "pink", icon: "book" }),
      await edit(user, read, { name: "Read", colour: "blue", icon: "rocket" }),
      await edit(user, read, { name: "Read", colour: "blue" }),
    ];
    const longest = await edit(user, read, { name: "😀".repeat(50), colour: "teal", icon: "book" });

    expect(answers.map((answer) => answer.status)).toEqual([400, 400, 400, 400, 400]);
    expect(answers[0].body.error).toBe("a name is required");
    expect(answers[1].body.error).toBe("a name has up to 50 characters");
    expect(longest.status).toBe(200);
    expect((await user.today()).habits).toMatchObject([{ id: read, name: "😀".repeat(50), colour: "teal" }]);
  });

  test("test_edit_cannot_change_the_tracking_mode", async () => {
    const user = await userWith(["Read"]);
    const read = await idOf(user, "Read");

    const answer = await edit(user, read, { name: "Pages read", colour: "blue", icon: "book", tracking: "count" });

    expect(answer.status).toBe(400);
    expect(answer.body.error).toBe("only a habit's name, colour and icon can be changed");
    expect((await user.today()).habits).toMatchObject([{ name: "Read", colour: "green" }]);
    // Still yes or no: done stores 1, and a second done keeps it done.
    await markDone(user, read, TODAY);
    await markDone(user, read, TODAY);
    const { rows } = await database.query("SELECT amount::text FROM day_records WHERE habit_id = $1", [read]);
    expect(rows).toEqual([{ amount: "1" }]);
  });

  test("test_edit_of_a_habit_the_account_does_not_have_is_refused", async () => {
    const ana = await userWith(["Read"]);
    const bo = await userWith(["Walk"]);
    const anasRead = await idOf(ana, "Read");

    const answers = [
      await edit(bo, anasRead, { name: "Mine", colour: "blue", icon: "book" }),
      await edit(bo, "not-an-id", { name: "Mine", colour: "blue", icon: "book" }),
    ];

    expect(answers.map((answer) => answer.status)).toEqual([404, 404]);
    expect(namesIn(await ana.today())).toEqual(["Read"]);
  });
});

describe("archiving and restoring a habit (use case 6)", () => {
  test("test_archived_habit_leaves_today_and_history_is_in_the_archived_list_and_keeps_its_days", async () => {
    const user = await userWith(["Read", "Stretch"]);
    const stretch = await idOf(user, "Stretch");
    await markDone(user, stretch, MONDAY);

    const answer = await archive(user, stretch);

    expect(answer.status, JSON.stringify(answer.body)).toBe(200);
    expect(namesIn(answer.body)).toEqual(["Read"]);
    expect(namesIn(await user.today())).toEqual(["Read"]);
    expect(await historyNames(user)).toEqual(["Read"]);
    expect(await archived(user)).toEqual([{ id: stretch, name: "Stretch", colour: "green", icon: "book" }]);
    expect(await storedDays(stretch)).toEqual([MONDAY]);
  });

  test("test_restored_habit_is_back_in_its_place_with_every_day_it_had", async () => {
    const user = await userWith(["Read", "Stretch", "Walk"]);
    const stretch = await idOf(user, "Stretch");
    await markDone(user, stretch, MONDAY);
    await markDone(user, stretch, TODAY);
    await archive(user, stretch);

    const answer = await restore(user, stretch);

    expect(answer.status, JSON.stringify(answer.body)).toBe(200);
    expect(answer.body).toEqual({ habits: [] });
    const today = await user.today();
    expect(namesIn(today)).toEqual(["Read", "Stretch", "Walk"]);
    expect(today.habits[1].days.filter((day) => day.done).map((day) => day.date)).toEqual([MONDAY, TODAY]);
    const history = (await user.call("GET", "/api/history")).body;
    expect(namesIn(history)).toEqual(["Read", "Stretch", "Walk"]);
    expect(history.habits[1].days.filter((day: { done: boolean }) => day.done).map((day: { date: string }) => day.date))
      .toEqual([MONDAY, TODAY]);
  });

  test("test_restored_habit_keeps_its_place_among_the_others_after_they_were_reordered", async () => {
    const user = await userWith(["Read", "Stretch", "Walk", "Water"]);
    const stretch = await idOf(user, "Stretch");
    await archive(user, stretch);
    const [read, walk, water] = (await user.today()).habits.map((habit) => habit.id);
    expect((await order(user, [water, read, walk])).status).toBe(200);

    await restore(user, stretch);

    // Stretch was after the first habit and before the last two; it is again.
    expect(namesIn(await user.today())).toEqual(["Water", "Stretch", "Read", "Walk"]);
  });

  test("test_archiving_or_restoring_twice_changes_nothing_more", async () => {
    const user = await userWith(["Read", "Stretch"]);
    const stretch = await idOf(user, "Stretch");

    const archivedTwice = [(await archive(user, stretch)).status, (await archive(user, stretch)).status];
    expect(archivedTwice).toEqual([200, 200]);
    expect(await archived(user)).toHaveLength(1);
    const restoredTwice = [(await restore(user, stretch)).status, (await restore(user, stretch)).status];

    expect(restoredTwice).toEqual([200, 200]);
    expect(namesIn(await user.today())).toEqual(["Read", "Stretch"]);
    expect(await archived(user)).toEqual([]);
  });

  test("test_archived_habit_cannot_be_checked_in_or_edited_until_it_is_restored", async () => {
    const user = await userWith(["Stretch"]);
    const stretch = await idOf(user, "Stretch");
    await archive(user, stretch);

    const answers = [
      await user.call("PUT", `/api/habits/${stretch}/days/${TODAY}`, { done: true }),
      await user.call("PUT", `/api/habits/${stretch}/days/${MONDAY}`, { done: true }),
      await edit(user, stretch, { name: "Yoga", colour: "blue", icon: "book" }),
    ];

    expect(answers.map((answer) => [answer.status, answer.body.error])).toEqual(
      Array(3).fill([409, "the habit is archived: restore it first"]));
    expect(await storedDays(stretch)).toEqual([]);
    expect(await archived(user)).toMatchObject([{ name: "Stretch", colour: "green" }]);
  });

  test("test_tap_on_a_habit_archived_in_another_tab_is_refused_and_not_taken_for_a_new_day", async () => {
    const user = await userWith(["Stretch"]);
    const stretch = await idOf(user, "Stretch");
    await archive(user, stretch);

    const refused = await asThePage(user, () => checkInToday(stretch, TODAY, true).then(() => null, (error) => error));

    expect(refused).toBeInstanceOf(Refused);
    expect((refused as Refused).status).toBe(409);
    expect(await storedDays(stretch)).toEqual([]);
  });

  test("test_archived_list_holds_the_accounts_archived_habits_only_in_the_order_of_the_list", async () => {
    const ana = await userWith(["Read", "Stretch", "Walk"]);
    const bo = await userWith(["Yoga"]);
    await archive(ana, await idOf(ana, "Walk"));
    await archive(ana, await idOf(ana, "Read"));

    expect((await archived(ana)).map((habit) => habit.name)).toEqual(["Read", "Walk"]);
    expect(await archived(bo)).toEqual([]);
    expect((await archive(bo, await idOf(ana, "Stretch"))).status).toBe(404);
    expect((await restore(bo, (await archived(ana))[0].id)).status).toBe(404);
    expect(namesIn(await ana.today())).toEqual(["Stretch"]);
  });
});

describe("deleting a habit (rule 14)", () => {
  test("test_archived_habit_is_deleted_with_its_check_ins_and_cannot_be_restored", async () => {
    const user = await userWith(["Read", "Stretch"]);
    const stretch = await idOf(user, "Stretch");
    await markDone(user, stretch, MONDAY);
    await archive(user, stretch);

    const answer = await remove(user, stretch);

    expect(answer.status, JSON.stringify(answer.body)).toBe(200);
    expect(answer.body).toEqual({ habits: [] });
    expect(await archived(user)).toEqual([]);
    expect(namesIn(await user.today())).toEqual(["Read"]);
    expect(await storedDays(stretch)).toEqual([]);
    expect((await database.query("SELECT 1 FROM habits WHERE id = $1", [stretch])).rowCount).toBe(0);
    const tried = await restore(user, stretch);
    expect([tried.status, tried.body.error]).toEqual([404, "no such habit"]);
    expect(namesIn(await user.today())).toEqual(["Read"]);
  });

  test("test_habit_that_is_not_archived_cannot_be_deleted_whatever_the_request_sends", async () => {
    const user = await userWith(["Read"]);
    const read = await idOf(user, "Read");
    await markDone(user, read, MONDAY);

    const answers = [
      await remove(user, read),
      await user.call("DELETE", `/api/habits/${read}`, { archived: true, confirmed: true }),
    ];

    expect(answers.map((answer) => [answer.status, answer.body.error])).toEqual(
      Array(2).fill([409, "only an archived habit can be deleted"]));
    expect(namesIn(await user.today())).toEqual(["Read"]);
    expect(await storedDays(read)).toEqual([MONDAY]);
  });

  test("test_habit_of_another_account_cannot_be_deleted", async () => {
    const ana = await userWith(["Stretch"]);
    const bo = await userWith([]);
    const stretch = await idOf(ana, "Stretch");
    await archive(ana, stretch);

    expect((await remove(bo, stretch)).status).toBe(404);
    expect((await archived(ana)).map((habit) => habit.name)).toEqual(["Stretch"]);
  });
});

describe("ordering habits (use case 6)", () => {
  test("test_order_is_kept_on_the_server_for_today_and_the_history_view", async () => {
    const user = await userWith(["Read", "Walk", "Water"]);
    const [read, walk, water] = (await user.today()).habits.map((habit) => habit.id);

    const answer = await order(user, [water, read, walk]);

    expect(answer.status, JSON.stringify(answer.body)).toBe(200);
    expect(namesIn(answer.body)).toEqual(["Water", "Read", "Walk"]);
    expect(namesIn(await user.today())).toEqual(["Water", "Read", "Walk"]);
    expect(await historyNames(user)).toEqual(["Water", "Read", "Walk"]);
  });

  test("test_new_habit_still_comes_first_after_a_reorder", async () => {
    const user = await userWith(["Read", "Walk"]);
    const [read, walk] = (await user.today()).habits.map((habit) => habit.id);
    await order(user, [walk, read]);

    await user.call("POST", "/api/habits", { name: "Water", colour: "blue", icon: "glass" });

    expect(namesIn(await user.today())).toEqual(["Water", "Walk", "Read"]);
  });

  test("test_order_must_name_each_habit_of_the_list_once_and_changes_nothing_otherwise", async () => {
    const ana = await userWith(["Read", "Walk", "Stretch"]);
    const bo = await userWith(["Yoga"]);
    const [read, walk, stretch] = (await ana.today()).habits.map((habit) => habit.id);
    const yoga = await idOf(bo, "Yoga");
    await archive(ana, stretch);

    const stale = [
      await order(ana, [walk]),
      await order(ana, [walk, read, read]),
      await order(ana, [walk, read, stretch]),
      await order(ana, [walk, yoga]),
    ];
    const malformed = [
      await order(ana, "walk,read"), await order(ana, [walk, 7]), await ana.call("PUT", "/api/habits/order", {}),
    ];

    expect(stale.map((answer) => [answer.status, answer.body.error])).toEqual(
      Array(4).fill([409, "the list of habits has changed: reload it"]));
    expect(malformed.map((answer) => answer.status)).toEqual([400, 400, 400]);
    expect(namesIn(await ana.today())).toEqual(["Read", "Walk"]);
    expect(namesIn(await bo.today())).toEqual(["Yoga"]);
  });
});

describe("with no one signed in", () => {
  test("test_every_change_to_a_habit_is_refused", async () => {
    const user = await userWith(["Read"]);
    const read = await idOf(user, "Read");
    expect((await new Visitor().call("PUT", "/api/test/fixed-user", { on: false })).status).toBe(200);
    try {
      const nobody = new Visitor("UTC");
      const answers = [
        await nobody.call("GET", "/api/habits/archived"),
        await edit(nobody, read, { name: "X", colour: "blue", icon: "book" }),
        await archive(nobody, read),
        await restore(nobody, read),
        await remove(nobody, read),
        await order(nobody, [read]),
      ];
      expect(answers.map((answer) => answer.status)).toEqual(Array(6).fill(401));
    } finally {
      expect((await new Visitor().call("PUT", "/api/test/fixed-user", { on: true })).status).toBe(200);
    }
    expect((await user.today()).habits).toMatchObject([{ name: "Read", colour: "green" }]);
  });
});

// The free limit of three active habits, the choice of which three stay active (rule 8), and the order habits were
// created in (rule 7), through the HTTP API (AD-2) on this run's fresh database (AD-4). Each test signs up users of its
// own, so it reads no other test's habits. The database is read where the API does not show what is stored, and written
// only to make an account that had more than three active habits before the limit existed.
import pg from "pg";
import { afterAll, describe, expect, inject, test } from "vitest";
import { newUser, setClock } from "./users";
import { Visitor, type Answer } from "./visitor";

const database = new pg.Pool({ connectionString: inject("databaseUrl") });
afterAll(() => database.end());

const NOW = "2026-03-05T12:00:00Z";
const MONDAY = "2026-03-02";
const REFUSED = [402, { error: "the free version allows 3 active habits" }];
const LIST_CHANGED = [409, { error: "the list of habits has changed: reload it" }];

let users = 0;

/** A user whose active habits are `active`, the first named first in the list, and whose archived ones are `archived`. */
async function userWith(active: string[], archived: string[] = []): Promise<Visitor> {
  users += 1;
  const user = await newUser(`free-limit.${users}`, NOW, []);
  for (const name of archived) await archive(user, await createdId(user, name));
  for (const name of [...active].reverse()) await createdId(user, name);
  return user;
}

const create = (user: Visitor, name: string) => user.call("POST", "/api/habits", { name, colour: "green", icon: "book" });
const archive = (user: Visitor, habitId: string) => user.call("POST", `/api/habits/${habitId}/archive`);
const restore = (user: Visitor, habitId: string) => user.call("POST", `/api/habits/${habitId}/restore`);
const choose = (user: Visitor, chosen: unknown, others: unknown) =>
  user.call("PUT", "/api/habits/active", { chosen, others });
const statusAndBody = (answer: Answer) => [answer.status, answer.body];

async function createdId(user: Visitor, name: string): Promise<string> {
  const answer = await create(user, name);
  expect(answer.status, JSON.stringify(answer.body)).toBe(201);
  return answer.body.habits[0].id;
}

async function markDone(user: Visitor, habitId: string) {
  expect((await user.call("PUT", `/api/habits/${habitId}/days/${MONDAY}`, { done: true })).status).toBe(200);
}

async function activeNames(user: Visitor): Promise<string[]> {
  return (await user.today()).habits.map((habit) => habit.name);
}

async function archivedHabits(user: Visitor): Promise<{ id: string; name: string }[]> {
  return (await user.call("GET", "/api/habits/archived")).body.habits;
}

const archivedNames = async (user: Visitor) => (await archivedHabits(user)).map((habit) => habit.name);

/** The ids of all the user's habits, active and archived, by name. */
async function idsOf(user: Visitor): Promise<Record<string, string>> {
  const habits = [...(await user.today()).habits, ...(await archivedHabits(user))];
  return Object.fromEntries(habits.map((habit) => [habit.name, habit.id]));
}

/** The names of the habits, of those given, that are stored with a check-in on MONDAY. */
async function doneOnMonday(ids: Record<string, string>): Promise<string[]> {
  const { rows } = await database.query(
    `SELECT h.name FROM day_records r JOIN habits h ON h.id = r.habit_id
      WHERE h.id = ANY($1::uuid[]) AND r.day = $2 ORDER BY h.name`, [Object.values(ids), MONDAY]);
  return rows.map((row) => row.name);
}

/** Makes every habit of the user active, as on an account from before the limit existed. */
async function asBeforeTheLimit(user: Visitor) {
  await database.query("UPDATE habits SET archived = false WHERE id = ANY($1::uuid[])", [Object.values(await idsOf(user))]);
}

describe("the free limit (rule 8)", () => {
  test("test_a_fourth_active_habit_is_refused_and_not_stored", async () => {
    const user = await userWith(["Read", "Walk", "Water"]);
    const ids = await idsOf(user);
    for (const id of Object.values(ids)) await markDone(user, id);

    const answer = await create(user, "Stretch");

    expect(statusAndBody(answer)).toEqual(REFUSED);
    expect(await activeNames(user)).toEqual(["Read", "Walk", "Water"]);
    expect(await archivedNames(user)).toEqual([]);
    expect(await doneOnMonday(ids)).toEqual(["Read", "Walk", "Water"]);
  });

  test("test_archived_habits_do_not_count", async () => {
    const user = await userWith(["Walk", "Water"], ["A", "B", "C", "D", "E"]);

    const answer = await create(user, "Read");

    expect(answer.status, JSON.stringify(answer.body)).toBe(201);
    expect(await activeNames(user)).toEqual(["Read", "Walk", "Water"]);
    expect(await archivedNames(user)).toHaveLength(5);
  });

  test("test_restoring_a_fourth_active_habit_is_refused_until_one_is_archived", async () => {
    const user = await userWith(["Read", "Walk", "Water"], ["Stretch"]);
    const { Stretch, Walk } = await idsOf(user);

    const refused = await restore(user, Stretch);

    expect(statusAndBody(refused)).toEqual(REFUSED);
    expect(await activeNames(user)).toEqual(["Read", "Walk", "Water"]);
    expect(await archivedNames(user)).toEqual(["Stretch"]);
    // A habit that is already active is not one more.
    expect((await restore(user, Walk)).status).toBe(200);

    await archive(user, Walk);
    expect((await restore(user, Stretch)).status).toBe(200);
    expect((await activeNames(user)).sort()).toEqual(["Read", "Stretch", "Water"]);
  });

  test("test_requests_sent_at_once_cannot_pass_the_limit_together", async () => {
    const user = await userWith(["Walk", "Water"], ["Stretch", "Swim"]);
    const { Stretch, Swim } = await idsOf(user);

    const answers = await Promise.all([
      create(user, "Read"), restore(user, Stretch), create(user, "Run"), restore(user, Swim), create(user, "Cook"),
    ]);

    const statuses = answers.map((answer) => answer.status);
    expect(statuses.filter((status) => status === 402), statuses.join(", ")).toHaveLength(4);
    expect(await activeNames(user)).toHaveLength(3);
  });

  test("test_one_accounts_habits_do_not_count_for_another", async () => {
    await userWith(["Read", "Walk", "Water"]);
    const bo = await userWith([]);

    expect((await create(bo, "Read")).status).toBe(201);
  });

  test("test_account_that_had_more_than_three_keeps_them_working_and_gets_no_further_one", async () => {
    const user = await userWith(["Read", "Walk", "Water"], ["Swim", "Run"]);
    await asBeforeTheLimit(user);
    const ids = await idsOf(user);

    for (const id of Object.values(ids)) await markDone(user, id);
    const edited = await user.call("PUT", `/api/habits/${ids.Swim}`, { name: "Swim", colour: "blue", icon: "glass" });

    expect(await activeNames(user)).toHaveLength(5);
    expect(await doneOnMonday(ids)).toHaveLength(5);
    expect(edited.status).toBe(200);
    expect(statusAndBody(await create(user, "Cook"))).toEqual(REFUSED);
    // Four are still more than the free version allows, so the one archived cannot come back.
    await archive(user, ids.Run);
    expect(statusAndBody(await restore(user, ids.Run))).toEqual(REFUSED);
    expect(await activeNames(user)).toHaveLength(4);
  });
});

describe("choosing which three habits stay active (rule 8)", () => {
  test("test_the_three_chosen_are_active_the_others_archived_and_every_check_in_is_kept", async () => {
    const user = await userWith(["Stretch"]);
    const { Stretch } = await idsOf(user);
    await markDone(user, Stretch);
    await archive(user, Stretch);
    for (const name of ["Water", "Walk", "Read"]) await markDone(user, await createdId(user, name));
    const ids = await idsOf(user);

    const answer = await choose(user, [ids.Read, ids.Walk, Stretch], [ids.Water]);

    expect(statusAndBody(answer)).toEqual(
      [200, { habits: [{ id: ids.Water, name: "Water", colour: "green", icon: "book" }] }]);
    expect(await activeNames(user)).toEqual(["Read", "Walk", "Stretch"]);
    expect(await archivedNames(user)).toEqual(["Water"]);
    expect(await doneOnMonday(ids)).toEqual(["Read", "Stretch", "Walk", "Water"]);
  });

  test("test_account_with_more_than_three_active_habits_can_choose_three", async () => {
    const user = await userWith(["Read", "Walk", "Water"], ["Swim", "Run"]);
    await asBeforeTheLimit(user);
    const { Read, Walk, Water, Swim, Run } = await idsOf(user);

    expect((await choose(user, [Swim, Run, Read], [Walk, Water])).status).toBe(200);

    expect((await activeNames(user)).sort()).toEqual(["Read", "Run", "Swim"]);
    expect((await archivedNames(user)).sort()).toEqual(["Walk", "Water"]);
  });

  test("test_a_choice_of_any_number_but_three_is_refused_and_changes_nothing", async () => {
    const user = await userWith(["Read", "Walk", "Water"], ["Stretch"]);
    const { Read, Walk, Water, Stretch } = await idsOf(user);

    const answers = [
      await choose(user, [Read, Walk], [Water, Stretch]),
      await choose(user, [Read, Walk, Water, Stretch], []),
      await choose(user, [Read, Read, Walk], [Water, Stretch]),
      await choose(user, [Read, Walk, Stretch], [Water, Stretch]),
      await choose(user, "Read", [Water]),
      await choose(user, [Read, Walk, 7], [Water]),
      await user.call("PUT", "/api/habits/active", { chosen: [Read, Walk, Water] }),
    ];

    expect(answers.map((answer) => answer.status)).toEqual(Array(7).fill(400));
    expect(answers[0].body.error).toBe("choose 3 habits");
    expect(await activeNames(user)).toEqual(["Read", "Walk", "Water"]);
    expect(await archivedNames(user)).toEqual(["Stretch"]);
  });

  test("test_a_choice_that_leaves_out_an_active_habit_or_names_one_the_account_lacks_changes_nothing", async () => {
    const user = await userWith(["Read", "Walk", "Water"], ["Stretch"]);
    const bo = await userWith(["Yoga"]);
    const { Read, Walk, Water, Stretch } = await idsOf(user);
    const { Yoga } = await idsOf(bo);

    const answers = [
      await choose(user, [Read, Walk, Stretch], []),
      await choose(user, [Read, Walk, Yoga], [Water]),
      await choose(user, [Read, Walk, Stretch], [Water, Yoga]),
      await choose(user, [Read, Walk, "not-an-id"], [Water]),
    ];

    expect(answers.map(statusAndBody)).toEqual(Array(4).fill(LIST_CHANGED));
    expect(await activeNames(user)).toEqual(["Read", "Walk", "Water"]);
    expect(await archivedNames(user)).toEqual(["Stretch"]);
    expect(await activeNames(bo)).toEqual(["Yoga"]);
  });

  test("test_a_choice_sent_at_once_with_a_creation_leaves_at_most_three_active", async () => {
    const user = await userWith(["Walk", "Water"], ["Stretch", "Swim"]);
    const { Walk, Water, Stretch, Swim } = await idsOf(user);

    const [chosen, created] = await Promise.all([
      choose(user, [Walk, Stretch, Swim], [Water]), create(user, "Read"),
    ]);

    // Whichever the server takes first, the other is refused.
    expect([[200, 402], [409, 201]]).toContainEqual([chosen.status, created.status]);
    expect(await activeNames(user)).toHaveLength(3);
  });

  test("test_is_refused_with_no_one_signed_in", async () => {
    expect((await new Visitor().call("PUT", "/api/test/fixed-user", { on: false })).status).toBe(200);
    try {
      expect((await choose(new Visitor("UTC"), [], [])).status).toBe(401);
    } finally {
      expect((await new Visitor().call("PUT", "/api/test/fixed-user", { on: true })).status).toBe(200);
    }
  });
});

describe("when each habit was created (rule 7)", () => {
  async function creations(user: Visitor) {
    const { rows } = await database.query(
      "SELECT name, created_at, creation_order FROM habits WHERE id = ANY($1::uuid[]) ORDER BY creation_order",
      [Object.values(await idsOf(user))]);
    return rows.map((row) => [row.name, row.created_at.toISOString(), row.creation_order]);
  }

  test("test_moment_is_the_clocks_and_habits_created_at_one_instant_keep_their_order", async () => {
    const user = await userWith([]);
    await createdId(user, "Walk");
    await createdId(user, "Read");
    await setClock("2026-03-06T08:00:00Z");
    await createdId(user, "Water");

    expect(await creations(user)).toEqual([
      ["Walk", "2026-03-05T12:00:00.000Z", 1],
      ["Read", "2026-03-05T12:00:00.000Z", 2],
      ["Water", "2026-03-06T08:00:00.000Z", 3],
    ]);
  });

  test("test_editing_moving_archiving_restoring_and_choosing_change_neither_the_creation_nor_a_check_in", async () => {
    const user = await userWith(["Water", "Walk", "Read"], ["Stretch"]);
    const ids = await idsOf(user);
    const { Water, Walk, Read, Stretch } = ids;
    for (const id of [Water, Walk, Read]) await markDone(user, id);
    const before = await creations(user);
    expect(before.map(([name]) => name)).toEqual(["Stretch", "Read", "Walk", "Water"]);
    await setClock("2026-03-07T12:00:00Z");

    const answers = [
      await user.call("PUT", `/api/habits/${Read}`, { name: "Read", colour: "red", icon: "pen" }),
      await user.call("PUT", "/api/habits/order", { habitIds: [Read, Water, Walk] }),
      await archive(user, Read),
      await restore(user, Read),
      await choose(user, [Stretch, Walk, Water], [Read]),
      await choose(user, [Read, Walk, Water], [Stretch]),
    ];

    expect(answers.map((answer) => answer.status)).toEqual(Array(6).fill(200));
    expect(await creations(user)).toEqual(before);
    expect(await doneOnMonday(ids)).toEqual(["Read", "Walk", "Water"]);
  });
});

// The migrations that change stored habits, each on a database that holds what the live database holds before it:
// habits made before habits had a look (migrations/1797120000000_habit-looks.sql), and habits made before their
// creation was stored (migrations/1797465600000_habit-creation.sql), with their check-ins; and the one that gives every
// habit a way it is tracked (migrations/1797724800000_tracking.sql). Each runs as Render runs it
// before a deploy, by `npm run migrate` (render.yaml), on a fresh database of its own (AD-4).
import { spawnSync } from "node:child_process";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import pg from "pg";
import { afterEach, beforeEach, describe, expect, test } from "vitest";
import { startFreshDatabase } from "../scripts/fresh-database.mjs";

const WEB = join(dirname(fileURLToPath(import.meta.url)), "..");
/** How many migrations come before the one that gives habits a look: the tracer's and sign-in's. */
const MIGRATIONS_BEFORE_LOOKS = 2;
/** How many come before the one that stores a habit's creation: those two, looks, archived habits and categories. */
const MIGRATIONS_BEFORE_CREATION = 5;
/** How many come before the one that stores how a habit is tracked. */
const MIGRATIONS_BEFORE_TRACKING = 8;

let fresh: Awaited<ReturnType<typeof startFreshDatabase>>;
let database: pg.Pool;

function migrate(...args: string[]) {
  const result = spawnSync("npm", ["run", "migrate", "--", ...args], {
    cwd: WEB, env: { ...process.env, DATABASE_URL: fresh.url }, encoding: "utf8",
  });
  expect(result.status, `${result.stdout}${result.stderr}`).toBe(0);
}

beforeEach(async () => {
  fresh = await startFreshDatabase();
  database = new pg.Pool({ connectionString: fresh.url });
});
afterEach(async () => {
  await database?.end();
  await fresh?.stop();
});

describe("the migration that gives habits a look", () => {
  test("test_every_habit_gets_a_colour_an_icon_and_a_place_and_keeps_its_check_ins", async () => {
    // node-pg-migrate's `up <N>` runs the first N migrations not yet run.
    migrate(String(MIGRATIONS_BEFORE_LOOKS));
    expect((await database.query("SELECT name FROM pgmigrations ORDER BY id")).rows.map((row) => row.name))
      .toEqual(["1796688000000_tracer", "1796860800000_sign-in"]);
    // As live: the owner's account and its "Read" with check-ins, beside the tracer's fixed user and its "Read". A second
    // habit, which no account could have made, shows that each account's habits keep the order the list showed.
    const owner = "00000000-0000-4000-8000-00000000000a";
    await database.query("INSERT INTO accounts (id, time_zone) VALUES ($1, 'America/New_York')", [owner]);
    await database.query(
      `INSERT INTO habits (id, account_id, name) VALUES
         ('00000000-0000-4000-8000-0000000000b1', $1, 'Read'), ('00000000-0000-4000-8000-0000000000b2', $1, 'Walk')`,
      [owner]);
    await database.query(
      `INSERT INTO day_records (habit_id, day, amount) VALUES
         ('00000000-0000-4000-8000-0000000000b1', '2026-12-10', 1),
         ('00000000-0000-4000-8000-0000000000b1', '2026-12-11', 1),
         ('00000000-0000-4000-8000-0000000000b2', '2026-12-11', 1)`);
    const habitsBefore = (await database.query("SELECT id, account_id, name FROM habits ORDER BY id")).rows;
    const recordsBefore = (await database.query("SELECT * FROM day_records ORDER BY habit_id, day")).rows;

    migrate();

    const habitsAfter = await database.query(
      "SELECT id, account_id, name, colour, icon, position FROM habits ORDER BY account_id, position");
    expect(habitsAfter.rows.map(({ id, account_id, name }) => ({ id, account_id, name })))
      .toEqual(expect.arrayContaining(habitsBefore));
    expect(habitsAfter.rows).toHaveLength(habitsBefore.length);
    expect(habitsAfter.rows.filter((habit) => habit.account_id === owner)).toEqual([
      expect.objectContaining({ name: "Read", colour: "green", icon: "book", position: 1 }),
      expect.objectContaining({ name: "Walk", colour: "green", icon: "book", position: 2 }),
    ]);
    expect(habitsAfter.rows.every((habit) => habit.colour === "green" && habit.icon === "book")).toBe(true);
    expect((await database.query("SELECT * FROM day_records ORDER BY habit_id, day")).rows).toEqual(recordsBefore);
  });
});

describe("the migration that stores when each habit was created", () => {
  test("test_habits_already_stored_get_their_accounts_sign_up_and_the_order_of_the_list_and_keep_their_check_ins", async () => {
    // Should count the last habit of the list as the oldest, an archived one among them, each account on its own.
    migrate(String(MIGRATIONS_BEFORE_CREATION));
    expect((await database.query("SELECT name FROM pgmigrations ORDER BY id")).rows.at(-1).name)
      .toBe("1797379200000_categories");
    const owner = "00000000-0000-4000-8000-00000000000a";
    const signUp = "2026-12-12T09:30:00.000Z";
    await database.query(
      `INSERT INTO auth_users ("id", "name", "email", "emailVerified", "createdAt")
       VALUES ('person', 'Ana', 'ana@example.com', true, $1)`, [signUp]);
    await database.query(
      "INSERT INTO accounts (id, time_zone, user_id) VALUES ($1, 'America/New_York', 'person')", [owner]);
    await database.query(
      `INSERT INTO habits (account_id, name, colour, icon, position, archived) VALUES
         ($1, 'Walk', 'green', 'shoe', 0, true), ($1, 'Read', 'green', 'book', 1, false),
         ($1, 'Swim', 'blue', 'glass', -2, false), ($1, 'Water', 'blue', 'glass', -1, false)`, [owner]);
    await database.query("INSERT INTO day_records (habit_id, day, amount) SELECT id, '2026-12-11', 1 FROM habits");
    const recordsBefore = (await database.query("SELECT * FROM day_records ORDER BY habit_id, day")).rows;
    const looks = "SELECT id, account_id, name, colour, icon, position, archived FROM habits ORDER BY id";
    const habitsBefore = (await database.query(looks)).rows;
    const migratedFrom = Date.now();

    migrate();

    const { rows } = await database.query(
      "SELECT name, created_at, creation_order FROM habits WHERE account_id = $1 ORDER BY creation_order", [owner]);
    expect(rows).toEqual(["Read", "Walk", "Water", "Swim"].map((name, index) => (
      { name, created_at: new Date(signUp), creation_order: index + 1 })));
    // The tracer's fixed user never signed up.
    const fixed = await database.query(
      "SELECT created_at, creation_order FROM habits WHERE account_id <> $1", [owner]);
    expect(fixed.rows).toEqual([{ created_at: expect.any(Date), creation_order: 1 }]);
    expect(fixed.rows[0].created_at.getTime()).toBeGreaterThanOrEqual(migratedFrom);
    expect((await database.query(looks)).rows).toEqual(habitsBefore);
    expect((await database.query("SELECT * FROM day_records ORDER BY habit_id, day")).rows).toEqual(recordsBefore);
  });
});

describe("the migration that stores how each habit is tracked", () => {
  test("test_every_habit_already_stored_is_yes_or_no_and_nothing_stored_changes", async () => {
    migrate(String(MIGRATIONS_BEFORE_TRACKING));
    expect((await database.query("SELECT name FROM pgmigrations ORDER BY id")).rows.at(-1).name)
      .toBe("1797638400000_chosen-habits");
    await database.query(
      `INSERT INTO habits (account_id, name, colour, icon, position, created_at, creation_order, archived)
       SELECT account_id, 'Walk', 'blue', 'shoe', 2, now(), 2, true FROM habits`);
    await database.query(
      `INSERT INTO day_records (habit_id, day, amount)
       SELECT id, day, 1 FROM habits, unnest('{2026-12-10,2026-12-11}'::date[]) AS day`);
    const habitsBefore = (await database.query("SELECT * FROM habits ORDER BY id")).rows;
    const recordsBefore = (await database.query("SELECT * FROM day_records ORDER BY habit_id, day")).rows;
    expect([habitsBefore.length, recordsBefore.length]).toEqual([2, 4]);

    migrate();

    expect((await database.query("SELECT * FROM habits ORDER BY id")).rows)
      .toEqual(habitsBefore.map((habit) => ({ ...habit, tracking: "yes-or-no", goal: "1", unit: null, on_tap: null })));
    expect((await database.query("SELECT * FROM day_records ORDER BY habit_id, day")).rows).toEqual(recordsBefore);
  });
});

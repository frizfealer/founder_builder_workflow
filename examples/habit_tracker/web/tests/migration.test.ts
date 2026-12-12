// The migration of build step 3, slice 1 (migrations/1797120000000_habit-looks.sql) on a database that holds what the
// live database holds before it: habits made before habits had a look, with their check-ins. It runs as Render runs it
// before a deploy, by `npm run migrate` (render.yaml), on a fresh database of its own (AD-4).
import { spawnSync } from "node:child_process";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import pg from "pg";
import { afterAll, beforeAll, describe, expect, test } from "vitest";
import { startFreshDatabase } from "../scripts/fresh-database.mjs";

const WEB = join(dirname(fileURLToPath(import.meta.url)), "..");
/** How many migrations were deployed before this slice: the tracer's and sign-in's. */
const MIGRATIONS_BEFORE = 2;

let fresh: Awaited<ReturnType<typeof startFreshDatabase>>;
let database: pg.Pool;

function migrate(...args: string[]) {
  const result = spawnSync("npm", ["run", "migrate", "--", ...args], {
    cwd: WEB, env: { ...process.env, DATABASE_URL: fresh.url }, encoding: "utf8",
  });
  expect(result.status, `${result.stdout}${result.stderr}`).toBe(0);
}

beforeAll(async () => {
  fresh = await startFreshDatabase();
  database = new pg.Pool({ connectionString: fresh.url });
});
afterAll(async () => {
  await database?.end();
  await fresh?.stop();
});

describe("the migration that gives habits a look", () => {
  test("test_every_habit_gets_a_colour_an_icon_and_a_place_and_keeps_its_check_ins", async () => {
    // node-pg-migrate's `up <N>` runs the first N migrations not yet run.
    migrate(String(MIGRATIONS_BEFORE));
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

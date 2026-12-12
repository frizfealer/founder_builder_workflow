// Creating habits (use case 1) and the list of today's habits with its week bars (use case 3; spec.md, "Build step 3,
// slice 1"), through the HTTP API (AD-2) on this run's fresh database (AD-4). Each test signs up users of its own,
// through the stand-in for the email service, so it reads no other test's habits; the account takes the time zone UTC
// from its browser, so noon UTC on a day, by the movable clock (AD-5), is that day for it. What a new account starts
// with live is shown on the second product, started with the test switches setting off.
import { randomBytes, randomUUID } from "node:crypto";
import pg from "pg";
import { afterAll, describe, expect, inject, test } from "vitest";
import { Visitor, type Answer, type TodayView } from "./visitor";

const database = new pg.Pool({ connectionString: inject("databaseUrl") });
const liveLikeDatabase = new pg.Pool({ connectionString: inject("liveLikeDatabaseUrl") });
afterAll(() => Promise.all([database.end(), liveLikeDatabase.end()]));

const DAY_MS = 24 * 60 * 60 * 1000;
/** Less than the 30 days a sign-in lasts from the last visit. */
const LONGEST_GAP_BETWEEN_VISITS_MS = 20 * DAY_MS;

let users = 0;

async function setClock(now: Date) {
  expect((await new Visitor().call("PUT", "/api/test/clock", { now: now.toISOString() })).status).toBe(200);
}

async function clock(): Promise<Date> {
  return new Date((await new Visitor().call("GET", "/api/test/clock")).body.now);
}

async function giveNewAccountsRead(on: boolean) {
  expect((await new Visitor().call("PUT", "/api/test/read-for-new-accounts", { on })).status).toBe(200);
}

/**
 * A user who has just signed up, with the habit "Read" only when `withRead`, as a local run's switch gives it. Signed
 * up at noon on `day`, or on a minute of its own in February 2027, so that no two users ask for a link in one minute.
 */
async function newUser({ withRead = false, day }: { withRead?: boolean; day?: string } = {}): Promise<Visitor> {
  const user = new Visitor("UTC");
  users += 1;
  await setClock(day ? new Date(`${day}T12:00:00Z`) : new Date(Date.UTC(2027, 1, 1, 0, users)));
  await giveNewAccountsRead(withRead);
  try {
    await user.signInByLink(`habits.${users}@example.com`);
    // The account is made at the first request after sign-up.
    await user.today();
  } finally {
    await giveNewAccountsRead(true);
  }
  return user;
}

function create(user: Visitor, habit: Record<string, unknown>): Promise<Answer> {
  return user.call("POST", "/api/habits", habit);
}

async function createAll(user: Visitor, names: string[]) {
  for (const name of names) expect((await create(user, { name, colour: "blue", icon: "shoe" })).status).toBe(201);
}

const namesIn = (view: TodayView) => view.habits.map((habit) => habit.name);

async function storedNames(email: string): Promise<string[]> {
  const { rows } = await database.query(
    `SELECT h.name FROM habits h JOIN accounts a ON a.id = h.account_id JOIN auth_users u ON u.id = a.user_id
      WHERE u.email = $1 ORDER BY h.name`,
    [email]);
  return rows.map((row) => row.name);
}

/**
 * A person who has just signed up on the live-like product, started as it runs live with the test switches setting
 * off, and so with no stand-in for the email service. The link the email would carry is stored as Better Auth's
 * magic-link plugin stores one (better-auth 1.7.30, tokens kept plain) and opened, so the product itself signs the
 * person in and makes their account at the next request, as live.
 */
async function newLiveLikeUser(email: string): Promise<Visitor> {
  const user = new Visitor("UTC", inject("liveLikeUrl"));
  const token = randomBytes(24).toString("base64url");
  await liveLikeDatabase.query(
    `INSERT INTO auth_verifications (id, identifier, value, "expiresAt")
       VALUES ($1, $2, $3, now() + interval '15 minutes')`,
    [randomUUID(), `magic-link:${token}`, JSON.stringify({ type: "magic-link", email })]);
  const opened = await user.open(`/api/auth/magic-link/verify?token=${token}&callbackURL=/`);
  expect(opened.location, "sent back to the habit tracker, signed in").toBe(`${user.product}/`);
  return user;
}

/** Moves the clock forward to noon on `day`, visiting on the way often enough that the user's sign-in lasts. */
async function liveUntil(user: Visitor, day: string) {
  const target = new Date(`${day}T12:00:00Z`);
  let now = await clock();
  while (target.getTime() - now.getTime() > LONGEST_GAP_BETWEEN_VISITS_MS) {
    now = new Date(now.getTime() + LONGEST_GAP_BETWEEN_VISITS_MS);
    await setClock(now);
    await user.today();
  }
  await setClock(target);
}

async function checkInOn(user: Visitor, habitId: string, day: string) {
  await liveUntil(user, day);
  expect((await user.call("PUT", `/api/habits/${habitId}/days/${day}`, { done: true })).status).toBe(200);
}

describe("creating a habit", () => {
  test("test_habit_is_created_with_its_name_colour_and_icon_for_that_account_only", async () => {
    const ana = await newUser();
    const anasEmail = `habits.${users}@example.com`;
    const bo = await newUser();
    const bosEmail = `habits.${users}@example.com`;

    const answer = await create(ana, { name: "Read", colour: "green", icon: "book" });
    const withEmoji = await create(ana, { name: "Run", colour: "red", icon: "🏃‍♀️" });

    expect([answer.status, withEmoji.status]).toEqual([201, 201]);
    expect(answer.body.habits).toMatchObject([{ name: "Read", colour: "green", icon: "book" }]);
    expect((await ana.today()).habits).toMatchObject([
      { name: "Run", colour: "red", icon: "🏃‍♀️" },
      { name: "Read", colour: "green", icon: "book" },
    ]);
    expect((await bo.today()).habits).toEqual([]);
    expect(await storedNames(anasEmail)).toEqual(["Read", "Run"]);
    expect(await storedNames(bosEmail)).toEqual([]);
  });

  test("test_habit_just_created_comes_first_in_the_list_of_todays_habits", async () => {
    const user = await newUser();
    await createAll(user, ["Stretch", "Walk"]);
    expect(namesIn(await user.today())).toEqual(["Walk", "Stretch"]);

    const answer = await create(user, { name: "Read", colour: "green", icon: "book" });

    expect(namesIn(answer.body)).toEqual(["Read", "Walk", "Stretch"]);
    expect(namesIn(await user.today())).toEqual(["Read", "Walk", "Stretch"]);
  });

  test("test_name_is_required", async () => {
    const user = await newUser();

    const answers = [
      await create(user, { colour: "green", icon: "book" }),
      await create(user, { name: "", colour: "green", icon: "book" }),
      await create(user, { name: "   ", colour: "green", icon: "book" }),
      await create(user, { name: 7, colour: "green", icon: "book" }),
    ];

    expect(answers.map((answer) => [answer.status, answer.body.error])).toEqual(
      Array(4).fill([400, "a name is required"]));
    expect((await user.today()).habits).toEqual([]);
  });

  test("test_name_has_up_to_50_characters", async () => {
    const user = await newUser();
    // An emoji outside the first 65,536 code points is one character, though JavaScript counts it as two.
    const smiles = (n: number) => "😀".repeat(n);

    const answers = [
      await create(user, { name: "a".repeat(50), colour: "green", icon: "book" }),
      await create(user, { name: "a".repeat(51), colour: "green", icon: "book" }),
      await create(user, { name: smiles(50), colour: "green", icon: "book" }),
      await create(user, { name: smiles(51), colour: "green", icon: "book" }),
    ];

    expect(answers.map((answer) => answer.status)).toEqual([201, 400, 201, 400]);
    expect(answers[1].body.error).toBe("a name has up to 50 characters");
    expect(namesIn(await user.today())).toEqual([smiles(50), "a".repeat(50)]);
  });

  test("test_two_habits_may_have_the_same_name", async () => {
    const user = await newUser();
    await createAll(user, ["Read"]);

    const answer = await create(user, { name: "Read", colour: "teal", icon: "pen" });

    expect(answer.status).toBe(201);
    const habits = (await user.today()).habits;
    expect(namesIn({ habits } as TodayView)).toEqual(["Read", "Read"]);
    expect(new Set(habits.map((habit) => habit.id)).size).toBe(2);
  });

  test("test_colour_and_icon_are_ones_offered_or_one_emoji", async () => {
    const user = await newUser();
    const colours = ["green", "blue", "teal", "yellow", "red", "purple"];
    const icons = ["book", "shoe", "glass", "bed", "dumbbell", "apple", "pen", "music", "leaf", "sun", "heart", "pill"];

    const offered = [];
    for (const [i, icon] of icons.entries()) {
      offered.push((await create(user, { name: icon, colour: colours[i % colours.length], icon })).status);
    }
    const refused = [
      await create(user, { name: "A", icon: "book" }),
      await create(user, { name: "A", colour: "pink", icon: "book" }),
      await create(user, { name: "A", colour: "green" }),
      await create(user, { name: "A", colour: "green", icon: "rocket" }),
      await create(user, { name: "A", colour: "green", icon: "ab" }),
      await create(user, { name: "A", colour: "green", icon: "7" }),
      await create(user, { name: "A", colour: "green", icon: "😀😀" }),
    ];

    expect(offered).toEqual(Array(12).fill(201));
    expect(refused.map((answer) => answer.status)).toEqual(Array(7).fill(400));
    expect(refused[1].body.error).toBe("the colour is one of green, blue, teal, yellow, red, purple");
    expect(refused[3].body.error).toBe(
      "the icon is one of book, shoe, glass, bed, dumbbell, apple, pen, music, leaf, sun, heart, pill, or one emoji");
    expect(namesIn(await user.today())).toEqual([...icons].reverse());
  });

  test("test_done_habit_stays_in_its_place", async () => {
    const user = await newUser();
    await createAll(user, ["Water", "Walk", "Read"]);
    const before = await user.today();
    const walk = before.habits[1];

    const answer = await user.call("PUT", `/api/habits/${walk.id}/days/${before.today}`, { done: true });

    expect(answer.status).toBe(200);
    expect(namesIn(answer.body)).toEqual(["Read", "Walk", "Water"]);
    const after = await user.today();
    expect(namesIn(after)).toEqual(["Read", "Walk", "Water"]);
    expect(after.habits[1].days.at(-1)).toEqual({ date: before.today, done: true });
  });
});

describe("what a new account starts with", () => {
  test("test_new_account_starts_with_no_habit_once_its_switch_is_off", async () => {
    expect((await newUser({ withRead: false }).then((user) => user.today())).habits).toEqual([]);
  });

  test("test_new_account_starts_with_no_habit_on_the_live_like_product", async () => {
    const email = "new.live.like@example.com";
    const user = await newLiveLikeUser(email);

    expect((await user.today()).habits).toEqual([]);
    const { rows } = await liveLikeDatabase.query(
      `SELECT count(h.id)::int AS habits FROM accounts a JOIN auth_users u ON u.id = a.user_id
         LEFT JOIN habits h ON h.account_id = a.id WHERE u.email = $1 GROUP BY a.id`,
      [email]);
    expect(rows).toEqual([{ habits: 0 }]);
  });

  test("test_new_account_starts_with_read_while_its_switch_is_on", async () => {
    const { habits } = await (await newUser({ withRead: true })).today();

    expect(habits).toMatchObject([{ name: "Read", colour: "green", icon: "book" }]);
  });

  test("test_switch_takes_only_on_or_off", async () => {
    const answer = await new Visitor().call("PUT", "/api/test/read-for-new-accounts", { on: "no" });

    expect(answer.status).toBe(400);
  });
});

describe("the week bars", () => {
  test("test_week_bars_count_the_days_done_in_each_of_the_last_13_weeks_starting_on_monday", async () => {
    const user = await newUser({ day: "2025-12-07" });
    await createAll(user, ["Read"]);
    const read = (await user.today()).habits[0].id;
    // Sunday 7 December 2025 is the day before the first of the 13 weeks that end with the week of Thursday 5 March
    // 2026, which starts on Monday 2 March.
    for (const day of ["2025-12-07", "2025-12-08", "2025-12-14", "2026-03-01", "2026-03-02", "2026-03-05"]) {
      await checkInOn(user, read, day);
    }

    const { today, habits } = await user.today();

    expect(today).toBe("2026-03-05");
    const weeks = habits[0].weeks;
    expect(weeks.map((week) => week.start)).toEqual(
      Array.from({ length: 13 }, (_, i) => new Date(Date.UTC(2025, 11, 8 + 7 * i)).toISOString().slice(0, 10)));
    expect(weeks.map((week) => week.done)).toEqual([2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2]);

    // The week of today counts its days up to today only.
    await setClock(new Date("2026-03-04T12:00:00Z"));
    expect((await user.today()).habits[0].weeks.at(-1)).toEqual({ start: "2026-03-02", done: 1 });
  });
});

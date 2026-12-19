// Habits tracked by count and by measure (use cases 11 and 12; rules 5 to 6; spec.md, "Build step 6"), through the HTTP
// API (AD-2) on this run's fresh database (AD-4), with "today" from the movable clock (AD-5). Each test signs up users of
// its own. First every scenario of features/11-track-by-count.feature and features/12-track-by-measure.feature, by its
// title, a tap and the editor sending what the page sends; then what no scenario says. How the pages show and send the
// same is in tests/amount-pages.test.ts.
import { readFileSync } from "node:fs";
import pg from "pg";
import { afterAll, describe, expect, inject, test } from "vitest";
import { isPartlyFilled, tapOpensEditor, type ShownDay } from "../lib/tracking";
import { actForFixedUser, newUser, setClock } from "./users";
import { Visitor, type Answer, type TodayView } from "./visitor";

const database = new pg.Pool({ connectionString: inject("databaseUrl") });
afterAll(() => database.end());

const NOW = "2026-03-05T12:00:00Z";
const TODAY = "2026-03-05";
const [MONDAY, TUESDAY, WEDNESDAY] = ["2026-03-02", "2026-03-03", "2026-03-04"];

const ADD_ONE = { mode: "count", goal: 8, onTap: "add-one" };
const ENTER_TOTAL = { mode: "count", goal: 8, onTap: "enter-total" };
const KM = { mode: "measure", goal: 10, unit: "km" };

const userNow = () => newUser("amounts", NOW, []);
const create = (user: Visitor, name: string, tracking?: unknown) =>
  user.call("POST", "/api/habits", { name, colour: "blue", icon: "glass", tracking });
const edit = (user: Visitor, habitId: string, change: Record<string, unknown>) =>
  user.call("PUT", `/api/habits/${habitId}`, { name: "Water", colour: "blue", icon: "glass", ...change });
const change = (user: Visitor, habitId: string, asked: unknown, date = TODAY) =>
  user.call("PUT", `/api/habits/${habitId}/days/${date}`, asked);

function ok(answer: Answer): Answer {
  expect(answer.status, JSON.stringify(answer.body)).toBeLessThan(300);
  return answer;
}

/** A user with one habit, tracked so, and its id. */
async function userWith(name: string, tracking: unknown): Promise<{ user: Visitor; id: string }> {
  const user = await userNow();
  return { user, id: ok(await create(user, name, tracking)).body.habits[0].id };
}

async function habitOf(user: Visitor, id: string): Promise<TodayView["habits"][number]> {
  return (await user.today()).habits.find((habit) => habit.id === id)!;
}

const todayOf = async (user: Visitor, id: string): Promise<ShownDay> => (await habitOf(user, id)).days.at(-1)!;

/** "done", "partly filled" or "not done", with today's amount. */
async function shownToday(user: Visitor, id: string): Promise<[number, string]> {
  const day = await todayOf(user, id);
  return [day.amount!, day.done ? "done" : isPartlyFilled(day) ? "partly filled" : "not done"];
}

/** Types `amount` in the editor opened now, and saves it. */
async function enter(user: Visitor, id: string, amount: unknown, date = TODAY): Promise<Answer> {
  const was = (await habitOf(user, id)).days.find((day) => day.date === date)!.amount;
  return change(user, id, { amount, was }, date);
}

/** A tap on today's button: "the editor opens", or the answer to what the page sends. */
async function tap(user: Visitor, id: string): Promise<Answer | "the editor opens"> {
  if (tapOpensEditor((await habitOf(user, id)).tracking)) return "the editor opens";
  return ok(await change(user, id, { addOne: true, forToday: true }));
}

async function stored(id: string): Promise<{ day: string; amount: string }[]> {
  const { rows } = await database.query(
    "SELECT to_char(day, 'YYYY-MM-DD') AS day, amount::text FROM day_records WHERE habit_id = $1 ORDER BY day", [id]);
  return rows;
}

const about = (answer: Answer) => [answer.status, answer.body.error];

const COUNT_SAYS = "a total is a whole number, 0 or more";
const MEASURE_SAYS = "an amount is a number, 0 or more, with up to two decimals";

const COUNT_SCENARIOS: Record<string, () => Promise<void>> = {
  'A count habit\'s "on tap" setting is chosen when the habit is created': async () => {
    const { user, id } = await userWith("Water", ADD_ONE);

    expect((await habitOf(user, id)).tracking).toEqual(ADD_ONE);
  },

  'With "add one", a tap adds one to today\'s total, and a day below its goal shows as partly filled': async () => {
    const { user, id } = await userWith("Water", ADD_ONE);
    ok(await enter(user, id, 3));

    await tap(user, id);

    expect(await shownToday(user, id)).toEqual([4, "partly filled"]);
  },

  "A day counts as done when its amount reaches the daily goal": async () => {
    const { user, id } = await userWith("Water", ADD_ONE);
    ok(await enter(user, id, 7));
    expect(await shownToday(user, id)).toEqual([7, "partly filled"]);

    await tap(user, id);

    expect(await shownToday(user, id)).toEqual([8, "done"]);
  },

  'With "enter total", a tap opens the editor to type the total': async () => {
    const { user, id } = await userWith("Water", ENTER_TOTAL);

    expect(await tap(user, id)).toBe("the editor opens");
    ok(await enter(user, id, "6"));

    expect(await shownToday(user, id)).toEqual([6, "partly filled"]);
  },

  'The "on tap" setting can be changed later': async () => {
    const { user, id } = await userWith("Water", ADD_ONE);

    ok(await edit(user, id, { tracking: ENTER_TOTAL }));

    expect(await tap(user, id)).toBe("the editor opens");
  },

  "The editor is always reachable, so an amount can be lowered": async () => {
    const { user, id } = await userWith("Water", ADD_ONE);
    ok(await enter(user, id, 8));

    ok(await enter(user, id, 5));

    expect(await shownToday(user, id)).toEqual([5, "partly filled"]);
  },

  "Streaks use done days only": async () => {
    const { user, id } = await userWith("Water", ADD_ONE);
    for (const [day, amount] of [[MONDAY, 5], [TUESDAY, 8], [WEDNESDAY, 8]] as const) ok(await enter(user, id, amount, day));

    expect((await habitOf(user, id)).streak).toEqual({ current: 2, best: 2 });
  },

  "A changed daily goal counts the whole history again, so the streak number can jump": async () => {
    const { user, id } = await userWith("Water", ADD_ONE);
    for (const [day, amount] of [[MONDAY, 6], [TUESDAY, 6], [WEDNESDAY, 8]] as const) ok(await enter(user, id, amount, day));
    expect((await habitOf(user, id)).streak.current).toBe(1);

    ok(await edit(user, id, { tracking: { ...ADD_ONE, goal: 6 } }));

    expect((await habitOf(user, id)).streak.current).toBe(3);
  },

  'With "add one", a tap after the daily goal is reached still adds one, and the amount above the goal is kept':
    async () => {
      const { user, id } = await userWith("Water", ADD_ONE);
      ok(await enter(user, id, 8));

      await tap(user, id);

      expect(await shownToday(user, id)).toEqual([9, "done"]);
      expect(await stored(id)).toEqual([{ day: TODAY, amount: "9" }]);
    },

  "Typing the total 0 clears the day": async () => {
    const { user, id } = await userWith("Water", ADD_ONE);
    ok(await enter(user, id, 5));

    ok(await enter(user, id, "0"));

    expect(await shownToday(user, id)).toEqual([0, "not done"]);
    expect(await stored(id)).toEqual([]);
  },

  // What the two controls write in the field is in tests/amount-pages.test.ts; this is what saving it stores.
  'In the editor the user can choose "minus one" or "return to 0"': async () => {
    const { user, id } = await userWith("Water", ADD_ONE);
    ok(await enter(user, id, 5));

    ok(await enter(user, id, "4"));
    expect(await shownToday(user, id)).toEqual([4, "partly filled"]);
    ok(await enter(user, id, "0"));

    expect(await shownToday(user, id)).toEqual([0, "not done"]);
  },

  "A count's total is a whole number, 0 or more": async () => {
    const { user, id } = await userWith("Water", ADD_ONE);
    ok(await enter(user, id, 3));

    for (const total of [2.5, -1, "2.5", "-1"]) {
      expect(about(await enter(user, id, total)), String(total)).toEqual([400, COUNT_SAYS]);
    }

    expect(await shownToday(user, id)).toEqual([3, "partly filled"]);
  },
};

const MEASURE_SCENARIOS: Record<string, () => Promise<void>> = {
  "A user creates a measure habit with a unit they name and a daily goal": async () => {
    const { user, id } = await userWith("Cycle", KM);

    expect((await habitOf(user, id)).tracking).toEqual(KM);
  },

  "A tap opens the editor for the amount, and a day below its goal shows as partly filled": async () => {
    const { user, id } = await userWith("Cycle", KM);

    expect(await tap(user, id)).toBe("the editor opens");
    ok(await enter(user, id, "5.25"));

    expect(await shownToday(user, id)).toEqual([5.25, "partly filled"]);
  },

  "A day counts as done when its amount reaches the daily goal": async () => {
    const { user, id } = await userWith("Cycle", KM);

    ok(await enter(user, id, 9.99));
    expect(await shownToday(user, id)).toEqual([9.99, "partly filled"]);
    ok(await enter(user, id, 10));

    expect(await shownToday(user, id)).toEqual([10, "done"]);
  },

  "An amount can be lowered in the editor": async () => {
    const { user, id } = await userWith("Cycle", KM);
    ok(await enter(user, id, 10));

    ok(await enter(user, id, 4));

    expect(await shownToday(user, id)).toEqual([4, "partly filled"]);
  },

  "A measure accepts a positive number with up to two decimals": async () => {
    const { user, id } = await userWith("Cycle", KM);

    for (const amount of [7, 0.5, 5.25]) {
      ok(await enter(user, id, amount));
      expect((await todayOf(user, id)).amount).toBe(amount);
      ok(await enter(user, id, 0));
      ok(await enter(user, id, String(amount)));
      expect(await stored(id)).toEqual([{ day: TODAY, amount: String(amount) }]);
    }
  },

  "A measure does not accept a number below 0 or with more than two decimals": async () => {
    const { user, id } = await userWith("Cycle", KM);
    ok(await enter(user, id, 3));

    for (const amount of [5.125, -2, "5.125", "-2"]) {
      expect(about(await enter(user, id, amount)), String(amount)).toEqual([400, MEASURE_SAYS]);
    }

    expect(await shownToday(user, id)).toEqual([3, "partly filled"]);
  },

  "The unit is free text and nothing is converted": async () => {
    const { user, id } = await userWith("Meditate", { mode: "measure", goal: 20, unit: "minutes" });

    ok(await enter(user, id, 90));

    expect((await habitOf(user, id)).tracking).toMatchObject({ unit: "minutes" });
    expect(await shownToday(user, id)).toEqual([90, "done"]);
  },

  "Entering 0 clears the day": async () => {
    const { user, id } = await userWith("Cycle", KM);
    ok(await enter(user, id, 3));

    ok(await enter(user, id, 0));

    expect(await shownToday(user, id)).toEqual([0, "not done"]);
    expect(await stored(id)).toEqual([]);
  },

  "A changed daily goal of a measure counts the whole history again": async () => {
    const { user, id } = await userWith("Cycle", KM);
    for (const [day, amount] of [[MONDAY, 6], [TUESDAY, 6], [WEDNESDAY, 10]] as const) ok(await enter(user, id, amount, day));
    expect((await habitOf(user, id)).streak.current).toBe(1);

    ok(await edit(user, id, { tracking: { ...KM, goal: 6 } }));

    expect((await habitOf(user, id)).streak.current).toBe(3);
  },
};

describe.each([
  { file: "11-track-by-count.feature", scenarios: COUNT_SCENARIOS },
  { file: "12-track-by-measure.feature", scenarios: MEASURE_SCENARIOS },
])("the scenarios of features/$file", ({ file, scenarios }) => {
  test("test_every_scenario_of_the_feature_is_here", () => {
    const feature = readFileSync(new URL(`../../features/${file}`, import.meta.url), "utf8");
    const titles = [...feature.matchAll(/^ *Scenario(?: Outline)?: (.*)$/gm)].map(([, title]) => title.trim());

    expect(Object.keys(scenarios)).toEqual(titles);
  });

  for (const [title, scenario] of Object.entries(scenarios)) test(title, scenario);
});

describe("creating a habit tracked by count or by measure", () => {
  test("test_a_habit_created_without_a_tracking_is_yes_or_no", async () => {
    const user = await userNow();

    ok(await create(user, "Read"));
    ok(await create(user, "Walk", { mode: "yes-or-no" }));

    const { habits } = await user.today();
    expect(habits.map((habit) => habit.tracking)).toEqual([{ mode: "yes-or-no" }, { mode: "yes-or-no" }]);
    expect(habits[0].days.at(-1)).toEqual({ date: TODAY, done: false });
  });

  test("test_the_goal_and_the_unit_at_their_limits_are_taken", async () => {
    const taken = [
      { mode: "count", goal: 1, onTap: "add-one" },
      { mode: "measure", goal: 0.01, unit: "x" },
      { mode: "measure", goal: 12.5, unit: "😀".repeat(20) },
    ];
    const user = await userNow();

    for (const tracking of taken) expect(ok(await create(user, "Water", tracking)).body.habits[0].tracking).toEqual(tracking);
    const typed = await userWith("Water", { mode: "measure", goal: " 2.50 ", unit: "  litres " });

    expect((await habitOf(typed.user, typed.id)).tracking).toEqual({ mode: "measure", goal: 2.5, unit: "litres" });
  });

  test("test_an_unknown_mode_and_a_goal_unit_or_on_tap_setting_outside_the_limits_create_nothing", async () => {
    const user = await userNow();
    const countGoal = "a count's daily goal is a whole number, 1 or more";
    const measureGoal = "a measure's daily goal is a number above 0, with up to two decimals";
    const mode = "a habit's tracking mode is one of yes-or-no, count, measure";
    const refused: [unknown, string][] = [
      [{ mode: "quit" }, mode],
      ["count", mode],
      [null, mode],
      [{ goal: 8, onTap: "add-one" }, mode],
      ...[0, -1, 2.5, "", "eight", null, undefined, true, [8], "1e3", 1e21]
        .map((goal): [unknown, string] => [{ ...ADD_ONE, goal }, countGoal]),
      ...[0, "0.00", -2, 5.125, "5,25", "", undefined]
        .map((goal): [unknown, string] => [{ ...KM, goal }, measureGoal]),
      [{ ...KM, goal: 1_000_000_000_001 }, "a number goes up to 1,000,000,000,000"],
      [{ ...ADD_ONE, onTap: "ask" }, 'a count\'s "on tap" setting is one of add-one, enter-total'],
      [{ mode: "count", goal: 8 }, 'a count\'s "on tap" setting is one of add-one, enter-total'],
      [{ ...KM, unit: "   " }, "a measure's unit is required"],
      [{ mode: "measure", goal: 10 }, "a measure's unit is required"],
      [{ ...KM, unit: "a".repeat(21) }, "a unit has up to 20 characters"],
    ];

    for (const [tracking, why] of refused) {
      expect(about(await create(user, "Water", tracking)), JSON.stringify(tracking)).toEqual([400, why]);
    }

    expect((await user.today()).habits).toEqual([]);
  });

  test("test_the_free_limit_counts_habits_of_every_mode", async () => {
    const user = await userNow();
    for (const tracking of [undefined, ADD_ONE, KM]) ok(await create(user, "Water", tracking));

    expect((await create(user, "Water", KM)).status).toBe(402);
    expect((await user.today()).habits).toHaveLength(3);
  });
});

describe("editing how a habit is tracked", () => {
  test("test_goal_unit_and_on_tap_change_and_the_amounts_stay", async () => {
    const { user, id } = await userWith("Cycle", KM);
    ok(await enter(user, id, 5.25));
    const miles = { mode: "measure", goal: 5.25, unit: "miles" };

    const answer = ok(await edit(user, id, { tracking: { ...miles, goal: "5.25" } }));

    expect(answer.body.habits[0].tracking).toEqual(miles);
    expect(await shownToday(user, id)).toEqual([5.25, "done"]);
  });

  test("test_an_edit_that_names_no_tracking_leaves_it_as_it_is", async () => {
    const { user, id } = await userWith("Water", ADD_ONE);

    ok(await edit(user, id, { name: "Glasses" }));

    expect(await habitOf(user, id)).toMatchObject({ name: "Glasses", tracking: ADD_ONE });
  });

  test("test_another_mode_is_refused_and_changes_nothing", async () => {
    const user = await userNow();
    const tracked = [{ mode: "yes-or-no" }, ADD_ONE, KM];
    const others = [[ADD_ONE, KM, "count"], [KM, { mode: "yes-or-no" }, "measure"], [ENTER_TOTAL, { mode: "yes-or-no" }, null]];
    const says = ["only a habit's name, colour and icon can be changed", ...Array(2).fill("a habit's tracking mode is fixed when it is created")];

    for (const [i, tracking] of tracked.entries()) {
      const id = ok(await create(user, "Water", tracking)).body.habits[0].id;
      for (const other of others[i]) {
        expect(about(await edit(user, id, { name: "Changed", tracking: other }))).toEqual([400, says[i]]);
      }
      expect(await habitOf(user, id)).toMatchObject({ name: "Water", tracking });
      ok(await edit(user, id, { tracking }));
    }
  });

  test("test_a_goal_or_a_unit_outside_the_limits_changes_nothing_not_even_the_name", async () => {
    const { user, id } = await userWith("Cycle", KM);

    for (const tracking of [{ ...KM, goal: 0 }, { ...KM, goal: 1.005 }, { ...KM, unit: "" }, { ...KM, unit: "a".repeat(21) }]) {
      expect((await edit(user, id, { name: "Changed", tracking })).status).toBe(400);
    }

    expect(await habitOf(user, id)).toMatchObject({ name: "Cycle", tracking: KM });
  });
});

describe("a day's amount", () => {
  test("test_done_days_alone_fill_the_bars_the_history_and_both_streaks", async () => {
    const { user, id } = await userWith("Water", ADD_ONE);
    const amounts = { "2026-02-23": 8, "2026-02-24": 8, "2026-02-25": 9, [MONDAY]: 8, [TUESDAY]: 7, [WEDNESDAY]: 8, [TODAY]: 2 };
    let shown = 0;
    for (const [day, amount] of Object.entries(amounts)) ok(await change(user, id, { amount, was: shown }, day));

    const habit = await habitOf(user, id);
    const history = (await user.call("GET", "/api/history")).body.habits[0];

    expect(habit.weeks.slice(-2).map((week) => week.done)).toEqual([3, 2]);
    expect(habit.streak).toEqual({ current: 1, best: 3 });
    expect(history.tracking).toEqual(ADD_ONE);
    expect(history.days.slice(-5)).toEqual([
      { date: "2026-03-01", done: false, amount: 0 },
      { date: MONDAY, done: true, amount: 8 },
      { date: TUESDAY, done: false, amount: 7 },
      { date: WEDNESDAY, done: true, amount: 8 },
      { date: TODAY, done: false, amount: 2 },
    ]);
    expect(history.days.filter((day: ShownDay) => day.done)).toHaveLength(5);
  });

  test("test_a_raised_goal_takes_done_days_back", async () => {
    const { user, id } = await userWith("Cycle", KM);
    for (const day of [TUESDAY, WEDNESDAY, TODAY]) ok(await enter(user, id, 10, day));
    expect((await habitOf(user, id)).streak).toEqual({ current: 3, best: 3 });

    ok(await edit(user, id, { tracking: { ...KM, goal: 10.01 } }));

    const habit = await habitOf(user, id);
    expect(habit.streak).toEqual({ current: 0, best: 0 });
    expect(habit.weeks.at(-1)!.done).toBe(0);
    expect(await shownToday(user, id)).toEqual([10, "partly filled"]);
  });

  test("test_amounts_not_accepted_store_nothing", async () => {
    const count = await userWith("Water", ADD_ONE);
    const measure = await userWith("Cycle", KM);

    for (const amount of ["", " ", "five", "1e3", "5,25", "5.", "0x10", true, [5], {}, null, 1e21]) {
      expect(about(await enter(count.user, count.id, amount)), String(amount)).toEqual([400, COUNT_SAYS]);
      expect(about(await enter(measure.user, measure.id, amount)), String(amount)).toEqual([400, MEASURE_SAYS]);
    }
    expect(about(await enter(measure.user, measure.id, "1000000000000.01")))
      .toEqual([400, "a number goes up to 1,000,000,000,000"]);

    expect([await stored(count.id), await stored(measure.id)]).toEqual([[], []]);
  });

  test("test_each_mode_takes_only_what_it_is_tracked_by", async () => {
    const user = await userNow();
    const ids: string[] = [];
    for (const tracking of [undefined, ADD_ONE, KM]) ids.push(ok(await create(user, "Water", tracking)).body.habits[0].id);
    const [yesOrNo, count, measure] = ids;

    const answers = [
      await change(user, yesOrNo, { amount: 1, was: 0 }),
      await change(user, yesOrNo, { addOne: true }),
      await change(user, count, { done: true }),
      await change(user, measure, { done: false }),
      await change(user, measure, { addOne: true }),
      await change(user, count, { amount: 5 }),
      await change(user, count, { amount: 5, was: "many" }),
      await change(user, count, { addOne: 2 }),
      await change(user, count, { addOne: true, amount: 5, was: 0 }),
      await change(user, count, {}),
    ];

    expect(answers.map((answer) => answer.status)).toEqual(Array(10).fill(400));
    for (const id of ids) expect(await stored(id)).toEqual([]);
  });

  test("test_the_days_that_can_change_are_those_of_any_habit", async () => {
    const { user, id } = await userWith("Water", ADD_ONE);

    ok(await change(user, id, { amount: 3, was: 0 }, "2025-03-05"));

    expect((await change(user, id, { amount: 3, was: 0 }, "2025-03-04")).status).toBe(422);
    expect((await change(user, id, { addOne: true }, "2026-03-06")).status).toBe(422);
    expect((await change(user, id, { addOne: true, forToday: true }, WEDNESDAY)).status).toBe(409);
    expect(await stored(id)).toEqual([{ day: "2025-03-05", amount: "3" }]);
  });

  test("test_no_one_reaches_the_amounts_of_another_account", async () => {
    const { user, id } = await userWith("Water", ADD_ONE);
    ok(await enter(user, id, 3));
    const other = await userNow();

    expect((await change(other, id, { addOne: true })).status).toBe(404);
    expect((await change(other, id, { amount: 0, was: 3 })).status).toBe(404);
    await actForFixedUser(false);
    try {
      expect((await change(new Visitor(), id, { addOne: true })).status).toBe(401);
    } finally {
      await actForFixedUser(true);
    }
    expect(await stored(id)).toEqual([{ day: TODAY, amount: "3" }]);
  });

  test("test_an_archived_habit_takes_no_amount_until_it_is_restored", async () => {
    const { user, id } = await userWith("Water", ADD_ONE);
    ok(await enter(user, id, 3));
    ok(await user.call("POST", `/api/habits/${id}/archive`));

    for (const asked of [{ addOne: true }, { amount: 5, was: 3 }, { amount: 0, was: 3 }]) {
      expect(about(await change(user, id, asked))).toEqual([409, "the habit is archived: restore it first"]);
    }

    ok(await user.call("POST", `/api/habits/${id}/restore`));
    expect(await habitOf(user, id)).toMatchObject({ tracking: ADD_ONE });
    expect(await shownToday(user, id)).toEqual([3, "partly filled"]);
  });

  test("test_a_read_only_habit_takes_no_amount_and_no_new_goal_and_shows_its_days", async () => {
    const { user, id } = await userWith("Water", ADD_ONE);
    const cycle = ok(await create(user, "Cycle", KM)).body.habits[0].id;
    for (const habit of [id, cycle]) ok(await enter(user, habit, 3));
    // Three older habits, as an account had before the free limit existed: they work, and the two above do not.
    await database.query(
      `INSERT INTO habits (account_id, name, colour, icon, position, created_at, creation_order)
       SELECT account_id, 'Older', 'green', 'book', 100 + n, created_at, -n
         FROM habits, generate_series(1, 3) AS n WHERE id = $1`, [id]);

    for (const habit of [id, cycle]) {
      for (const asked of [{ addOne: true }, { amount: 5, was: 3 }, { amount: 0, was: 3 }]) {
        expect(about(await change(user, habit, asked))).toEqual([403, "the habit is read-only on the free version"]);
        expect((await change(user, habit, asked, MONDAY)).status).toBe(403);
      }
      expect((await edit(user, habit, { tracking: { ...ADD_ONE, goal: 1 } })).status).toBe(403);
      expect(await habitOf(user, habit)).toMatchObject({ readOnly: true });
      expect(await shownToday(user, habit)).toEqual([3, "partly filled"]);
    }
  });
});

describe("two requests at once, and a tab that is behind", () => {
  test("test_taps_at_once_each_add_one", async () => {
    const { user, id } = await userWith("Water", ADD_ONE);

    const answers = await Promise.all(Array.from({ length: 12 }, () => change(user, id, { addOne: true })));

    expect(answers.map((answer) => answer.status)).toEqual(Array(12).fill(200));
    expect(await shownToday(user, id)).toEqual([12, "done"]);
  });

  test("test_a_tap_in_a_tab_that_is_behind_adds_to_what_the_server_holds", async () => {
    const { user, id } = await userWith("Water", ADD_ONE);
    // The second tab was loaded here, showing 0, and the first has entered 5 since.
    ok(await enter(user, id, 5));

    await tap(user, id);

    expect(await shownToday(user, id)).toEqual([6, "partly filled"]);
  });

  test("test_an_amount_entered_over_one_the_user_was_not_shown_is_refused", async () => {
    const { user, id } = await userWith("Cycle", KM);
    ok(await enter(user, id, 3));
    ok(await enter(user, id, 7.5));

    for (const amount of [4, 0, 9]) {
      expect(about(await change(user, id, { amount, was: 3 }))).toEqual([412, "the day's amount has changed since it was shown"]);
    }
    expect((await change(user, id, { amount: 4, was: 0 })).status).toBe(412);

    expect(await shownToday(user, id)).toEqual([7.5, "partly filled"]);
    ok(await change(user, id, { amount: 4, was: 7.5 }));
    expect(await shownToday(user, id)).toEqual([4, "partly filled"]);
  });

  test("test_of_amounts_entered_at_once_one_is_stored_and_the_others_are_told", async () => {
    const { user, id } = await userWith("Water", ADD_ONE);
    const totals = [2, 3, 4, 5, 6];

    const answers = await Promise.all(totals.map((amount) => change(user, id, { amount, was: 0 })));

    expect(answers.map((answer) => answer.status).sort()).toEqual([200, 412, 412, 412, 412]);
    const taken = totals[answers.findIndex((answer) => answer.status === 200)];
    expect(await stored(id)).toEqual([{ day: TODAY, amount: String(taken) }]);
  });

  test("test_the_same_amount_sent_again_is_taken", async () => {
    const { user, id } = await userWith("Water", ADD_ONE);

    ok(await change(user, id, { amount: 5, was: 0 }));
    ok(await change(user, id, { amount: 5, was: 0 }));

    expect(await stored(id)).toEqual([{ day: TODAY, amount: "5" }]);
  });
});

describe("what was stored before this step", () => {
  test("test_a_habit_stored_without_a_tracking_reads_as_yes_or_no_with_its_days", async () => {
    // As the version of the product before this step stores a habit and its check-ins.
    const user = await userNow();
    const { id: known } = ok(await create(user, "Walk")).body.habits[0];
    const { rows: [{ id }] } = await database.query(
      `INSERT INTO habits (account_id, name, colour, icon, position, created_at, creation_order)
       SELECT account_id, 'Read', 'green', 'book', -5, created_at, 2 FROM habits WHERE id = $1 RETURNING id`, [known]);
    await database.query(
      "INSERT INTO day_records (habit_id, day, amount) VALUES ($1, $2, 1), ($1, $3, 1)", [id, WEDNESDAY, TODAY]);

    const habit = await habitOf(user, id);

    expect(habit).toMatchObject({ name: "Read", tracking: { mode: "yes-or-no" }, streak: { current: 2, best: 2 } });
    expect(habit.days.slice(-3)).toEqual([
      { date: TUESDAY, done: false }, { date: WEDNESDAY, done: true }, { date: TODAY, done: true }]);
    ok(await change(user, id, { done: false }));
    expect(await stored(id)).toEqual([{ day: WEDNESDAY, amount: "1" }]);
  });
});

test("test_the_next_day_starts_with_no_amount", async () => {
  const { user, id } = await userWith("Water", ADD_ONE);
  ok(await enter(user, id, 8));

  await setClock("2026-03-06T12:00:00Z");

  const { days, streak } = await habitOf(user, id);
  expect(days.slice(-2)).toEqual([{ date: TODAY, done: true, amount: 8 }, { date: "2026-03-06", done: false, amount: 0 }]);
  expect(streak.current).toBe(1);
});

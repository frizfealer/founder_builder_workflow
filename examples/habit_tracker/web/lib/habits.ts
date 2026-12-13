import type { Account } from "./account";
import { today } from "./clock";
import { addDays, mondayOf, sameDateAYearBefore, type Day } from "./days";
import { db } from "./db";
import { COLOURS, DRAWN_ICONS, isColour, isIcon, type Colour, type Icon } from "./habit-looks";
import { streaksOf, type Streaks } from "./streaks";

// The Habit rules (architecture notes): what the page sees of an account's habits, the creation of a habit, and every
// write of a day. They take "today" from the Clock (AD-5). Every habit is tracked as yes or no, and is due every day.

const SHOWN_DAYS = 7;
/** The week bars of the list of today's habits, one per week, weeks starting on Monday (rule 2). */
const SHOWN_WEEKS = 13;
/** The days of one page of the history view, which steps by as many (rule 4). */
const HISTORY_PAGE_DAYS = 90;
const NAME_MAX_CHARACTERS = 50;

type HabitLook = { id: string; name: string; colour: Colour; icon: Icon };

/**
 * One habit as the page shows it: its last SHOWN_DAYS days, oldest first and ending today; its last SHOWN_WEEKS
 * weeks, oldest first and ending with the week of today, each with the number of its days done so far (0 to 7); and its
 * current and best streak, counted from every day stored.
 */
export type HabitDays = HabitLook & {
  days: { date: Day; done: boolean }[];
  weeks: { start: Day; done: number }[];
  streak: Streaks;
};

/**
 * What the page shows: who is signed in (null for the tracer's fixed user), today in the account's time zone, and the
 * account's habits in the order of its list of today's habits, the habit created last first.
 */
export type TodayView = { email: string | null; today: Day; timeZone: string; habits: HabitDays[] };

/**
 * The days that can be changed: from one year before today to today (spec.md, rule 4). Every day of the history view is
 * one of them.
 */
function changeableDays(today: Day): { oldest: Day; newest: Day } {
  return { oldest: sameDateAYearBefore(today), newest: today };
}

/** The account's habits in the order of its list of today's habits. */
async function habitsOf(account: Account): Promise<HabitLook[]> {
  const { rows } = await db().query(
    "SELECT id, name, colour, icon FROM habits WHERE account_id = $1 ORDER BY position", [account.id]);
  return rows;
}

/** The days each habit of the account is done from `first` to `last`, or up to `last` when `first` is null. */
async function doneDays(
  account: Account, first: Day | null, last: Day,
): Promise<(habitId: string) => ReadonlySet<Day>> {
  const { rows } = await db().query(
    `SELECT r.habit_id, to_char(r.day, 'YYYY-MM-DD') AS day
       FROM day_records r JOIN habits h ON h.id = r.habit_id
      WHERE h.account_id = $1 AND ($2::date IS NULL OR r.day >= $2) AND r.day <= $3`,
    [account.id, first, last]);
  const done = new Map<string, Set<Day>>();
  for (const row of rows) {
    if (!done.has(row.habit_id)) done.set(row.habit_id, new Set());
    done.get(row.habit_id)!.add(row.day);
  }
  return (habitId) => done.get(habitId) ?? new Set();
}

/** The days from `first` to `last`, oldest first. */
function daysFrom(first: Day, last: Day): Day[] {
  const days = [];
  for (let day = first; day <= last; day = addDays(day, 1)) days.push(day);
  return days;
}

export async function todayView(account: Account): Promise<TodayView> {
  const last = today(account.timeZone);
  const firstDay = addDays(last, 1 - SHOWN_DAYS);
  const firstWeek = addDays(mondayOf(last), -7 * (SHOWN_WEEKS - 1));
  const habits = await habitsOf(account);
  // Every day stored, not only those shown: the best streak may lie further back than the week bars.
  const doneOf = await doneDays(account, null, last);
  const days = daysFrom(firstDay, last);
  const weeks = Array.from({ length: SHOWN_WEEKS }, (_, i) => addDays(firstWeek, 7 * i));
  return {
    email: account.email,
    today: last,
    timeZone: account.timeZone,
    habits: habits.map((habit) => {
      const done = doneOf(habit.id);
      return {
        ...habit,
        days: days.map((date) => ({ date, done: done.has(date) })),
        weeks: weeks.map((start) => ({
          start,
          done: daysFrom(start, addDays(start, 6)).filter((date) => done.has(date)).length,
        })),
        streak: streaksOf(done, last),
      };
    }),
  };
}

/**
 * One page of the history view (use case 3; rule 4): today in the account's time zone; the days shown, `first` to
 * `last`; every habit, in the order of the list of today's habits, with each of those days, oldest first; and where
 * to step: `earlier` and `later` are the `end` to ask for the page before and after, or null when this page reaches
 * one year before today, or today. A day before a habit was created is a day not done (spec.md, "Build step 3, slice
 * 2", point 4).
 */
export type HistoryView = {
  today: Day;
  first: Day;
  last: Day;
  earlier: Day | null;
  later: Day | null;
  habits: (HabitLook & { days: { date: Day; done: boolean }[] })[];
};

/**
 * The page of the history view whose last day is `end`, today when not given: up to HISTORY_PAGE_DAYS days, and never
 * a day older than one year before today or later than today, so an `end` outside those days gives the page of the
 * nearest day that is in them. Pages ending today, 90 days before it, 180 days before it, and so on, step by 90 days;
 * the earliest of them is shorter, as it stops at one year before today.
 */
export async function historyView(account: Account, end?: Day): Promise<HistoryView> {
  const now = today(account.timeZone);
  const { oldest, newest } = changeableDays(now);
  const last = end === undefined || end > newest ? newest : end < oldest ? oldest : end;
  const fullFirst = addDays(last, 1 - HISTORY_PAGE_DAYS);
  const first = fullFirst < oldest ? oldest : fullFirst;
  const laterEnd = addDays(last, HISTORY_PAGE_DAYS);
  const habits = await habitsOf(account);
  const doneOf = await doneDays(account, first, last);
  const days = daysFrom(first, last);
  return {
    today: now,
    first,
    last,
    earlier: first > oldest ? addDays(first, -1) : null,
    later: last < newest ? (laterEnd > newest ? newest : laterEnd) : null,
    habits: habits.map((habit) => {
      const done = doneOf(habit.id);
      return { ...habit, days: days.map((date) => ({ date, done: done.has(date) })) };
    }),
  };
}

/** A habit as a user asks for it, checked: a name of 1 to NAME_MAX_CHARACTERS, and a colour and an icon of ours. */
export type NewHabit = { name: string; colour: Colour; icon: Icon };

/**
 * Checks what a request asks a new habit to be (use case 1). The name is trimmed, and its characters are counted as
 * Unicode code points, as the database's check on the name counts them. Gives the habit, or why it is refused.
 */
export function newHabitFrom(body: Record<string, unknown> | undefined): NewHabit | { refused: string } {
  const { name: asked, colour, icon } = body ?? {};
  const name = typeof asked === "string" ? asked.trim() : "";
  if (name === "") return { refused: "a name is required" };
  if ([...name].length > NAME_MAX_CHARACTERS) return { refused: `a name has up to ${NAME_MAX_CHARACTERS} characters` };
  if (!isColour(colour)) return { refused: `the colour is one of ${COLOURS.join(", ")}` };
  if (!isIcon(icon)) return { refused: `the icon is one of ${Object.keys(DRAWN_ICONS).join(", ")}, or one emoji` };
  return { name, colour, icon };
}

/**
 * Creates a habit for the account, first in its list of today's habits (use case 1). Two habits may have the same name.
 * The account's row is locked while the habit takes its place, so two creations at once take two places.
 */
export async function createHabit(account: Account, habit: NewHabit): Promise<void> {
  const client = await db().connect();
  try {
    await client.query("BEGIN");
    await client.query("SELECT 1 FROM accounts WHERE id = $1 FOR UPDATE", [account.id]);
    await client.query(
      `INSERT INTO habits (account_id, name, colour, icon, position)
       SELECT $1, $2, $3, $4, COALESCE(MIN(position), 1) - 1 FROM habits WHERE account_id = $1`,
      [account.id, habit.name, habit.colour, habit.icon]);
    await client.query("COMMIT");
  } catch (error) {
    await client.query("ROLLBACK");
    throw error;
  } finally {
    client.release();
  }
}

export type DayChange = { ok: true } | { ok: false; reason: "no-such-habit" | "out-of-reach" | "no-longer-today" };

/**
 * Marks a habit done or not done on a day, through the one write of a day's record (AD-6): done stores amount 1,
 * creating the record or keeping the one there, so a tab that is behind never undoes a check-in (rule 5); not done
 * removes it. Any day from one year before today to today can change, days before the habit was created included, and
 * no other (rule 4): "out-of-reach". With `forToday`, a tap on the list of today's habits for the day it showed as
 * today, only that day can change, and once it has ended nothing is stored: "no-longer-today".
 */
export async function setDone(
  account: Account, habitId: string, date: Day, done: boolean, { forToday = false } = {},
): Promise<DayChange> {
  const now = today(account.timeZone);
  const { oldest, newest } = changeableDays(now);
  if (date < oldest || date > newest) return { ok: false, reason: "out-of-reach" };
  if (forToday && date !== now) return { ok: false, reason: "no-longer-today" };
  const owned = await db().query("SELECT 1 FROM habits WHERE id = $1 AND account_id = $2", [habitId, account.id]);
  if (owned.rowCount === 0) return { ok: false, reason: "no-such-habit" };
  if (done) {
    await db().query(
      `INSERT INTO day_records (habit_id, day, amount) VALUES ($1, $2, 1)
       ON CONFLICT (habit_id, day) DO UPDATE SET amount = EXCLUDED.amount`,
      [habitId, date]);
  } else {
    await db().query("DELETE FROM day_records WHERE habit_id = $1 AND day = $2", [habitId, date]);
  }
  return { ok: true };
}

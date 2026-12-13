import type { Account } from "./account";
import { today } from "./clock";
import { addDays, mondayOf, sameDateAYearBefore, type Day } from "./days";
import { db, transaction } from "./db";
import { COLOURS, DRAWN_ICONS, isColour, isIcon, type Colour, type Icon } from "./habit-looks";
import { streaksOf, type Streaks } from "./streaks";

// The Habit rules (architecture notes): what the page sees of an account's habits; creating, editing, archiving,
// restoring, deleting and ordering a habit; and every write of a day. They take "today" from the Clock (AD-5). Every
// habit is tracked as yes or no. An archived habit is in the list of archived habits only, not in the list of today's
// habits nor in the history view, and it keeps its days and its position, so that restoring it puts it back in its place
// (use case 6; spec.md, "Build step 3, slice 4").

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
 * account's habits that are not archived, in the order of its list of today's habits.
 */
export type TodayView = { email: string | null; today: Day; timeZone: string; habits: HabitDays[] };

/**
 * The days that can be changed: from one year before today to today (spec.md, rule 4). Every day of the history view is
 * one of them.
 */
function changeableDays(today: Day): { oldest: Day; newest: Day } {
  return { oldest: sameDateAYearBefore(today), newest: today };
}

/** The account's habits that are not archived, or with `archived` those that are, in the order of its list. */
async function habitsOf(account: Account, { archived = false } = {}): Promise<HabitLook[]> {
  const { rows } = await db().query(
    "SELECT id, name, colour, icon FROM habits WHERE account_id = $1 AND archived = $2 ORDER BY position",
    [account.id, archived]);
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
 * `last`; every habit that is not archived, in the order of the list of today's habits, with each of those days, oldest
 * first; and where to step: `earlier` and `later` are the `end` to ask for the page before and after, or null when this
 * page reaches one year before today, or today. A day before a habit was created is a day not done (spec.md, "Build
 * step 3, slice 2", point 4).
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

/**
 * A habit's name, colour and icon as a user asks for them, checked: a name of 1 to NAME_MAX_CHARACTERS, and a colour and
 * an icon of ours.
 */
export type HabitChoices = { name: string; colour: Colour; icon: Icon };

/**
 * Checks the name, colour and icon a request asks a habit to have, when it is created (use case 1) and when it is
 * edited (use case 6), by the same rules. The name is trimmed, and its characters are counted as Unicode code points, as
 * the database's check on the name counts them. Gives the choices, or why they are refused.
 */
export function habitChoicesFrom(body: Record<string, unknown> | undefined): HabitChoices | { refused: string } {
  const { name: asked, colour, icon } = body ?? {};
  const name = typeof asked === "string" ? asked.trim() : "";
  if (name === "") return { refused: "a name is required" };
  if ([...name].length > NAME_MAX_CHARACTERS) return { refused: `a name has up to ${NAME_MAX_CHARACTERS} characters` };
  if (!isColour(colour)) return { refused: `the colour is one of ${COLOURS.join(", ")}` };
  if (!isIcon(icon)) return { refused: `the icon is one of ${Object.keys(DRAWN_ICONS).join(", ")}, or one emoji` };
  return { name, colour, icon };
}

const EDITABLE = ["name", "colour", "icon"];

/**
 * Checks what a request asks an edit of a habit to change: its name, colour and icon, all three, and nothing else. The
 * tracking mode is fixed when the habit is created (rule 5c), so a request that names anything more is refused whole.
 */
export function editFrom(body: Record<string, unknown> | undefined): HabitChoices | { refused: string } {
  if (Object.keys(body ?? {}).some((key) => !EDITABLE.includes(key))) {
    return { refused: "only a habit's name, colour and icon can be changed" };
  }
  return habitChoicesFrom(body);
}

/**
 * Creates a habit for the account, first in its list of today's habits (use case 1), archived habits counted, so a new
 * habit also comes before any habit restored later. Two habits may have the same name. The account's row is locked while
 * the habit takes its place, so two creations at once take two places.
 */
export async function createHabit(account: Account, habit: HabitChoices): Promise<void> {
  await transaction(async (client) => {
    await client.query("SELECT 1 FROM accounts WHERE id = $1 FOR UPDATE", [account.id]);
    await client.query(
      `INSERT INTO habits (account_id, name, colour, icon, position)
       SELECT $1, $2, $3, $4, COALESCE(MIN(position), 1) - 1 FROM habits WHERE account_id = $1`,
      [account.id, habit.name, habit.colour, habit.icon]);
  });
}

/** A habit's id is a UUID; anything else names no habit. */
export function isHabitId(text: string): boolean {
  return /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(text);
}

/**
 * Why a change to one habit was refused: the account has no such habit (or it was deleted); the habit is archived, so it
 * cannot be checked in or edited until it is restored (spec.md, "Build step 3, slice 4", point 5); or it is not
 * archived, so it cannot be deleted (rule 14).
 */
export type HabitRefusal = "no-such-habit" | "archived" | "not-archived";
export type HabitChange = { ok: true } | { ok: false; reason: HabitRefusal };

/** Whether the account's habit is archived, or null when the account has no such habit. */
async function isArchived(account: Account, habitId: string): Promise<boolean | null> {
  const { rows } = await db().query(
    "SELECT archived FROM habits WHERE id = $1 AND account_id = $2", [habitId, account.id]);
  return rows.length === 0 ? null : rows[0].archived;
}

/** The refusal of a change that only a habit archived, or only one not archived, may take. */
async function refusalOf(account: Account, habitId: string): Promise<HabitChange> {
  const archived = await isArchived(account, habitId);
  if (archived === null) return { ok: false, reason: "no-such-habit" };
  return { ok: false, reason: archived ? "archived" : "not-archived" };
}

/** Gives a habit that is not archived the name, colour and icon asked; it keeps its place and its days (use case 6). */
export async function editHabit(account: Account, habitId: string, choices: HabitChoices): Promise<HabitChange> {
  const { rowCount } = await db().query(
    "UPDATE habits SET name = $3, colour = $4, icon = $5 WHERE id = $1 AND account_id = $2 AND NOT archived",
    [habitId, account.id, choices.name, choices.colour, choices.icon]);
  return rowCount === 1 ? { ok: true } : refusalOf(account, habitId);
}

/**
 * Archives a habit, or restores it with `archived` false; either is done once, and asked again changes nothing more. The
 * habit keeps its days and its position, so restored it is back where it was among the habits around it.
 */
export async function setArchived(account: Account, habitId: string, archived: boolean): Promise<HabitChange> {
  const { rowCount } = await db().query(
    "UPDATE habits SET archived = $3 WHERE id = $1 AND account_id = $2", [habitId, account.id, archived]);
  return rowCount === 1 ? { ok: true } : { ok: false, reason: "no-such-habit" };
}

/**
 * Deletes an archived habit with all its days, for good (rule 14): the database removes its day records with it. A
 * habit that is not archived is refused, whatever the request asked.
 */
export async function deleteHabit(account: Account, habitId: string): Promise<HabitChange> {
  const { rowCount } = await db().query(
    "DELETE FROM habits WHERE id = $1 AND account_id = $2 AND archived", [habitId, account.id]);
  return rowCount === 1 ? { ok: true } : refusalOf(account, habitId);
}

/** The list of archived habits, in the order they had in the list of today's habits. */
export type ArchivedView = { habits: HabitLook[] };

export async function archivedView(account: Account): Promise<ArchivedView> {
  return { habits: await habitsOf(account, { archived: true }) };
}

/**
 * Puts the list of today's habits in the order of `habitIds`, which must name each habit of that list once, archived
 * habits not included: otherwise the list has changed since the page showed it, as after a habit was created in another
 * tab, and nothing changes ("list-changed"). The habits take the positions they held between them, so an archived
 * habit keeps its place among them.
 */
export async function reorderHabits(
  account: Account, habitIds: string[],
): Promise<{ ok: true } | { ok: false; reason: "list-changed" }> {
  return transaction(async (client) => {
    await client.query("SELECT 1 FROM accounts WHERE id = $1 FOR UPDATE", [account.id]);
    const { rows } = await client.query(
      "SELECT id, position FROM habits WHERE account_id = $1 AND NOT archived ORDER BY position", [account.id]);
    const listed = new Set<string>(rows.map((row) => row.id));
    const asked = new Set(habitIds);
    if (asked.size !== habitIds.length || asked.size !== listed.size || !habitIds.every((id) => listed.has(id))) {
      return { ok: false, reason: "list-changed" };
    }
    await client.query(
      `UPDATE habits h SET position = asked.position
         FROM unnest($2::uuid[], $3::int[]) AS asked (id, position)
        WHERE h.id = asked.id AND h.account_id = $1`,
      [account.id, habitIds, rows.map((row) => row.position)]);
    return { ok: true };
  });
}

export type DayChange =
  | { ok: true }
  | { ok: false; reason: "no-such-habit" | "archived" | "out-of-reach" | "no-longer-today" };

/**
 * Marks a habit done or not done on a day, through the one write of a day's record (AD-6): done stores amount 1,
 * creating the record or keeping the one there, so a tab that is behind never undoes a check-in (rule 5); not done
 * removes it. Any day from one year before today to today can change, days before the habit was created included, and
 * no other (rule 4): "out-of-reach". With `forToday`, a tap on the list of today's habits for the day it showed as
 * today, only that day can change, and once it has ended nothing is stored: "no-longer-today". An archived habit's
 * days cannot change until it is restored: "archived".
 */
export async function setDone(
  account: Account, habitId: string, date: Day, done: boolean, { forToday = false } = {},
): Promise<DayChange> {
  const now = today(account.timeZone);
  const { oldest, newest } = changeableDays(now);
  if (date < oldest || date > newest) return { ok: false, reason: "out-of-reach" };
  if (forToday && date !== now) return { ok: false, reason: "no-longer-today" };
  const archived = await isArchived(account, habitId);
  if (archived === null) return { ok: false, reason: "no-such-habit" };
  if (archived) return { ok: false, reason: "archived" };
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

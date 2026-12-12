import type { Account } from "./account";
import { today } from "./clock";
import { addDays, mondayOf, type Day } from "./days";
import { db } from "./db";
import { COLOURS, DRAWN_ICONS, isColour, isIcon, type Colour, type Icon } from "./habit-looks";

// The Habit rules (architecture notes): what the page and a later iOS app see of an account's habits, the creation of a
// habit, and every write of a day. They take "today" from the Clock (AD-5). Every habit is tracked as yes or no so far.

const SHOWN_DAYS = 7;
/** The week bars of the list of today's habits: one per week of the last 13, weeks starting on Monday (rule 2). */
const SHOWN_WEEKS = 13;
const NAME_MAX_CHARACTERS = 50;

/**
 * One habit as the page shows it: its last SHOWN_DAYS days, oldest first and ending today, and its last SHOWN_WEEKS
 * weeks, oldest first and ending with the week of today, each with the number of its days done so far (0 to 7).
 */
export type HabitDays = {
  id: string;
  name: string;
  colour: Colour;
  icon: Icon;
  days: { date: Day; done: boolean }[];
  weeks: { start: Day; done: number }[];
};

/**
 * What the page shows: who is signed in (null for the tracer's fixed user), today in the account's time zone, and the
 * account's habits in the order of its list of today's habits, the habit created last first.
 */
export type TodayView = { email: string | null; today: Day; timeZone: string; habits: HabitDays[] };

export async function todayView(account: Account): Promise<TodayView> {
  const last = today(account.timeZone);
  const firstDay = addDays(last, 1 - SHOWN_DAYS);
  const firstWeek = addDays(mondayOf(last), -7 * (SHOWN_WEEKS - 1));
  const habits = await db().query(
    "SELECT id, name, colour, icon FROM habits WHERE account_id = $1 ORDER BY position", [account.id]);
  const records = await db().query(
    `SELECT r.habit_id, to_char(r.day, 'YYYY-MM-DD') AS day
       FROM day_records r JOIN habits h ON h.id = r.habit_id
      WHERE h.account_id = $1 AND r.day BETWEEN $2 AND $3`,
    [account.id, firstWeek, last]);
  const done = new Set(records.rows.map((row) => `${row.habit_id} ${row.day}`));
  const days = Array.from({ length: SHOWN_DAYS }, (_, i) => addDays(firstDay, i));
  const weeks = Array.from({ length: SHOWN_WEEKS }, (_, i) => addDays(firstWeek, 7 * i));
  return {
    email: account.email,
    today: last,
    timeZone: account.timeZone,
    habits: habits.rows.map((habit) => {
      const isDone = (date: Day) => done.has(`${habit.id} ${date}`);
      return {
        id: habit.id,
        name: habit.name,
        colour: habit.colour,
        icon: habit.icon,
        days: days.map((date) => ({ date, done: isDone(date) })),
        weeks: weeks.map((start) => ({
          start,
          done: Array.from({ length: 7 }, (_, i) => addDays(start, i)).filter(isDone).length,
        })),
      };
    }),
  };
}

/** A habit as a user asks for it, checked: a name of 1 to 50 characters, and a colour and an icon of ours. */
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

export type DayChange = { ok: true } | { ok: false; reason: "no-such-habit" | "not-today" };

/**
 * Marks a habit done or not done on a day, through the one write of a day's record (AD-6): done stores amount 1,
 * creating the record or keeping the one there, so a tab that is behind never undoes a check-in (rule 5); not done
 * removes it. Only today can change in the tracer; other days come with the past-days slice (rule 4).
 */
export async function setDone(account: Account, habitId: string, date: Day, done: boolean): Promise<DayChange> {
  if (date !== today(account.timeZone)) return { ok: false, reason: "not-today" };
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

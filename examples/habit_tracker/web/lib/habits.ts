import type { Account } from "./account";
import { today } from "./clock";
import { addDays, type Day } from "./days";
import { db } from "./db";

// The Habit rules (architecture notes): what the page and a later iOS app see of an account's habits, and every write
// of a day. They take "today" from the Clock (AD-5). In the tracer every habit is tracked as yes or no.

const SHOWN_DAYS = 7;

export type HabitDays = { id: string; name: string; days: { date: Day; done: boolean }[] };

/**
 * What the page shows: who is signed in (null for the tracer's fixed user), today in the account's time zone, and each
 * habit with its last SHOWN_DAYS days, oldest first.
 */
export type TodayView = { email: string | null; today: Day; timeZone: string; habits: HabitDays[] };

export async function todayView(account: Account): Promise<TodayView> {
  const last = today(account.timeZone);
  const first = addDays(last, 1 - SHOWN_DAYS);
  const habits = await db().query("SELECT id, name FROM habits WHERE account_id = $1 ORDER BY id", [account.id]);
  const records = await db().query(
    `SELECT r.habit_id, to_char(r.day, 'YYYY-MM-DD') AS day
       FROM day_records r JOIN habits h ON h.id = r.habit_id
      WHERE h.account_id = $1 AND r.day BETWEEN $2 AND $3`,
    [account.id, first, last]);
  const done = new Set(records.rows.map((row) => `${row.habit_id} ${row.day}`));
  const days = Array.from({ length: SHOWN_DAYS }, (_, i) => addDays(first, i));
  return {
    email: account.email,
    today: last,
    timeZone: account.timeZone,
    habits: habits.rows.map((habit) => ({
      id: habit.id,
      name: habit.name,
      days: days.map((date) => ({ date, done: done.has(`${habit.id} ${date}`) })),
    })),
  };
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

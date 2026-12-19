import type { Pool, PoolClient } from "pg";
import type { Account } from "./account";
import { accountVersion } from "./account-version";
import { now, today } from "./clock";
import { addDays, mondayOf, sameDateAYearBefore, type Day } from "./days";
import { db, transaction } from "./db";
import {
  CATEGORY_NAME_MAX_CHARACTERS, READY_MADE_CATEGORIES, habitsIn, nameKey, readyMadeNamed, type Category,
} from "./categories";
import { FREE_ACTIVE_HABITS, type AccountVersion } from "./full-version";
import { COLOURS, DRAWN_ICONS, isColour, isIcon, type Colour, type Icon } from "./habit-looks";
import { streaksOf, type Streaks } from "./streaks";

// The Habit rules (architecture notes): what the page sees of an account's habits; creating, editing, archiving,
// restoring, deleting and ordering a habit; and every write of a day. They take "today" from the Clock (AD-5). Every
// habit is tracked as yes or no. An archived habit is in the list of archived habits only, not in the list of today's
// habits nor in the history view (use case 6; spec.md, "Build step 3, slice 4"). A habit is in any number of categories,
// ready-made or the account's own (use case 13; spec.md, "Build step 3, slice 5"); an archived habit keeps them.
//
// The free limit (rule 8): creating or restoring a habit is refused while the account has FREE_ACTIVE_HABITS active
// habits or more, unless it has the full version (lib/account-version.ts).
//
// Read-only habits (rule 7): an account that has more active habits than that without the full version, because its
// payment ended or because it had them before the limit existed, keeps FREE_ACTIVE_HABITS of them working. The others
// are shown as any habit is, and can be moved in the list and archived, but not checked in, on any day, nor edited. Which
// they are is told anew each time (readOnlyHabits), so paying, or archiving one that works, needs no further step.

const SHOWN_DAYS = 7;
/** The week bars of the list of today's habits, one per week, weeks starting on Monday (rule 2). */
const SHOWN_WEEKS = 13;
/** The days of one page of the history view, which steps by as many (rule 4). */
const HISTORY_PAGE_DAYS = 90;
const NAME_MAX_CHARACTERS = 50;

export type HabitLook = { id: string; name: string; colour: Colour; icon: Icon };

/** Whether a habit that is not archived is read-only (rule 7). */
type Readable = { readOnly: boolean };

/**
 * One habit as the page shows it: its last SHOWN_DAYS days, oldest first and ending today; its last SHOWN_WEEKS
 * weeks, oldest first and ending with the week of today, each with the number of its days done so far (0 to 7); and its
 * current and best streak, counted from every day stored; and the names of the categories it is in, in the order of the
 * account's categories.
 */
export type HabitDays = HabitLook & Readable & {
  days: { date: Day; done: boolean }[];
  weeks: { start: Day; done: number }[];
  streak: Streaks;
  categories: string[];
};

/**
 * What the page shows: who is signed in (null for the tracer's fixed user), today in the account's time zone, the
 * account's habits that are not archived, in the order of its list of today's habits, every category a habit can
 * be put in: the twelve ready-made ones in their order, then the account's own by name; and `readOnlyWarning`, whether
 * to warn the user that habits are read-only and offer to pay or to choose which keep working: until they have chosen,
 * and not while their payment is being confirmed.
 */
export type TodayView = {
  email: string | null;
  today: Day;
  timeZone: string;
  habits: HabitDays[];
  categories: Category[];
  readOnlyWarning: boolean;
};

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

/**
 * Which of the account's habits are read-only, by their ids: none on the full version; otherwise every active habit but
 * FREE_ACTIVE_HABITS, kept in the order of those the user chose first, then the oldest by their order of creation. Also
 * the account's version, and the habits the user chose, or null when they have not. Sure only while lockHabitList's
 * lock is held.
 */
async function readOnlyHabits(client: Pool | PoolClient, account: Account): Promise<{
  ids: ReadonlySet<string>;
  version: AccountVersion;
  chosen: string[] | null;
}> {
  const version = await accountVersion(account.id, client);
  const { rows: [{ chosen }] } = await client.query(
    "SELECT chosen_habits AS chosen FROM accounts WHERE id = $1", [account.id]);
  if (version === "full") return { ids: new Set(), version, chosen };
  const { rows } = await client.query(
    `SELECT id FROM habits WHERE account_id = $1 AND NOT archived
      ORDER BY id = ANY(COALESCE($2::uuid[], '{}')) DESC, creation_order OFFSET $3`,
    [account.id, chosen, FREE_ACTIVE_HABITS]);
  return { ids: new Set(rows.map((row) => row.id)), version, chosen };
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

/** Every category a habit of the account can be put in, in the order TodayView gives. */
async function categoriesOf(account: Account): Promise<Category[]> {
  const { rows } = await db().query(
    "SELECT name FROM categories WHERE account_id = $1 ORDER BY name_key, name", [account.id]);
  return [
    ...READY_MADE_CATEGORIES.map((name) => ({ name, readyMade: true })),
    ...rows.map((row) => ({ name: row.name as string, readyMade: false })),
  ];
}

/** The names of the categories each habit of the account is in, in the order of `categories`. */
async function categoriesOfHabits(account: Account, categories: Category[]): Promise<(habitId: string) => string[]> {
  const { rows } = await db().query(
    `SELECT hc.habit_id, COALESCE(hc.ready_made, c.name) AS name
       FROM habit_categories hc JOIN habits h ON h.id = hc.habit_id LEFT JOIN categories c ON c.id = hc.category_id
      WHERE h.account_id = $1`,
    [account.id]);
  const place = new Map(categories.map((category, index) => [category.name, index]));
  const inCategories = new Map<string, string[]>();
  for (const row of rows) {
    if (!inCategories.has(row.habit_id)) inCategories.set(row.habit_id, []);
    inCategories.get(row.habit_id)!.push(row.name);
  }
  for (const names of inCategories.values()) names.sort((a, b) => place.get(a)! - place.get(b)!);
  return (habitId) => inCategories.get(habitId) ?? [];
}

export async function todayView(account: Account): Promise<TodayView> {
  const last = today(account.timeZone);
  const firstDay = addDays(last, 1 - SHOWN_DAYS);
  const firstWeek = addDays(mondayOf(last), -7 * (SHOWN_WEEKS - 1));
  const habits = await habitsOf(account);
  const readOnly = await readOnlyHabits(db(), account);
  // Every day stored, not only those shown: the best streak may lie further back than the week bars.
  const doneOf = await doneDays(account, null, last);
  const categories = await categoriesOf(account);
  const categoriesOfHabit = await categoriesOfHabits(account, categories);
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
        readOnly: readOnly.ids.has(habit.id),
        days: days.map((date) => ({ date, done: done.has(date) })),
        weeks: weeks.map((start) => ({
          start,
          done: daysFrom(start, addDays(start, 6)).filter((date) => done.has(date)).length,
        })),
        streak: streaksOf(done, last),
        categories: categoriesOfHabit(habit.id),
      };
    }),
    categories,
    readOnlyWarning: readOnly.ids.size > 0 && readOnly.version === "free" && readOnly.chosen === null,
  };
}

/**
 * The TodayView with only the habits in the category named `category`, in any case (use case 13; spec.md, "Build step
 * 3, slice 5", point 2), or null when the account has no category of that name.
 */
export async function todayViewIn(account: Account, category: string): Promise<TodayView | null> {
  const view = await todayView(account);
  const chosen = view.categories.find((each) => nameKey(each.name) === nameKey(category.trim()));
  return chosen ? { ...view, habits: habitsIn(view.habits, chosen.name) } : null;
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
  habits: (HabitLook & Readable & { days: { date: Day; done: boolean }[] })[];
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
  const readOnly = await readOnlyHabits(db(), account);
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
      return {
        ...habit, readOnly: readOnly.ids.has(habit.id), days: days.map((date) => ({ date, done: done.has(date) })),
      };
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
 * Checks a request's list of category names: a list of strings, each trimmed. It does not check that each names a
 * category of the account's; the caller still resolves the names, as categoryRefs does.
 */
export function categoryNamesFrom(value: unknown): string[] | { refused: string } {
  if (!Array.isArray(value) || !value.every((name) => typeof name === "string")) {
    return { refused: "categories is a list of category names" };
  }
  return value.map((name) => name.trim());
}

/** A habit as a request asks to create it: its name, colour and icon, and the names of its categories, maybe none. */
export type NewHabit = HabitChoices & { categories: string[] };

/** Checks a request to create a habit: its choices by habitChoicesFrom, and `categories`, which may be left out. */
export function newHabitFrom(body: Record<string, unknown> | undefined): NewHabit | { refused: string } {
  const choices = habitChoicesFrom(body);
  if ("refused" in choices) return choices;
  const categories = body?.categories === undefined ? [] : categoryNamesFrom(body.categories);
  if ("refused" in categories) return categories;
  return { ...choices, categories };
}

/**
 * A category as a habit_categories row names it: a ready-made one by its name, or one of the account's own by its id.
 */
type CategoryRef = { readyMade: string | null; categoryId: string | null };

/**
 * The categories `names` mean for the account, each once however often or in whatever case it is named, or the first
 * name that means none of them. Another account's category is none of them (AD-7).
 */
async function categoryRefs(
  client: PoolClient, account: Account, names: string[],
): Promise<CategoryRef[] | { refused: string }> {
  const { rows } = await client.query(
    "SELECT id, name_key FROM categories WHERE account_id = $1 AND name_key = ANY($2::text[])",
    [account.id, names.map(nameKey)]);
  const ownByKey = new Map<string, string>(rows.map((row) => [row.name_key, row.id]));
  const refs = new Map<string, CategoryRef>();
  for (const name of names) {
    const readyMade = readyMadeNamed(name);
    const categoryId = ownByKey.get(nameKey(name));
    if (readyMade) refs.set(readyMade, { readyMade, categoryId: null });
    else if (categoryId) refs.set(categoryId, { readyMade: null, categoryId });
    else return { refused: `no such category: ${name}` };
  }
  return [...refs.values()];
}

async function putInCategories(client: PoolClient, habitId: string, refs: CategoryRef[]): Promise<void> {
  await client.query(
    `INSERT INTO habit_categories (habit_id, ready_made, category_id)
     SELECT $1, ref.ready_made, ref.category_id FROM unnest($2::text[], $3::uuid[]) AS ref (ready_made, category_id)`,
    [habitId, refs.map((ref) => ref.readyMade), refs.map((ref) => ref.categoryId)]);
}

/**
 * Locks the account's row until the transaction ends. A change that depends on the account's other habits, on how many
 * are active or on the places they hold, takes this lock first, so two of them at once run one after the other.
 */
async function lockHabitList(client: PoolClient, account: Account): Promise<void> {
  await client.query("SELECT 1 FROM accounts WHERE id = $1 FOR UPDATE", [account.id]);
}

/**
 * Why the account may not have one more active habit (rule 8), or null when it may. Sure only while lockHabitList's lock
 * is held.
 */
async function oneMoreRefused(
  client: PoolClient, account: Account,
): Promise<"free-limit" | "payment-confirming" | null> {
  const { rows } = await client.query(
    "SELECT count(*)::int AS active FROM habits WHERE account_id = $1 AND NOT archived", [account.id]);
  if (rows[0].active < FREE_ACTIVE_HABITS) return null;
  const version = await accountVersion(account.id, client);
  if (version === "full") return null;
  return version === "confirming" ? "payment-confirming" : "free-limit";
}

/**
 * Creates a habit for the account, first in its list of today's habits (use case 1), archived habits counted, so a new
 * habit also comes before any habit restored later, and in the categories it names. Two habits may have the same name.
 * Refused, creating nothing, when the free limit is reached, and for a name that means no category of the account's.
 */
export async function createHabit(account: Account, habit: NewHabit): Promise<HabitChange | NoSuchCategory> {
  return transaction(async (client) => {
    await lockHabitList(client, account);
    const refused = await oneMoreRefused(client, account);
    if (refused) return { ok: false, reason: refused };
    const refs = await categoryRefs(client, account, habit.categories);
    if ("refused" in refs) return { ok: false, reason: "no-such-category", refused: refs.refused };
    const { rows } = await client.query(
      `INSERT INTO habits (account_id, name, colour, icon, position, created_at, creation_order)
       SELECT $1, $2, $3, $4, COALESCE(MIN(position), 1) - 1, $5::timestamptz, COALESCE(MAX(creation_order), 0) + 1
         FROM habits WHERE account_id = $1
       RETURNING id`,
      [account.id, habit.name, habit.colour, habit.icon, now()]);
    await putInCategories(client, rows[0].id, refs);
    return { ok: true };
  });
}

/**
 * Checks the name of a category a request asks to create (spec.md, "Build step 3, slice 5", point 3): required, and of
 * up to CATEGORY_NAME_MAX_CHARACTERS once trimmed, counted as Unicode code points as the database counts them.
 */
export function categoryNameFrom(body: Record<string, unknown> | undefined): string | { refused: string } {
  const asked = body?.name;
  const name = typeof asked === "string" ? asked.trim() : "";
  if (name === "") return { refused: "a category's name is required" };
  if ([...name].length > CATEGORY_NAME_MAX_CHARACTERS) {
    return { refused: `a category's name has up to ${CATEGORY_NAME_MAX_CHARACTERS} characters` };
  }
  return name;
}

/**
 * Creates a category of the account's own named `name`, unless the name, in any case, is one of the twelve ready-made
 * ones or one the account already has: then that category is picked and nothing is created (point 3). Gives the
 * category, as stored, and whether it was created. Safe to run twice at once: the second picks what the first created.
 */
export async function createCategory(
  account: Account, name: string,
): Promise<{ category: Category; created: boolean; categories: Category[] }> {
  const readyMade = readyMadeNamed(name);
  if (readyMade) {
    return { category: { name: readyMade, readyMade: true }, created: false, categories: await categoriesOf(account) };
  }
  const inserted = await db().query(
    `INSERT INTO categories (account_id, name, name_key) VALUES ($1, $2, $3)
     ON CONFLICT (account_id, name_key) DO NOTHING RETURNING name`,
    [account.id, name, nameKey(name)]);
  const { rows } = inserted.rowCount === 1 ? inserted : await db().query(
    "SELECT name FROM categories WHERE account_id = $1 AND name_key = $2", [account.id, nameKey(name)]);
  return {
    category: { name: rows[0].name, readyMade: false },
    created: inserted.rowCount === 1,
    categories: await categoriesOf(account),
  };
}

/**
 * Puts a habit in exactly the categories `names` mean, taking it out of any other. Refused, changing nothing, as
 * changeHabit refuses, and for a name that means no category of the account's.
 */
export async function setCategories(
  account: Account, habitId: string, names: string[],
): Promise<HabitChange | NoSuchCategory> {
  return changeHabit<HabitChange | NoSuchCategory>(account, habitId, async (client) => {
    const refs = await categoryRefs(client, account, names);
    if ("refused" in refs) return { ok: false, reason: "no-such-category", refused: refs.refused };
    await client.query("DELETE FROM habit_categories WHERE habit_id = $1", [habitId]);
    await putInCategories(client, habitId, refs);
    return { ok: true };
  });
}

/** A habit's id is a UUID; anything else names no habit. */
export function isHabitId(text: string): boolean {
  return /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(text);
}

/**
 * Why a change to one habit was refused: the account has no such habit (or it was deleted); the habit is archived, so it
 * cannot be checked in or edited until it is restored (spec.md, "Build step 3, slice 4", point 5); it is not archived,
 * so it cannot be deleted (rule 14); it is read-only, so it cannot be checked in or edited (rule 7); or the change would
 * make one more habit active than the free version allows (rule 8),
 * "payment-confirming" when the account's version is "confirming" (lib/full-version.ts).
 */
export type HabitRefusal =
  "no-such-habit" | "archived" | "not-archived" | "read-only" | "free-limit" | "payment-confirming";
export type HabitChange = { ok: true } | { ok: false; reason: HabitRefusal };
/** A change refused because it names a category the account does not have; `refused` is the message saying which. */
export type NoSuchCategory = { ok: false; reason: "no-such-category"; refused: string };

/**
 * Runs `change`, a check-in or an edit of the account's habit, in a transaction, and gives its answer. Refused, with
 * `change` not run, when the account has no such habit, or the habit is archived or read-only.
 */
async function changeHabit<Answer>(
  account: Account, habitId: string, change: (client: PoolClient) => Promise<Answer>,
): Promise<Answer | { ok: false; reason: "no-such-habit" | "archived" | "read-only" }> {
  return transaction(async (client) => {
    await lockHabitList(client, account);
    const { rows: [habit] } = await client.query(
      "SELECT id, archived FROM habits WHERE id = $1 AND account_id = $2 FOR UPDATE", [habitId, account.id]);
    if (!habit) return { ok: false, reason: "no-such-habit" };
    if (habit.archived) return { ok: false, reason: "archived" };
    // The id as it is stored: the one asked may be written in capitals.
    if ((await readOnlyHabits(client, account)).ids.has(habit.id)) return { ok: false, reason: "read-only" };
    return change(client);
  });
}

/** Gives a habit the name, colour and icon asked; it keeps its place and its days (use case 6). */
export async function editHabit(account: Account, habitId: string, choices: HabitChoices): Promise<HabitChange> {
  return changeHabit<HabitChange>(account, habitId, async (client) => {
    await client.query("UPDATE habits SET name = $2, colour = $3, icon = $4 WHERE id = $1",
      [habitId, choices.name, choices.colour, choices.icon]);
    return { ok: true };
  });
}

/** Archives a habit, which keeps its days and its position. Archiving an archived habit changes nothing. */
export async function archiveHabit(account: Account, habitId: string): Promise<HabitChange> {
  const { rowCount } = await db().query(
    "UPDATE habits SET archived = true WHERE id = $1 AND account_id = $2", [habitId, account.id]);
  return rowCount === 1 ? { ok: true } : { ok: false, reason: "no-such-habit" };
}

/**
 * Restores an archived habit, with its days, where it was among the habits around it. Refused, changing nothing, when
 * the free limit is reached (rule 8). Restoring a habit that is not archived changes nothing and is never refused.
 */
export async function restoreHabit(account: Account, habitId: string): Promise<HabitChange> {
  return transaction(async (client) => {
    await lockHabitList(client, account);
    const { rows } = await client.query(
      "SELECT archived FROM habits WHERE id = $1 AND account_id = $2 FOR UPDATE", [habitId, account.id]);
    if (rows.length === 0) return { ok: false, reason: "no-such-habit" };
    if (!rows[0].archived) return { ok: true };
    const refused = await oneMoreRefused(client, account);
    if (refused) return { ok: false, reason: refused };
    await client.query("UPDATE habits SET archived = false WHERE id = $1", [habitId]);
    return { ok: true };
  });
}

/** The habits a user was shown to choose from, by their ids: those chosen to be active, and the others. */
export type ActiveChoice = { chosen: string[]; others: string[] };

const isIdList = (value: unknown): value is string[] =>
  Array.isArray(value) && value.every((id) => typeof id === "string");

/** Checks a request's choice of active habits: FREE_ACTIVE_HABITS chosen, and no habit named twice. */
export function activeChoiceFrom(body: Record<string, unknown> | undefined): ActiveChoice | { refused: string } {
  const { chosen, others } = body ?? {};
  if (!isIdList(chosen) || !isIdList(others)) {
    return { refused: 'the body must be { "chosen": ["<id>", ...], "others": ["<id>", ...] }' };
  }
  if (new Set([...chosen, ...others]).size !== chosen.length + others.length) {
    return { refused: "each habit is named once" };
  }
  if (chosen.length !== FREE_ACTIVE_HABITS) return { refused: `choose ${FREE_ACTIVE_HABITS} habits` };
  return { chosen, others };
}

/**
 * Makes the habits chosen active and archives the others, all or nothing (rule 8); each keeps its days and its position.
 * Every active habit of the account must be named, and every habit named must be the account's: otherwise the habits
 * have changed since the user was shown them, as after one was created in another tab, and nothing changes
 * ("list-changed"), so that no habit the user was not shown is archived. Refused too for an account that has more than
 * FREE_ACTIVE_HABITS active habits ("too-many-active"): it would archive the habits rule 7 keeps readable, and which of
 * them work is chosen by chooseWorkingHabits.
 */
export async function chooseActiveHabits(
  account: Account, { chosen, others }: ActiveChoice,
): Promise<{ ok: true } | { ok: false; reason: "list-changed" | "too-many-active" }> {
  return transaction(async (client) => {
    await lockHabitList(client, account);
    const { rows } = await client.query(
      "SELECT id, archived FROM habits WHERE account_id = $1 FOR UPDATE", [account.id]);
    const named = [...chosen, ...others];
    const stored = new Set<string>(rows.map((row) => row.id));
    const active: string[] = rows.filter((row) => !row.archived).map((row) => row.id);
    if (!named.every((id) => stored.has(id)) || !active.every((id) => named.includes(id))) {
      return { ok: false, reason: "list-changed" };
    }
    if (active.length > FREE_ACTIVE_HABITS) return { ok: false, reason: "too-many-active" };
    await client.query(
      "UPDATE habits SET archived = NOT (id = ANY($2::uuid[])) WHERE account_id = $1 AND id = ANY($3::uuid[])",
      [account.id, chosen, named]);
    return { ok: true };
  });
}

/** Checks a request's choice of the habits that keep working, by their ids: FREE_ACTIVE_HABITS, none named twice. */
export function workingChoiceFrom(body: Record<string, unknown> | undefined): string[] | { refused: string } {
  const chosen = body?.chosen;
  if (!isIdList(chosen)) return { refused: 'the body must be { "chosen": ["<id>", ...] }' };
  const ids = new Set(chosen.map((id) => id.toLowerCase()));
  if (ids.size !== chosen.length) return { refused: "each habit is named once" };
  if (ids.size !== FREE_ACTIVE_HABITS) return { refused: `choose ${FREE_ACTIVE_HABITS} habits` };
  return [...ids];
}

/**
 * Makes the active habits chosen the ones that keep working, and the others read-only (rule 7). Refused, changing
 * nothing, when one of them is not an active habit of the account's ("list-changed"); when no habit is read-only, so
 * there is nothing to choose ("all-work"); and when the user has chosen others before ("already-chosen"), since the
 * others stay read-only until the user pays or archives some. The same choice sent again is taken.
 */
export async function chooseWorkingHabits(
  account: Account, chosen: string[],
): Promise<{ ok: true } | { ok: false; reason: "list-changed" | "all-work" | "already-chosen" }> {
  return transaction(async (client) => {
    await lockHabitList(client, account);
    const { ids: readOnly, chosen: before } = await readOnlyHabits(client, account);
    if (readOnly.size === 0) return { ok: false, reason: "all-work" };
    const { rows } = await client.query(
      "SELECT id FROM habits WHERE account_id = $1 AND NOT archived", [account.id]);
    const active = new Set<string>(rows.map((row) => row.id));
    if (!chosen.every((id) => active.has(id))) return { ok: false, reason: "list-changed" };
    if (before !== null && !chosen.every((id) => before.includes(id))) return { ok: false, reason: "already-chosen" };
    await client.query("UPDATE accounts SET chosen_habits = $2 WHERE id = $1", [account.id, chosen]);
    return { ok: true };
  });
}

/** Forgets which habits were to keep working, once the account has paid: should that payment end too, the user chooses anew. */
export async function forgetChosenHabits(client: PoolClient, accountId: string): Promise<void> {
  await client.query("UPDATE accounts SET chosen_habits = NULL WHERE id = $1", [accountId]);
}

/** Deletes an archived habit with all its days, for good (rule 14): the database removes its day records with it. */
export async function deleteHabit(account: Account, habitId: string): Promise<HabitChange> {
  const deleted = await db().query(
    "DELETE FROM habits WHERE id = $1 AND account_id = $2 AND archived", [habitId, account.id]);
  if (deleted.rowCount === 1) return { ok: true };
  const found = await db().query("SELECT 1 FROM habits WHERE id = $1 AND account_id = $2", [habitId, account.id]);
  return { ok: false, reason: found.rowCount === 1 ? "not-archived" : "no-such-habit" };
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
    await lockHabitList(client, account);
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
  | { ok: false; reason: "no-such-habit" | "archived" | "read-only" | "out-of-reach" | "no-longer-today" };

/**
 * Marks a habit done or not done on a day, through the one write of a day's record (AD-6): done stores amount 1,
 * creating the record or keeping the one there, so a tab that is behind never undoes a check-in (rule 5); not done
 * removes it. Any day from one year before today to today can change, days before the habit was created included, and
 * no other (rule 4): "out-of-reach". With `forToday`, a tap on the list of today's habits for the day it showed as
 * today, only that day can change, and once it has ended nothing is stored: "no-longer-today". An archived habit's
 * days cannot change until it is restored: "archived"; nor can a read-only habit's: "read-only".
 */
export async function setDone(
  account: Account, habitId: string, date: Day, done: boolean, { forToday = false } = {},
): Promise<DayChange> {
  const now = today(account.timeZone);
  const { oldest, newest } = changeableDays(now);
  if (date < oldest || date > newest) return { ok: false, reason: "out-of-reach" };
  if (forToday && date !== now) return { ok: false, reason: "no-longer-today" };
  return changeHabit<DayChange>(account, habitId, async (client) => {
    if (done) {
      await client.query(
        `INSERT INTO day_records (habit_id, day, amount) VALUES ($1, $2, 1)
         ON CONFLICT (habit_id, day) DO UPDATE SET amount = EXCLUDED.amount`,
        [habitId, date]);
    } else {
      await client.query("DELETE FROM day_records WHERE habit_id = $1 AND day = $2", [habitId, date]);
    }
    return { ok: true };
  });
}

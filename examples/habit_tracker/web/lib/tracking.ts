// How a habit is tracked (spec.md, rules 5 to 5d; "Build step 6"): as yes or no, by count, or by measure, a choice fixed
// when the habit is created; and the numbers each takes as a daily goal and as a day's amount. The server takes only
// these (lib/habits.ts). Like lib/habit-looks.ts, this module imports nothing of the server's, so the page can load it.

export const MODES = ["yes-or-no", "count", "measure"] as const;
export type Mode = (typeof MODES)[number];

/** What a tap on today's button of a count habit does: adds one to the total, or opens the editor to type it. */
export const ON_TAP = ["add-one", "enter-total"] as const;
export type OnTap = (typeof ON_TAP)[number];

export const UNIT_MAX_CHARACTERS = 20;

/**
 * The largest goal or amount taken. spec.md names no largest one; this is ours, far above any habit's, and below where
 * a JavaScript number stops holding two decimals exactly, so no amount is ever stored as another than the one typed.
 */
const LARGEST_NUMBER = 1_000_000_000_000;

/** A habit tracked by an amount: what it takes to call a day done, and what a day's amount is of. */
export type AmountTracking =
  | { mode: "count"; goal: number; onTap: OnTap }
  | { mode: "measure"; goal: number; unit: string };
export type Tracking = { mode: "yes-or-no" } | AmountTracking;

/**
 * One day of a habit as the pages show it. `done` is whether its amount reaches the daily goal (rule 5a). `amount`, 0 for
 * a day with none, is given for a habit tracked by count or by measure, and left out for a yes-or-no habit.
 */
export type ShownDay = { date: string; done: boolean; amount?: number };

/** Whether a day has an amount below its goal (rule 5a). Never for a yes-or-no habit. */
export function isPartlyFilled({ done, amount }: Pick<ShownDay, "done" | "amount">): boolean {
  return !done && amount !== undefined && amount > 0;
}

/** Whether a tap on today's button opens the amount editor (rule 5b); otherwise the tap itself changes the day. */
export function tapOpensEditor(tracking: Tracking): tracking is AmountTracking {
  return tracking.mode === "measure" || (tracking.mode === "count" && tracking.onTap === "enter-total");
}

export type Refused = { refused: string };

/** A plain decimal number, not negative, with up to two decimals: "8", "0.5", ".5", "5.25"; not "1e3" or "5.". */
const PLAIN_NUMBER = /^(\d+|\d*\.\d{1,2})$/;

/**
 * The number `value` is, given as a number or as the text a user typed, or `says` as the refusal when it is not a plain
 * decimal number or `takes` does not take it.
 */
function numberFrom(value: unknown, takes: (n: number) => boolean, says: string): number | Refused {
  const text = typeof value === "number" ? String(value) : typeof value === "string" ? value.trim() : "";
  if (!PLAIN_NUMBER.test(text) || !takes(Number(text))) return { refused: says };
  if (Number(text) > LARGEST_NUMBER) return { refused: `a number goes up to ${LARGEST_NUMBER.toLocaleString("en-GB")}` };
  return Number(text);
}

/** Checks a daily goal: a count's is a whole number from 1, a measure's a number above 0 with up to two decimals. */
function goalFrom(mode: AmountTracking["mode"], value: unknown): number | Refused {
  return mode === "count"
    ? numberFrom(value, (n) => Number.isInteger(n) && n >= 1, "a count's daily goal is a whole number, 1 or more")
    : numberFrom(value, (n) => n > 0, "a measure's daily goal is a number above 0, with up to two decimals");
}

/**
 * Checks a day's amount, given as a number or as the text a user typed: a count's is a whole number, a measure's has up
 * to two decimals, and each is 0 or more (rules 5b and 5d). Gives the amount, or a short message saying what is accepted.
 */
export function amountFrom({ mode }: AmountTracking, value: unknown): number | Refused {
  return mode === "count"
    ? numberFrom(value, Number.isInteger, "a total is a whole number, 0 or more")
    : numberFrom(value, () => true, "an amount is a number, 0 or more, with up to two decimals");
}

/**
 * Checks how a request asks a habit to be tracked: `{ mode: "yes-or-no" }`, `{ mode: "count", goal, onTap }` or
 * `{ mode: "measure", goal, unit }`, a goal as goalFrom takes it. The unit is trimmed, and its characters are counted as
 * Unicode code points, as the database counts them.
 */
export function trackingFrom(value: unknown): Tracking | Refused {
  const asked = typeof value === "object" && value !== null ? (value as Record<string, unknown>) : {};
  const mode = MODES.find((each) => each === asked.mode);
  if (mode === undefined) return { refused: `a habit's tracking mode is one of ${MODES.join(", ")}` };
  if (mode === "yes-or-no") return { mode };
  const goal = goalFrom(mode, asked.goal);
  if (typeof goal !== "number") return goal;
  if (mode === "count") {
    const onTap = ON_TAP.find((each) => each === asked.onTap);
    return onTap ? { mode, goal, onTap } : { refused: `a count's "on tap" setting is one of ${ON_TAP.join(", ")}` };
  }
  const unit = typeof asked.unit === "string" ? asked.unit.trim() : "";
  if (unit === "") return { refused: "a measure's unit is required" };
  if ([...unit].length > UNIT_MAX_CHARACTERS) return { refused: `a unit has up to ${UNIT_MAX_CHARACTERS} characters` };
  return { mode, goal, unit };
}

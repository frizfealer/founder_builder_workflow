import { isPartlyFilled, type AmountTracking, type ShownDay } from "../lib/tracking";

// How the pages write an amount of a habit tracked by count or by measure (spec.md, "Build step 6"). The scenarios' step
// code reads these texts as test-handover.md ("Tracking by count and by measure") gives them: a change to the words
// breaks it.

/** An amount as the pages show it: "5" for a count, "5.25 km" for a measure. */
export function amountText(tracking: AmountTracking, amount: number): string {
  return tracking.mode === "measure" ? `${amount} ${tracking.unit}` : String(amount);
}

/**
 * The whole percent of the goal an amount reaches, more than 100 past it, and 100 only once it is reached. Counted in
 * hundredths, which both are whole numbers of, so that an amount equal to its goal is never a hair below it.
 */
export function percentOfGoal({ goal }: AmountTracking, amount: number): number {
  return Math.floor((100 * Math.round(100 * amount)) / Math.round(100 * goal));
}

/** An amount beside its goal: "5 of 8", "5.25 of 10 km". */
export function ofGoalText(tracking: AmountTracking, amount: number): string {
  return `${amount} of ${amountText(tracking, tracking.goal)}`;
}

/** "5 of 8, partly filled", or without the last words for a day done or with nothing. */
export function dayAmountText(tracking: AmountTracking, day: ShownDay): string {
  return `${ofGoalText(tracking, day.amount ?? 0)}${isPartlyFilled(day) ? ", partly filled" : ""}`;
}

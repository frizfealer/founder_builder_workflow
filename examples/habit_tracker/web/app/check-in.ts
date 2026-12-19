import type { TodayView } from "../lib/habits";
import { habitIsReadOnly, Refused, send } from "./client";

// A tap on the list of today's habits (app/page.tsx), apart from the page so that the product's tests can send it as
// the page does (tests/check-in.test.ts).

/** Thrown by a check-in for a day that is no longer today, with today's view to show instead. */
export class DayEnded extends Error {
  constructor(readonly today: TodayView) {
    super("the day the page showed has ended");
  }
}

/** Thrown by a check-in of a habit that has become read-only (rule 7), with today's view to show instead. */
export class NowReadOnly extends Error {
  constructor(readonly today: TodayView) {
    super("the habit is read-only");
  }
}

/**
 * Marks the habit done or not done on `today`, the day the page shows as today, and gives the view after the change.
 * Throws DayEnded, having stored nothing, when that day is no longer today on the server, as on a page left open past
 * midnight: the tap is not carried over to the new today, nor written to the day the page showed. Throws NowReadOnly,
 * having stored nothing either, when the habit is read-only, as on a page left open while the payment lapsed. Throws
 * Refused for any other refusal, such as 409 for a habit archived in another tab.
 */
export async function checkInToday(habitId: string, today: string, done: boolean): Promise<TodayView> {
  try {
    // "forToday" is what makes the server refuse a day that has ended: without it, the same request marks a past day.
    return await send<TodayView>("PUT", `/api/habits/${habitId}/days/${today}`, { done, forToday: true });
  } catch (error) {
    // 409, or 422 after a year. When the day has ended, trying again cannot work, so the caller is given the new today.
    if (error instanceof Refused && (error.status === 409 || error.status === 422)) {
      const now = await send<TodayView>("GET", "/api/today");
      if (now.today !== today) throw new DayEnded(now);
    }
    if (habitIsReadOnly(error)) throw new NowReadOnly(await send<TodayView>("GET", "/api/today"));
    throw error;
  }
}

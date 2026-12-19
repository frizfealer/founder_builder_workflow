import type { TodayView } from "../lib/habits";
import type { AmountTracking, ShownDay } from "../lib/tracking";
import { amountText } from "./amount-text";
import { habitIsReadOnly, Refused, send } from "./client";

// A tap on the list of today's habits (app/page.tsx) and a save of the amount editor (app/amount-editor.tsx), apart from
// the pages so that the product's tests can send a tap as the page does (tests/check-in.test.ts, tests/habit-list.test.ts).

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

/** What a tap on a habit's button asks: a yes-or-no habit done or not done today, or one more of a count. */
export type Tap = { done: boolean } | { addOne: true };

/**
 * Does `tap` to the habit on `today`, the day the page shows as today, and gives the view after the change. Throws
 * DayEnded, having stored nothing, when that day is no longer today on the server, as on a page left open past
 * midnight: the tap is not carried over to the new today, nor written to the day the page showed. Throws NowReadOnly,
 * having stored nothing either, when the habit is read-only, as on a page left open while the payment lapsed. Throws
 * Refused for any other refusal, such as 409 for a habit archived in another tab.
 */
export async function checkInToday(habitId: string, today: string, tap: Tap): Promise<TodayView> {
  try {
    // "forToday" is what makes the server refuse a day that has ended: without it, the same request marks a past day.
    return await send<TodayView>("PUT", `/api/habits/${habitId}/days/${today}`, { ...tap, forToday: true });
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

/** What both pages' views hold of their habits' days. */
type DaysView = { habits: { id: string; days: ShownDay[] }[] };

/**
 * Why an amount sent was not stored, in a short message; `now`, when given, is the amount the server holds, changed since
 * the user was shown it.
 */
export type NotStored = { problem: string; now?: number };

/**
 * What became of an amount sent. `view` is the page's view loaded after it, or null when that failed, or when no load was
 * tried: after an amount the server does not accept, and after a save that failed or got no answer.
 */
export type AmountAnswer<View> =
  | { stored: true; view: View | null }
  | ({ stored: false; view: View | null } & NotStored);

/**
 * Sends `amount`, as it was typed, as the habit's amount on `date`, where the user was shown `was`; `load` loads the
 * page's view again. The server judges the amount, and `was` by the rule of changeDay (lib/habits.ts), so a page that is
 * behind never replaces an amount the user has not seen. Throws Refused when the sign-in has ended.
 */
export async function saveAmount<View extends DaysView>(
  { habitId, tracking, date, amount, was }: {
    habitId: string; tracking: AmountTracking; date: string; amount: string; was: number;
  },
  load: () => Promise<View>,
): Promise<AmountAnswer<View>> {
  const reload = () => load().catch(() => null);
  try {
    await send("PUT", `/api/habits/${habitId}/days/${date}`, { amount, was });
  } catch (error) {
    if (!(error instanceof Refused) || error.status >= 500) {
      return { stored: false, problem: "The amount was not saved. Please try again.", view: null };
    }
    if (error.status === 401) throw error;
    if (error.status === 400) return { stored: false, problem: `Not saved: ${error.reason}.`, view: null };
    const view = await reload();
    if (error.status !== 412) return { stored: false, problem: `Not saved: ${error.reason}.`, view };
    const now = view?.habits.find((habit) => habit.id === habitId)?.days.find((day) => day.date === date)?.amount;
    if (now === undefined) {
      return { stored: false, problem: "Not saved: the amount has changed. Close this and open it again.", view };
    }
    return {
      stored: false, now, view,
      problem: `Not saved: the amount has changed to ${amountText(tracking, now)} since you opened this. `
        + "Save again to replace it.",
    };
  }
  return { stored: true, view: await reload() };
}

"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import type { HistoryView } from "../../lib/habits";
import { editedDay, useAmountEditor } from "../amount-editor";
import { habitIsReadOnly, Refused, send, useMessage } from "../client";
import { HistorySheet } from "../history-sheet";
import { SignInScreen } from "../sign-in";

// The history view (use cases 3 and 4; spec.md, "Build step 3, slice 2"), a page of its own that the link "History" on
// the main screen opens and the link "Today" leaves. It shows only what the server answered and holds no rule: the days
// of a page, how far it steps and which days can be changed come from GET /api/history (rule 4), and a tap on a day
// shows its result only once the server has stored it (rule 12). A tap on a day of a habit tracked by count or by measure
// opens the amount editor for that day (spec.md, "Build step 6", point 1).

/** Thrown by a tap on a day the server no longer lets change, with the page to show instead and what to say of it. */
class NoLongerChanges extends Error {
  constructor(readonly view: HistoryView, readonly told: string) {
    super("the day can no longer be changed");
  }
}

/** The page of the history view ending on `end`, or today. */
function historyEnding(end?: string): Promise<HistoryView> {
  return send<HistoryView>("GET", end === undefined ? "/api/history" : `/api/history?end=${end}`);
}

/** The `end` that asks for the same page again: none for the page ending today, so that it keeps ending today. */
const endOf = (view: HistoryView) => (view.last === view.today ? undefined : view.last);

/** "6 December 2025" for "2025-12-06". */
const dateText = (date: string) =>
  new Intl.DateTimeFormat("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" })
    .format(new Date(`${date}T00:00:00Z`));

export default function HistoryPage() {
  const [view, setView] = useState<HistoryView | null>(null);
  const [signedOut, setSignedOut] = useState(false);
  const [loadFailed, setLoadFailed] = useState(false);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useMessage();

  const amounts = useAmountEditor({
    // Opened only from a page shown, so there is one to load again.
    load: () => historyEnding(endOf(view!)),
    show: setView,
    say: setMessage,
    signedOut: () => {
      setView(null);
      setSignedOut(true);
    },
  });

  useEffect(() => {
    historyEnding().then(setView, (error) => {
      if (error instanceof Refused && error.status === 401) setSignedOut(true);
      else setLoadFailed(true);
    });
  }, []);

  async function show(page: () => Promise<HistoryView>, failure: string) {
    setSaving(true);
    try {
      setView(await page());
      setMessage(null);
    } catch (error) {
      if (error instanceof NoLongerChanges) {
        setView(error.view);
        setMessage(error.told);
      } else if (error instanceof Refused && error.status === 401) {
        setView(null);
        setSignedOut(true);
      } else {
        setMessage(failure);
      }
    } finally {
      setSaving(false);
    }
  }

  if (signedOut) return <SignInScreen />;
  if (loadFailed) return <main><p>The history could not be loaded. Reload the page to try again.</p></main>;
  if (!view) return <main><p>Loading…</p></main>;

  function mark(habitId: string, date: string, done: boolean) {
    const end = endOf(view!);
    show(async () => {
      try {
        await send("PUT", `/api/habits/${habitId}/days/${date}`, { done });
      } catch (error) {
        // Nothing was stored, so the page shows the days as they are now. 422: the day is no longer one that can be
        // changed, as on a page left open past midnight a year on.
        if (error instanceof Refused && error.status === 422) {
          throw new NoLongerChanges(
            await historyEnding(end), "That day can no longer be changed. The page now shows the days that can.");
        }
        if (habitIsReadOnly(error)) {
          throw new NoLongerChanges(
            await historyEnding(end), "The day was not saved: the habit is read-only on the free version.");
        }
        throw error;
      }
      return historyEnding(end);
    }, "The day was not saved. Please try again.");
  }

  function step(end: string) {
    show(() => historyEnding(end), "The days could not be loaded. Please try again.");
  }

  const doneToday = view.last === view.today
    ? `, ${view.habits.filter((habit) => habit.days.at(-1)!.done).length} of ${view.habits.length} done today`
    : "";

  return (
    <main className="history">
      <header className="history-head">
        <h1>History</h1>
        <p>{dateText(view.first)} to {dateText(view.last)}{view.habits.length > 0 && doneToday}</p>
        <nav className="views"><Link href="/">Today</Link></nav>
      </header>
      <div className="steps">
        <button type="button" disabled={saving || view.earlier === null} onClick={() => step(view.earlier!)}>
          Earlier 90 days
        </button>
        <button type="button" disabled={saving || view.later === null} onClick={() => step(view.later!)}>
          Later 90 days
        </button>
      </div>
      <HistorySheet view={view} saving={saving} tap={(habit, day) => {
        const edited = editedDay(habit, day, view.today);
        if (edited) amounts.open(edited);
        else mark(habit.id, day.date, !day.done);
      }} />
      <p className="foot">
        A stroke is a day done, a dot a day not done. The shaded column is today. Tap a day to mark it done, and tap it
        again to clear it.
        {view.habits.some((habit) => habit.tracking.mode !== "yes-or-no") && " A short pale stroke is a day with an amount "
          + "below the goal. For a habit with an amount, a tap opens the day's amount."}
      </p>
      {amounts.editor}
      <p className="status" role="status">{message}</p>
    </main>
  );
}

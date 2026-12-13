"use client";

import Link from "next/link";
import { useEffect, useState, type FormEvent } from "react";
import type { HabitDays, TodayView } from "../lib/habits";
import { checkInToday, DayEnded } from "./check-in";
import { Refused, send, useMessage } from "./client";
import { EditHabitDialog } from "./edit-habit";
import { NewHabitDialog, type HabitAsked } from "./new-habit";
import { SignInScreen } from "./sign-in";
import { dayText, doneToday, TodaysHabits } from "./todays-habits";

// The list of today's habits, or the choice to sign in when no one is signed in. It shows only what the server
// answered and holds no rule: "today" and every day's state come from GET /api/today, and a tap shows its result only
// once the server has stored it (spec.md, rule 12). The look is version A of the prototype, the one the owner
// chose (prototype/version-a.png; spec.md, "Build step 3, slice 1", answers 3 and 4). Every control is named by its
// visible text or its label, which is how a test finds it. What version A does not show, a habit's "Done today" and
// its last 7 days, is on the page for screen readers only, where the earlier scenarios read it. The link "History"
// opens the history view (app/history/page.tsx), and the link "Archived habits" the list of archived habits
// (app/archived/page.tsx). A row's "Edit" opens the habit's form, which also archives it; a move of a row by its handle
// is shown at once and sent at once, and taken back if the server does not store it.

export default function TodayPage() {
  const [view, setView] = useState<TodayView | null>(null);
  const [signedOut, setSignedOut] = useState(false);
  const [loadFailed, setLoadFailed] = useState(false);
  const [saving, setSaving] = useState(false);
  const [creating, setCreating] = useState(false);
  const [editing, setEditing] = useState<HabitDays | null>(null);
  const [message, setMessage] = useMessage();

  useEffect(() => {
    send<TodayView>("GET", "/api/today").then(setView, (error) => {
      if (error instanceof Refused && error.status === 401) setSignedOut(true);
      else setLoadFailed(true);
    });
  }, []);

  async function save(change: () => Promise<TodayView>, failure: string) {
    setSaving(true);
    try {
      setView(await change());
      setMessage(null);
    } catch (error) {
      if (error instanceof DayEnded) {
        setView(error.today);
        setMessage("A new day has begun, so the check-in was not saved. The page now shows today.");
      } else if (error instanceof Refused && error.status === 401) {
        // The sign-in has ended, as after a sign-out in another tab: nothing was saved.
        setView(null);
        setSignedOut(true);
      } else {
        setMessage(failure);
      }
    } finally {
      setSaving(false);
    }
  }

  async function signOut() {
    setSaving(true);
    try {
      const response = await fetch("/api/auth/sign-out", {
        method: "POST", headers: { "content-type": "application/json" }, body: "{}",
      });
      if (!response.ok) throw new Error(`sign-out answered ${response.status}`);
      setView(null);
      setSignedOut(true);
    } catch {
      setMessage("You were not signed out. Please try again.");
    } finally {
      setSaving(false);
    }
  }

  if (signedOut) return <SignInScreen />;
  if (loadFailed) return <main><p>Today&apos;s habits could not be loaded. Reload the page to try again.</p></main>;
  if (!view) return <main><p>Loading…</p></main>;

  function tap(habitId: string, done: boolean) {
    save(() => checkInToday(habitId, view!.today, done), "The check-in was not saved. Please try again.");
  }

  function saveTimeZone(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const timeZone = new FormData(event.currentTarget).get("timeZone");
    save(() => send<TodayView>("PUT", "/api/account", { timeZone }), "The time zone was not saved. Please try again.");
  }

  /**
   * Sends a change asked in a habit's form and shows the view the server answers. Gives null once it is done, or the
   * message the form shows when it is not, starting with `notDone`, as "The habit was not created".
   */
  async function fromForm(change: () => Promise<TodayView>, notDone: string): Promise<string | null> {
    try {
      setView(await change());
      return null;
    } catch (error) {
      if (error instanceof Refused && error.status === 401) {
        setView(null);
        setSignedOut(true);
        return null;
      }
      if (error instanceof Refused && error.status === 400 && error.reason) return `${notDone}: ${error.reason}.`;
      return `${notDone}. Please try again.`;
    }
  }

  async function create(habit: HabitAsked): Promise<string | null> {
    const problem = await fromForm(() => send<TodayView>("POST", "/api/habits", habit), "The habit was not created");
    if (problem === null) setCreating(false);
    return problem;
  }

  async function saveEdit(habit: HabitAsked): Promise<string | null> {
    const problem = await fromForm(
      () => send<TodayView>("PUT", `/api/habits/${editing!.id}`, habit), "The habit was not saved");
    if (problem === null) setEditing(null);
    return problem;
  }

  async function archive(): Promise<string | null> {
    const problem = await fromForm(
      () => send<TodayView>("POST", `/api/habits/${editing!.id}/archive`), "The habit was not archived");
    if (problem === null) setEditing(null);
    return problem;
  }

  function reorder(habitIds: string[]) {
    const shown = view!;
    const byId = new Map(shown.habits.map((habit) => [habit.id, habit]));
    setView({ ...shown, habits: habitIds.map((id) => byId.get(id)!) });
    save(async () => {
      try {
        return await send<TodayView>("PUT", "/api/habits/order", { habitIds });
      } catch (error) {
        setView(shown);
        throw error;
      }
    }, "The order was not saved. Please try again.");
  }

  const timeZones = Intl.supportedValuesOf("timeZone");
  if (!timeZones.includes(view.timeZone)) timeZones.unshift(view.timeZone);
  const newHabitButton = (
    <button type="button" className="primary" onClick={() => setCreating(true)}>New habit</button>
  );

  return (
    <main className="today">
      <header className="today-head">
        <nav className="views">
          <Link href="/history">History</Link>
          <Link href="/archived">Archived habits</Link>
        </nav>
        <h1>{dayText(view.today, { withYear: false })}</h1>
        {view.habits.length > 0 && (
          <div className="today-sub">
            <p>{view.habits.filter(doneToday).length} of {view.habits.length} done today</p>
            {newHabitButton}
          </div>
        )}
      </header>
      <TodaysHabits habits={view.habits} saving={saving} tap={tap} edit={setEditing} reorder={reorder}
        newHabitButton={newHabitButton} />
      <p className="status" role="status">{message}</p>
      <footer className="account">
        {view.email !== null && (
          <p>
            Signed in as {view.email}{" "}
            <button type="button" disabled={saving} onClick={signOut}>Sign out</button>
          </p>
        )}
        <form onSubmit={saveTimeZone}>
          <label htmlFor="time-zone">Time zone</label>{" "}
          <select id="time-zone" name="timeZone" defaultValue={view.timeZone} key={view.timeZone}>
            {timeZones.map((zone) => <option key={zone}>{zone}</option>)}
          </select>{" "}
          <button type="submit" disabled={saving}>Save time zone</button>
        </form>
      </footer>
      <NewHabitDialog open={creating} create={create} onClose={() => setCreating(false)} />
      <EditHabitDialog habit={editing} save={saveEdit} archive={archive} onClose={() => setEditing(null)} />
    </main>
  );
}

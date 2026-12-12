"use client";

import { useEffect, useState, type CSSProperties, type FormEvent } from "react";
import type { HabitDays, TodayView } from "../lib/habits";
import { BROWSER_TIME_ZONE } from "../lib/http";
import { COLOUR_HEX, HabitIcon } from "./looks";
import { NewHabitDialog, type HabitAsked } from "./new-habit";
import { SignInScreen } from "./sign-in";

// The list of today's habits, or the choice to sign in when no one is signed in. It shows only what the server
// answered and holds no rule: "today" and every day's state come from GET /api/today, and a tap shows its result only
// once the server has stored it (spec.md, rule 12). The look is version A of task 211's prototype, the one the owner
// chose (prototype/version-a.png; spec.md, "Build step 3, slice 1", answers 3 and 4). Every control is named by its
// visible text or its label, which is how a test finds it. What version A does not show, a habit's "Done today" and
// its last 7 days, is on the page for screen readers only, where the earlier scenarios read it.

const MESSAGE_SECONDS = 5;

/** The headline, "Monday 2 March" for "2026-03-02", or with its year, "Monday 2 March 2026". */
function dayText(day: string, { withYear }: { withYear: boolean }): string {
  const parts = new Intl.DateTimeFormat("en-GB", {
    weekday: "long", day: "numeric", month: "long", year: "numeric", timeZone: "UTC",
  }).formatToParts(new Date(`${day}T00:00:00Z`));
  const part = (type: string) => parts.find((p) => p.type === type)!.value;
  const text = `${part("weekday")} ${part("day")} ${part("month")}`;
  return withYear ? `${text} ${part("year")}` : text;
}

class Refused extends Error {
  constructor(readonly status: number, readonly reason: string | null, method: string, path: string) {
    super(`${method} ${path} answered ${status}${reason ? `: ${reason}` : ""}`);
  }
}

/** Thrown by a check-in for a day that is no longer today, with today's view to show instead. */
class DayEnded extends Error {
  constructor(readonly today: TodayView) {
    super("the day the page showed has ended");
  }
}

/** Sends a request to the HTTP API with the browser's time zone, which a new account takes as its own (rule 1). */
async function send(method: string, path: string, body?: unknown): Promise<TodayView> {
  const headers: Record<string, string> = { [BROWSER_TIME_ZONE]: Intl.DateTimeFormat().resolvedOptions().timeZone };
  if (body !== undefined) headers["content-type"] = "application/json";
  const response = await fetch(path, {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (!response.ok) {
    const answer: unknown = await response.json().catch(() => null);
    const reason = typeof answer === "object" && answer !== null && "error" in answer ? String(answer.error) : null;
    throw new Refused(response.status, reason, method, path);
  }
  return response.json();
}

export default function TodayPage() {
  const [view, setView] = useState<TodayView | null>(null);
  const [signedOut, setSignedOut] = useState(false);
  const [loadFailed, setLoadFailed] = useState(false);
  const [saving, setSaving] = useState(false);
  const [creating, setCreating] = useState(false);
  // An object, not the bare text, so that the same message set twice is a new state and restarts its timer.
  const [message, setMessage] = useState<{ text: string } | null>(null);

  useEffect(() => {
    send("GET", "/api/today").then(setView, (error) => {
      if (error instanceof Refused && error.status === 401) setSignedOut(true);
      else setLoadFailed(true);
    });
  }, []);

  useEffect(() => {
    if (!message) return;
    const timer = setTimeout(() => setMessage(null), MESSAGE_SECONDS * 1000);
    return () => clearTimeout(timer);
  }, [message]);

  async function save(change: () => Promise<TodayView>, failure: string) {
    setSaving(true);
    try {
      setView(await change());
      setMessage(null);
    } catch (error) {
      if (error instanceof DayEnded) {
        setView(error.today);
        setMessage({ text: "A new day has begun, so the check-in was not saved. The page now shows today." });
      } else if (error instanceof Refused && error.status === 401) {
        // The sign-in has ended, as after a sign-out in another tab: nothing was saved.
        setView(null);
        setSignedOut(true);
      } else {
        setMessage({ text: failure });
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
      setMessage({ text: "You were not signed out. Please try again." });
    } finally {
      setSaving(false);
    }
  }

  if (signedOut) return <SignInScreen />;
  if (loadFailed) return <main><p>Today&apos;s habits could not be loaded. Reload the page to try again.</p></main>;
  if (!view) return <main><p>Loading…</p></main>;

  function tap(habitId: string, done: boolean) {
    save(async () => {
      try {
        return await send("PUT", `/api/habits/${habitId}/days/${view!.today}`, { done });
      } catch (error) {
        // 422: the day this page shows as today has ended, as on a page left open past midnight. Nothing was stored,
        // and trying again cannot work, so the page shows the new today rather than carry the tap over to it.
        if (error instanceof Refused && error.status === 422) throw new DayEnded(await send("GET", "/api/today"));
        throw error;
      }
    }, "The check-in was not saved. Please try again.");
  }

  function saveTimeZone(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const timeZone = new FormData(event.currentTarget).get("timeZone");
    save(() => send("PUT", "/api/account", { timeZone }), "The time zone was not saved. Please try again.");
  }

  /** Asks the server to create the habit; answers null once it is created, or why it was not. */
  async function create(habit: HabitAsked): Promise<string | null> {
    try {
      setView(await send("POST", "/api/habits", habit));
      setCreating(false);
      return null;
    } catch (error) {
      if (error instanceof Refused && error.status === 401) {
        setView(null);
        setSignedOut(true);
        return null;
      }
      if (error instanceof Refused && error.status === 400 && error.reason) {
        return `The habit was not created: ${error.reason}.`;
      }
      return "The habit was not created. Please try again.";
    }
  }

  const timeZones = Intl.supportedValuesOf("timeZone");
  if (!timeZones.includes(view.timeZone)) timeZones.unshift(view.timeZone);
  const doneToday = (habit: HabitDays) => habit.days[habit.days.length - 1].done;
  const newHabitButton = (
    <button type="button" className="primary" onClick={() => setCreating(true)}>New habit</button>
  );

  return (
    <main className="today">
      <header className="today-head">
        <h1>{dayText(view.today, { withYear: false })}</h1>
        {view.habits.length > 0 && (
          <div className="today-sub">
            <p>{view.habits.filter(doneToday).length} of {view.habits.length} done today</p>
            {newHabitButton}
          </div>
        )}
      </header>
      {view.habits.length === 0 ? (
        <section className="invitation" aria-labelledby="invitation-title">
          <h2 id="invitation-title">Start your first habit</h2>
          <p>Create a habit with a name, a colour and an icon, then tap its circle here on each day you do it.</p>
          {newHabitButton}
        </section>
      ) : (
        <>
          <ul className="habits" aria-label="Today's habits">
            {view.habits.map((habit) => (
              <HabitRow key={habit.id} habit={habit} done={doneToday(habit)} saving={saving}
                tap={() => tap(habit.id, !doneToday(habit))} />
            ))}
          </ul>
          <p className="foot">
            Each bar is one week of the last {view.habits[0].weeks.length}, from Monday: the taller, the more days done.
          </p>
        </>
      )}
      <p className="status" role="status">{message?.text}</p>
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
    </main>
  );
}

/**
 * One habit in the list of today's habits: its round button in its colour, filled when done today and named by the
 * habit's name; its icon and name; and its bars, one per week of the last 13, the taller the more days done.
 */
function HabitRow({ habit, done, saving, tap }: { habit: HabitDays; done: boolean; saving: boolean; tap: () => void }) {
  return (
    <li className="habit" style={{ "--c": COLOUR_HEX[habit.colour] } as CSSProperties}>
      <button type="button" className="check" aria-pressed={done} aria-label={habit.name} disabled={saving}
        onClick={tap} />
      <div className="habit-name">
        <HabitIcon icon={habit.icon} named />
        <span>{habit.name}</span>
        <span className="sr-only">{done ? "Done today" : "Not done today"}</span>
      </div>
      <div className="weeks" role="img" aria-label={
        `Days done in each of the last ${habit.weeks.length} weeks, oldest first: ` +
        habit.weeks.map((week) => week.done).join(", ")}>
        {habit.weeks.map((week) => (
          <span key={week.start} className={week.done === 0 ? "week none" : "week"}
            style={week.done === 0 ? undefined : { height: `${(100 * week.done) / 7}%` }} />
        ))}
      </div>
      <ul className="sr-only" aria-label={`${habit.name}, the last ${habit.days.length} days`}>
        {habit.days.map((day) => (
          <li key={day.date}>{dayText(day.date, { withYear: true })}: {day.done ? "done" : "not done"}</li>
        ))}
      </ul>
    </li>
  );
}

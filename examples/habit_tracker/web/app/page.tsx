"use client";

import { useEffect, useState, type FormEvent } from "react";
import type { TodayView } from "../lib/habits";
import { BROWSER_TIME_ZONE } from "../lib/http";
import { SignInScreen } from "./sign-in";

// The list of today's habits, or the choice to sign in when no one is signed in. It shows only what the server
// answered and holds no rule: "today" and every day's state come from GET /api/today, and a tap shows its result only
// once the server has stored it (decisions.md, rule 12). The look is plain until a later slice puts on the one chosen
// from the prototype. Every control is named by its visible text or its label, which is how a test finds it.

const MESSAGE_SECONDS = 5;

/** "Monday 2 March 2026" for "2026-03-02". */
function longDay(day: string): string {
  const parts = new Intl.DateTimeFormat("en-GB", {
    weekday: "long", day: "numeric", month: "long", year: "numeric", timeZone: "UTC",
  }).formatToParts(new Date(`${day}T00:00:00Z`));
  const part = (type: string) => parts.find((p) => p.type === type)!.value;
  return `${part("weekday")} ${part("day")} ${part("month")} ${part("year")}`;
}

class Refused extends Error {
  constructor(readonly status: number, method: string, path: string) {
    super(`${method} ${path} answered ${status}`);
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
  if (!response.ok) throw new Refused(response.status, method, path);
  return response.json();
}

export default function TodayPage() {
  const [view, setView] = useState<TodayView | null>(null);
  const [signedOut, setSignedOut] = useState(false);
  const [loadFailed, setLoadFailed] = useState(false);
  const [saving, setSaving] = useState(false);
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

  const timeZones = Intl.supportedValuesOf("timeZone");
  if (!timeZones.includes(view.timeZone)) timeZones.unshift(view.timeZone);

  return (
    <main>
      {view.email !== null && (
        <p>
          Signed in as {view.email}{" "}
          <button type="button" disabled={saving} onClick={signOut}>Sign out</button>
        </p>
      )}
      <h1>{longDay(view.today)}</h1>
      <ul aria-label="Today's habits" style={{ listStyle: "none", padding: 0 }}>
        {view.habits.map((habit) => {
          const doneToday = habit.days[habit.days.length - 1].done;
          return (
            <li key={habit.id} style={{ marginBottom: "1.5rem" }}>
              <button type="button" aria-pressed={doneToday} disabled={saving}
                onClick={() => tap(habit.id, !doneToday)} style={{ fontSize: "1.25rem", padding: "0.5rem 1rem" }}>
                {habit.name}
              </button>{" "}
              <span>{doneToday ? "Done today" : "Not done today"}</span>
              <ul aria-label={`${habit.name}, the last ${habit.days.length} days`}>
                {habit.days.map((day) => (
                  <li key={day.date}>{longDay(day.date)}: {day.done ? "done" : "not done"}</li>
                ))}
              </ul>
            </li>
          );
        })}
      </ul>
      <p role="status">{message?.text}</p>
      <form onSubmit={saveTimeZone}>
        <label htmlFor="time-zone">Time zone</label>{" "}
        <select id="time-zone" name="timeZone" defaultValue={view.timeZone} key={view.timeZone}>
          {timeZones.map((zone) => <option key={zone}>{zone}</option>)}
        </select>{" "}
        <button type="submit" disabled={saving}>Save time zone</button>
      </form>
    </main>
  );
}

"use client";

import { useEffect, useState, type FormEvent } from "react";
import type { TodayView } from "../lib/habits";

// The list of today's habits. It shows only what the server answered and holds no rule: "today" and every day's state
// come from GET /api/today, and a tap shows its result only once the server has stored it (decisions.md, rule 12).
// The look is plain until a later slice puts on the one chosen from the prototype. Every control is named by its
// visible text or its label, which is how a test finds it.

const MESSAGE_SECONDS = 5;

/** "Monday 2 March 2026" for "2026-03-02". */
function longDay(day: string): string {
  const parts = new Intl.DateTimeFormat("en-GB", {
    weekday: "long", day: "numeric", month: "long", year: "numeric", timeZone: "UTC",
  }).formatToParts(new Date(`${day}T00:00:00Z`));
  const part = (type: string) => parts.find((p) => p.type === type)!.value;
  return `${part("weekday")} ${part("day")} ${part("month")} ${part("year")}`;
}

async function send(method: string, path: string, body?: unknown): Promise<TodayView> {
  const response = await fetch(path, {
    method,
    headers: body === undefined ? undefined : { "content-type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (!response.ok) throw new Error(`${method} ${path} answered ${response.status}`);
  return response.json();
}

export default function TodayPage() {
  const [view, setView] = useState<TodayView | null>(null);
  const [loadFailed, setLoadFailed] = useState(false);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState("");

  useEffect(() => {
    send("GET", "/api/today").then(setView, () => setLoadFailed(true));
  }, []);

  useEffect(() => {
    if (!message) return;
    const timer = setTimeout(() => setMessage(""), MESSAGE_SECONDS * 1000);
    return () => clearTimeout(timer);
  }, [message]);

  async function save(change: Promise<TodayView>, failure: string) {
    setSaving(true);
    try {
      setView(await change);
      setMessage("");
    } catch {
      setMessage(failure);
    } finally {
      setSaving(false);
    }
  }

  if (loadFailed) return <main><p>Today&apos;s habits could not be loaded. Reload the page to try again.</p></main>;
  if (!view) return <main><p>Loading…</p></main>;

  function tap(habitId: string, done: boolean) {
    save(send("PUT", `/api/habits/${habitId}/days/${view!.today}`, { done }),
      "The check-in was not saved. Please try again.");
  }

  function saveTimeZone(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const timeZone = new FormData(event.currentTarget).get("timeZone");
    save(send("PUT", "/api/account", { timeZone }), "The time zone was not saved. Please try again.");
  }

  const timeZones = Intl.supportedValuesOf("timeZone");
  if (!timeZones.includes(view.timeZone)) timeZones.unshift(view.timeZone);

  return (
    <main>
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
      <p role="status">{message}</p>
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

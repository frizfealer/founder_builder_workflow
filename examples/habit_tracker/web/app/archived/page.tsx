"use client";

import Link from "next/link";
import { useEffect, useState, type CSSProperties } from "react";
import { FREE_ACTIVE_HABITS } from "../../lib/full-version";
import type { ActiveChoice, ArchivedView, HabitLook, TodayView } from "../../lib/habits";
import { ChooseHabitsDialog } from "../choose-habits";
import { awaitsPayment, overFreeLimit, Refused, send, useMessage } from "../client";
import { ConfirmDialog } from "../confirm";
import { OfferDialog } from "../full-version";
import { COLOUR_HEX, HabitIcon } from "../looks";
import { SignInScreen } from "../sign-in";

// The list of archived habits (use case 6; spec.md, "Build step 3, slice 4", points 1 and 2), a page of its own that the
// link "Archived habits" on the main screen opens and the link "Today" leaves. Each habit has "Restore" and "Delete",
// and each asks the user to confirm first; deleting says it cannot be undone (rule 14). When the server refuses a
// restore because of the free limit, the offer to pay opens, and, once the user closes it without paying, the list in
// which they choose which habits stay active (rules 8 and 8a), but for a user with more active habits than the free
// version allows: the list would archive the habits rule 7 keeps readable, so nothing else happens. It shows only what the server answered and holds no
// rule: the server alone decides what can be deleted or restored.

type Asked = { action: "restore" | "delete"; habit: HabitLook };

const QUESTIONS = {
  restore: (name: string) => `Restore ${name}?`,
  delete: (name: string) => `Delete ${name} and all its days? This cannot be undone.`,
};

const FAILURES = {
  restore: (name: string) => `${name} was not restored. Please try again.`,
  delete: (name: string) => `${name} was not deleted. Please try again.`,
};

export default function ArchivedPage() {
  const [view, setView] = useState<ArchivedView | null>(null);
  const [signedOut, setSignedOut] = useState(false);
  const [loadFailed, setLoadFailed] = useState(false);
  const [asked, setAsked] = useState<Asked | null>(null);
  // The habit whose restore the free limit refused, while the offer to pay is open.
  const [overLimit, setOverLimit] = useState<HabitLook | null>(null);
  const [choosingFrom, setChoosingFrom] = useState<HabitLook[] | null>(null);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useMessage();

  useEffect(() => {
    send<ArchivedView>("GET", "/api/habits/archived").then(setView, (error) => {
      if (error instanceof Refused && error.status === 401) setSignedOut(true);
      else setLoadFailed(true);
    });
  }, []);

  if (signedOut) return <SignInScreen />;
  if (loadFailed) return <main><p>The archived habits could not be loaded. Reload the page to try again.</p></main>;
  if (!view) return <main><p>Loading…</p></main>;

  function leaveSignedOut() {
    setView(null);
    setSignedOut(true);
  }

  async function confirmed({ action, habit }: Asked) {
    setSaving(true);
    try {
      const path = `/api/habits/${habit.id}${action === "restore" ? "/restore" : ""}`;
      setView(await send<ArchivedView>(action === "restore" ? "POST" : "DELETE", path));
      setMessage(null);
    } catch (error) {
      if (error instanceof Refused && error.status === 401) leaveSignedOut();
      else if (overFreeLimit(error)) setOverLimit(habit);
      else if (action === "restore" && awaitsPayment(error)) {
        setMessage(`${habit.name} was not restored: ${error.reason}.`);
      } else setMessage(FAILURES[action](habit.name));
    } finally {
      setSaving(false);
      setAsked(null);
    }
  }

  /** Opens the list to choose from: the active habits as they are now, then the habit being restored. */
  async function chooseInsteadOfPaying(restoring: HabitLook) {
    setOverLimit(null);
    setSaving(true);
    try {
      const { habits } = await send<TodayView>("GET", "/api/today");
      if (habits.length > FREE_ACTIVE_HABITS) {
        setMessage(`${restoring.name} was not restored: the free version allows ${FREE_ACTIVE_HABITS} active habits.`);
        return;
      }
      setChoosingFrom([...habits.filter((habit) => habit.id !== restoring.id), restoring]);
    } catch (error) {
      if (error instanceof Refused && error.status === 401) leaveSignedOut();
      else setMessage(FAILURES.restore(restoring.name));
    } finally {
      setSaving(false);
    }
  }

  /** Answers as a FormAction does (app/new-habit.tsx). */
  async function saveChoice(choice: ActiveChoice): Promise<string | null> {
    try {
      setView(await send<ArchivedView>("PUT", "/api/habits/active", choice));
      setMessage(null);
    } catch (error) {
      if (error instanceof Refused && error.status === 401) leaveSignedOut();
      else if (error instanceof Refused && error.status === 409) {
        setMessage("Your habits have changed since the list was shown, so nothing was changed. Please restore the habit again.");
      } else return "Your choice was not saved. Please try again.";
    }
    setChoosingFrom(null);
    return null;
  }

  return (
    <main className="archived">
      <header className="today-head">
        <nav className="views"><Link href="/">Today</Link></nav>
        <h1>Archived habits</h1>
      </header>
      {view.habits.length === 0 ? (
        <p className="archived-empty">No archived habit. A habit is archived from its “Edit” on the main screen.</p>
      ) : (
        <ul className="archived-list" aria-label="Archived habits">
          {view.habits.map((habit) => (
            <li key={habit.id} style={{ "--c": COLOUR_HEX[habit.colour] } as CSSProperties}>
              <HabitIcon icon={habit.icon} named />
              <span className="archived-name">{habit.name}</span>
              <button type="button" aria-label={`Restore ${habit.name}`} disabled={saving}
                onClick={() => setAsked({ action: "restore", habit })}>Restore</button>
              <button type="button" aria-label={`Delete ${habit.name}`} disabled={saving}
                onClick={() => setAsked({ action: "delete", habit })}>Delete</button>
            </li>
          ))}
        </ul>
      )}
      <p className="status" role="status">{message}</p>
      <ConfirmDialog question={asked && QUESTIONS[asked.action](asked.habit.name)}
        confirmLabel={asked?.action === "delete" ? "Delete" : "Restore"} busy={saving}
        confirm={() => confirmed(asked!)} cancel={() => setAsked(null)} />
      <OfferDialog open={overLimit !== null} onClose={() => chooseInsteadOfPaying(overLimit!)} />
      <ChooseHabitsDialog toBe="active" habits={choosingFrom} save={saveChoice} onClose={() => setChoosingFrom(null)} />
    </main>
  );
}

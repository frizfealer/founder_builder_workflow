"use client";

import Link from "next/link";
import { useEffect, useState, type FormEvent } from "react";
import { categoriesInUse, habitsIn, type Category } from "../lib/categories";
import { FREE_ACTIVE_HABITS } from "../lib/full-version";
import type { ActiveChoice, HabitDays, TodayView } from "../lib/habits";
import { editedDay, useAmountEditor } from "./amount-editor";
import { CategoryFilter, orderOfAll } from "./categories";
import { checkInToday, DayEnded, NowReadOnly } from "./check-in";
import { ChooseHabitsDialog } from "./choose-habits";
import { awaitsPayment, habitIsReadOnly, overFreeLimit, Refused, send, useMessage } from "./client";
import { ConfirmDialog } from "./confirm";
import { EditHabitDialog } from "./edit-habit";
import { OfferDialog } from "./full-version";
import { NewHabitDialog, trackingToAsk, type CategoryChoices, type HabitAsked } from "./new-habit";
import { ReadOnlyWarning } from "./read-only-warning";
import { SignInScreen } from "./sign-in";
import { dayOfToday, dayText, doneToday, TodaysHabits } from "./todays-habits";

// The list of today's habits, or the choice to sign in when no one is signed in. It shows only what the server
// answered and holds no rule: "today" and every day's state come from GET /api/today, and a tap shows its result only
// once the server has stored it (spec.md, rule 12). A tap on a measure, or on a count set to "enter total", opens the
// amount editor (app/amount-editor.tsx) instead. The look is version A of the prototype, the one the owner
// chose (prototype/version-a.png; spec.md, "Build step 3, slice 1", answers 3 and 4). Every control is named by its
// visible text or its label, which is how a test finds it. What version A does not show, a habit's "Done today" and
// its last 7 days, is on the page for screen readers only, where the earlier scenarios read it. The link "History"
// opens the history view (app/history/page.tsx), and the link "Archived habits" the list of archived habits
// (app/archived/page.tsx). A row's "Edit" opens the habit's form, which also archives it; a move of a row by its handle
// is shown at once and sent at once, and taken back if the server does not store it. Above the list, a row chooses a
// category to show only its habits, or "All" (spec.md, "Build step 3, slice 5", points 2 and 4). The warning
// about read-only habits is shown when the server says so (readOnlyWarning in lib/habits.ts).

export default function TodayPage() {
  const [view, setView] = useState<TodayView | null>(null);
  const [signedOut, setSignedOut] = useState(false);
  const [loadFailed, setLoadFailed] = useState(false);
  const [saving, setSaving] = useState(false);
  const [creating, setCreating] = useState(false);
  const [offering, setOffering] = useState(false);
  const [editing, setEditing] = useState<HabitDays | null>(null);
  // The read-only habit the user is asked about before it is archived.
  const [archiving, setArchiving] = useState<HabitDays | null>(null);
  const [choosingWorking, setChoosingWorking] = useState(false);
  // The name of the category chosen above the list, or null for "All".
  const [chosenCategory, setChosenCategory] = useState<string | null>(null);
  const [message, setMessage] = useMessage();

  const amounts = useAmountEditor({
    load: () => send<TodayView>("GET", "/api/today"),
    show: setView,
    say: setMessage,
    signedOut: () => {
      setView(null);
      setSignedOut(true);
    },
  });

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
      } else if (error instanceof NowReadOnly) {
        setView(error.today);
        setMessage("The check-in was not saved: the habit is read-only on the free version.");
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

  function tap(habit: HabitDays) {
    const asked = habit.tracking.mode === "yes-or-no" ? { done: !doneToday(habit) } : { addOne: true as const };
    save(() => checkInToday(habit.id, view!.today, asked), "The check-in was not saved. Please try again.");
  }

  function enterAmount(habit: HabitDays) {
    const day = editedDay(habit, dayOfToday(habit), view!.today);
    if (day) amounts.open(day);
  }

  function saveTimeZone(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const timeZone = new FormData(event.currentTarget).get("timeZone");
    save(() => send<TodayView>("PUT", "/api/account", { timeZone }), "The time zone was not saved. Please try again.");
  }

  /**
   * Sends a change asked in a habit's form and shows the view the server answers. Answers as a FormAction does, its
   * message starting with `notDone`, as "The habit was not created".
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
      if (error instanceof Refused && error.reason && (error.status === 400 || habitIsReadOnly(error))) {
        return `${notDone}: ${error.reason}.`;
      }
      return `${notDone}. Please try again.`;
    }
  }

  async function create(habit: HabitAsked): Promise<string | null> {
    let overLimit = false;
    let awaited: string | null = null;
    const problem = await fromForm(() => send<TodayView>("POST", "/api/habits", habit).catch((error) => {
      overLimit = overFreeLimit(error);
      if (awaitsPayment(error)) awaited = `The habit was not created: ${error.reason}.`;
      throw error;
    }), "The habit was not created");
    if (awaited) return awaited;
    if (overLimit) {
      setCreating(false);
      setOffering(true);
      return null;
    }
    if (problem === null) {
      setCreating(false);
      // So that the new habit is shown, whatever its categories.
      setChosenCategory(null);
    }
    return problem;
  }

  /**
   * Saves the habit's name, colour, icon, goal, unit and "on tap" setting, then its categories, each by its own
   * endpoint. The first refuses a name or a goal before anything is saved. If the second fails after it, the list shows what was saved and the form says that the
   * categories were not; saving again sends both again, which ends the same.
   */
  async function saveEdit({ categories, ...choices }: HabitAsked): Promise<string | null> {
    const habitId = editing!.id;
    let looksSaved = false;
    const lookProblem = await fromForm(async () => {
      const saved = await send<TodayView>("PUT", `/api/habits/${habitId}`, choices);
      looksSaved = true;
      return saved;
    }, "The habit was not saved");
    // Refused, failed, or the sign-in has ended (fromForm answers null then too): the categories are not sent.
    if (!looksSaved) return lookProblem;
    const problem = await fromForm(() => send<TodayView>("PUT", `/api/habits/${habitId}/categories`, { categories }),
      choices.tracking.mode === "yes-or-no" ? "The name, colour and icon were saved, but the categories were not"
        : "The habit was saved, but its categories were not");
    if (problem === null) setEditing(null);
    return problem;
  }

  /** Creates or picks the category named `name`, and adds it to the categories the page offers. */
  async function addCategory(name: string): Promise<{ category: Category } | { problem: string } | null> {
    try {
      const added = await send<{ category: Category; categories: Category[] }>("POST", "/api/categories", { name });
      setView((shown) => shown && { ...shown, categories: added.categories });
      return { category: added.category };
    } catch (error) {
      if (error instanceof Refused && error.status === 401) {
        setView(null);
        setSignedOut(true);
        return null;
      }
      if (error instanceof Refused && error.status === 400 && error.reason) {
        return { problem: `The category was not added: ${error.reason}.` };
      }
      return { problem: "The category was not added. Please try again." };
    }
  }

  async function archiveReadOnly({ id, name }: HabitDays) {
    await save(() => send<TodayView>("POST", `/api/habits/${id}/archive`), `${name} was not archived. Please try again.`);
    setArchiving(null);
  }

  /** Answers as a FormAction does. */
  async function keepWorking({ chosen }: ActiveChoice): Promise<string | null> {
    let changed = false;
    const problem = await fromForm(async () => {
      try {
        return await send<TodayView>("PUT", "/api/habits/working", { chosen });
      } catch (error) {
        // 409: a habit was archived, the choice made or the full version paid for since the page was loaded.
        if (!(error instanceof Refused && error.status === 409)) throw error;
        changed = true;
        return send<TodayView>("GET", "/api/today");
      }
    }, "Your choice was not saved");
    if (problem === null) setChoosingWorking(false);
    if (problem === null && changed) {
      setMessage("Your habits have changed since the list was shown, so your choice was not saved.");
    }
    return problem;
  }

  async function archive(): Promise<string | null> {
    const problem = await fromForm(
      () => send<TodayView>("POST", `/api/habits/${editing!.id}/archive`), "The habit was not archived");
    if (problem === null) setEditing(null);
    return problem;
  }

  /** Moves the habits the list shows into `shownIds`'s order, which, while a category is chosen, is only some of them. */
  function reorder(shownIds: string[]) {
    const shown = view!;
    const habitIds = orderOfAll(shown.habits.map((habit) => habit.id), shownIds);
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
  const inUse = categoriesInUse(view.categories, view.habits);
  // A chosen category no habit of the list is in any more, as after its last habit was archived, gives way to "All",
  // which stays chosen when a habit goes back into it. Set while rendering, React renders again at once.
  const category = inUse.some(({ name }) => name === chosenCategory) ? chosenCategory : null;
  if (category !== chosenCategory) setChosenCategory(null);
  const choices: CategoryChoices = { categories: view.categories, add: addCategory };

  return (
    <main className="today">
      <header className="today-head">
        <nav className="views">
          <Link href="/history">History</Link>
          <Link href="/archived">Archived habits</Link>
          <Link href="/settings">Settings</Link>
        </nav>
        <h1>{dayText(view.today, { withYear: false })}</h1>
        {view.habits.length > 0 && (
          <div className="today-sub">
            <p>{view.habits.filter(doneToday).length} of {view.habits.length} done today</p>
            {newHabitButton}
          </div>
        )}
      </header>
      {view.readOnlyWarning && (
        <ReadOnlyWarning pay={() => setOffering(true)} choose={() => setChoosingWorking(true)} />
      )}
      {inUse.length > 0 && <CategoryFilter inUse={inUse} chosen={category} choose={setChosenCategory} />}
      <TodaysHabits habits={category === null ? view.habits : habitsIn(view.habits, category)} saving={saving} tap={tap}
        enterAmount={enterAmount} edit={setEditing} archive={setArchiving} reorder={reorder} newHabitButton={newHabitButton} />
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
      <NewHabitDialog open={creating} choices={choices} create={create} onClose={() => setCreating(false)} />
      <EditHabitDialog habit={editing && { ...editing, tracking: trackingToAsk(editing.tracking) }} choices={choices} save={saveEdit} archive={archive}
        onClose={() => setEditing(null)} />
      {amounts.editor}
      <ConfirmDialog question={archiving && `Archive ${archiving.name}? It keeps its days. On the free version you can `
        + `restore it once you have fewer than ${FREE_ACTIVE_HABITS} active habits.`}
        confirmLabel="Archive" busy={saving} confirm={() => archiveReadOnly(archiving!)}
        cancel={() => setArchiving(null)} />
      <ChooseHabitsDialog toBe="working" habits={choosingWorking ? view.habits : null} save={keepWorking}
        onClose={() => setChoosingWorking(false)} />
      <OfferDialog open={offering} onClose={() => setOffering(false)} />
    </main>
  );
}

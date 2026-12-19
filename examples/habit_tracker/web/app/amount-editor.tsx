"use client";

import { useState, type CSSProperties, type FormEvent, type ReactNode } from "react";
import type { HabitLook } from "../lib/habits";
import type { AmountTracking, ShownDay } from "../lib/tracking";
import { amountText, percentOfGoal } from "./amount-text";
import { saveAmount, type NotStored } from "./check-in";
import { Refused } from "./client";
import { COLOUR_HEX, HabitIcon } from "./looks";
import { ModalDialog } from "./new-habit";
import { Stepper, stepped, typedNumber } from "./stepper";
import { dayText } from "./todays-habits";

// The amount editor (rule 5b; spec.md, "Build step 6", point 1; reference-flows.md, "The amount editor"): a dialog over
// the main screen or the history view for one day of a habit tracked by count or by measure. Nothing is stored until
// "Save", and the server judges what is sent. A save on its way can no longer be cancelled, so until its answer comes the
// editor stays open: the user is never left to think that an amount was cancelled which is then stored.

/** The day the editor is opened for: a habit's, with its amount as the page shows it. */
export type EditedDay = {
  habit: HabitLook & { tracking: AmountTracking };
  date: string;
  amount: number;
  isToday: boolean;
};

/**
 * The editor's form, starting from the day's amount. `save` sends the amount typed, with the amount the user was last
 * shown as the day's; it answers null once there is nothing more to show. While `saving`, neither "Save" nor "Cancel" can
 * be pressed.
 */
export function AmountForm({ day, save, saving, cancel }: {
  day: EditedDay;
  save: (amount: string, was: number) => Promise<NotStored | null>;
  saving: boolean;
  cancel: () => void;
}) {
  const { habit: { name, icon, colour, tracking }, date, isToday } = day;
  const [text, setText] = useState(String(day.amount));
  // What the user knows the day to hold: the amount the page showed, or a later one a refused save told them of.
  const [shown, setShown] = useState(day.amount);
  const [problem, setProblem] = useState<string | null>(null);
  const percent = percentOfGoal(tracking, Math.max(0, typedNumber(text)));

  function change(next: string) {
    setText(next);
    setProblem(null);
  }

  async function send(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (saving) return;
    setProblem(null);
    const refused = await save(text, shown);
    if (refused === null) return;
    if (refused.now !== undefined) setShown(refused.now);
    setProblem(refused.problem);
  }

  return (
    <form className="amount-editor" onSubmit={send} style={{ "--c": COLOUR_HEX[colour] } as CSSProperties}>
      <h2 id="amount-habit"><HabitIcon icon={icon} /> <span>{name}</span></h2>
      <p id="amount-day" className="amount-day">{isToday && "Today, "}{dayText(date, { withYear: true })}</p>
      <div className="field-label">
        <label htmlFor="amount">{tracking.mode === "count" ? "Total" : "Amount"}</label>
        {tracking.mode === "measure" && <span id="amount-unit">in {tracking.unit}</span>}
      </div>
      <Stepper id="amount" text={text} setText={change} least={0} minusLabel="Minus one" plusLabel="Add one"
        describedBy={`${tracking.mode === "measure" ? "amount-unit " : ""}amount-problem amount-progress`} first />
      <p id="amount-problem" className="problem" role="alert">{problem}</p>
      <div className="progress" role="progressbar" aria-label="Progress towards the goal" aria-valuemin={0}
        aria-valuemax={100} aria-valuenow={Math.min(100, percent)}
        aria-valuetext={`${percent}% of the goal of ${amountText(tracking, tracking.goal)}`}>
        <span style={{ width: `${Math.min(100, percent)}%` }} />
      </div>
      <p id="amount-progress" className="progress-text">
        {percent}% of the goal of {amountText(tracking, tracking.goal)}
      </p>
      <div className="shortcuts">
        <button type="button" onClick={() => change(stepped(text, 5, 0))}>Add five</button>
        <button type="button" onClick={() => change(String(tracking.goal))}>Set to the goal</button>
        <button type="button" onClick={() => change("0")}>Return to 0</button>
      </div>
      <div className="actions">
        <button type="button" disabled={saving} onClick={cancel}>Cancel</button>
        <button type="submit" className="primary" disabled={saving}>Save</button>
      </div>
    </form>
  );
}

/**
 * The amount editor of a page: `open` opens it for a day, and `editor` is the dialog, for the page to render. `load`
 * loads the page's view again after a save, and `show` is given that view. `say` shows a short message on the page, and
 * `signedOut` is called when the sign-in has ended.
 */
export function useAmountEditor<View extends { today: string; habits: { id: string; days: ShownDay[] }[] }>(
  { load, show, say, signedOut }: {
    load: () => Promise<View>;
    show: (view: View) => void;
    say: (message: string) => void;
    signedOut: () => void;
  },
): { open: (day: EditedDay) => void; editor: ReactNode } {
  const [day, setDay] = useState<EditedDay | null>(null);
  const [saving, setSaving] = useState(false);
  const close = () => setDay(null);

  async function save(edited: EditedDay, amount: string, was: number): Promise<NotStored | null> {
    const { habit, date, isToday } = edited;
    // Only the editor this save came from: should it have been closed all the same, one opened since stays open.
    const closeThis = () => setDay((open) => (open === edited ? null : open));
    setSaving(true);
    try {
      const answer = await saveAmount({ habitId: habit.id, tracking: habit.tracking, date, amount, was }, load);
      if (answer.view) show(answer.view);
      if (!answer.stored) return answer;
      closeThis();
      if (!answer.view) say("The amount was saved, but this page could not be loaded again. Reload it to see the amount.");
      // Left open past midnight: the amount is on the day the editor named, and the page now shows another today.
      else if (isToday && answer.view.today !== date) {
        say(`A new day has begun. The amount was saved for ${dayText(date, { withYear: false })}.`);
      }
      return null;
    } catch (error) {
      if (!(error instanceof Refused && error.status === 401)) throw error;
      closeThis();
      signedOut();
      return null;
    } finally {
      setSaving(false);
    }
  }

  return {
    open: setDay,
    editor: (
      <ModalDialog open={day !== null} titleId="amount-habit amount-day" locked={saving} onClose={close}>
        {day && <AmountForm day={day} save={(amount, was) => save(day, amount, was)} saving={saving} cancel={close} />}
      </ModalDialog>
    ),
  };
}

/** The EditedDay of `habit` on `day`, as a page's view gives both; null for a yes-or-no habit, whose days have no amount. */
export function editedDay(
  habit: HabitLook & { tracking: { mode: "yes-or-no" } | AmountTracking }, day: ShownDay, today: string,
): EditedDay | null {
  const { tracking } = habit;
  if (tracking.mode === "yes-or-no") return null;
  return { habit: { ...habit, tracking }, date: day.date, amount: day.amount ?? 0, isToday: day.date === today };
}

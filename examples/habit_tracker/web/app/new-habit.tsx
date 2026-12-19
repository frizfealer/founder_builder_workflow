"use client";

import { useEffect, useRef, useState, type CSSProperties, type FormEvent, type ReactNode } from "react";
import type { Category } from "../lib/categories";
import { COLOURS, DRAWN_ICONS, isDrawnIcon, type Colour, type DrawnIcon, type Icon } from "../lib/habit-looks";
import type { Mode, OnTap, Tracking } from "../lib/tracking";
import { CategoryChoice, type AddCategory } from "./categories";
import { COLOUR_HEX, HabitIcon } from "./looks";
import { Stepper } from "./stepper";

// The form of a habit's name, how it is tracked, its colour and icon, one of ours or an emoji the user types, and its
// categories, in a dialog: here it creates a habit (use case 1; spec.md, "Build step 3, slice 1", answer 5), and
// app/edit-habit.tsx edits one with it (use case 6). The mode a habit is tracked in is chosen only when it is created
// (rule 5c); the mode's settings also change later (spec.md, "Build step 6"). The same form
// creates a category (use case 13; spec.md, "Build step 3, slice 5", point 1). It checks nothing itself: the server
// judges the name and the choices, and the form shows why it refused.

/** How the form asks a habit to be tracked; the goal as it was typed, for the server to judge. */
export type TrackingAsked =
  | { mode: "yes-or-no" }
  | { mode: "count"; goal: string; onTap: OnTap }
  | { mode: "measure"; goal: string; unit: string };

/** How a habit is tracked, as the form starts from it. */
export function trackingToAsk(tracking: Tracking): TrackingAsked {
  return tracking.mode === "yes-or-no" ? tracking : { ...tracking, goal: String(tracking.goal) };
}

/** A habit as the form asks for it; `categories` are the names of its categories. */
export type HabitAsked = {
  name: string; colour: Colour; icon: Icon; tracking: TrackingAsked; categories: string[];
};

/** What the form offers of categories: every category a habit can be put in, and how a new one is added. */
export type CategoryChoices = { categories: Category[]; add: AddCategory };

const FIRST_ICON = Object.keys(DRAWN_ICONS)[0] as DrawnIcon;

const capitalised = (word: string) => word[0].toUpperCase() + word.slice(1);

const MODE_LABELS: Record<Mode, string> = { "yes-or-no": "Yes or no", count: "Count", measure: "Measure" };
const ON_TAP_LABELS: Record<OnTap, string> = { "add-one": "Add one", "enter-total": "Enter total" };

/** A group of radio buttons named `legend`, one per entry of `labels`, each shown as a chip. */
function ChipChoice<Value extends string>({ legend, name, labels, chosen, choose }: {
  legend: string;
  name: string;
  labels: Record<Value, string>;
  chosen: Value;
  choose: (value: Value) => void;
}) {
  return (
    <fieldset className="tracking-choice">
      <legend>{legend}</legend>
      <div className="chips">
        {(Object.entries(labels) as [Value, string][]).map(([value, label]) => (
          <label key={value} className="chip">
            <input type="radio" name={name} value={value} checked={chosen === value} onChange={() => choose(value)} />
            <span>{label}</span>
          </label>
        ))}
      </div>
    </fieldset>
  );
}

/** How the habit is tracked: the settings of its mode and, with `chooseMode`, the choice of the mode. */
function TrackingChoice({ start, chooseMode, setTracking }: {
  start: TrackingAsked;
  chooseMode: boolean;
  setTracking: (tracking: TrackingAsked) => void;
}) {
  const [fields, setFields] = useState({ goal: "", unit: "", onTap: "add-one" as OnTap, ...start });

  // Every field is kept while the mode is changed to and fro; only the chosen mode's are asked.
  function change(part: Partial<typeof fields>) {
    const next = { ...fields, ...part };
    const { mode, goal, unit, onTap } = next;
    setFields(next);
    setTracking(mode === "count" ? { mode, goal, onTap } : mode === "measure" ? { mode, goal, unit } : { mode });
  }

  return (
    <>
      {chooseMode && (
        <ChipChoice legend="Tracking" name="tracking" labels={MODE_LABELS} chosen={fields.mode}
          choose={(mode) => change({ mode })} />
      )}
      {fields.mode === "measure" && (
        <div className="field">
          <label className="field-label" htmlFor="habit-unit">Unit</label>
          <input id="habit-unit" autoComplete="off" value={fields.unit} placeholder="km, minutes, pages"
            onChange={(event) => change({ unit: event.target.value })} />
        </div>
      )}
      {fields.mode !== "yes-or-no" && (
        <div className="field">
          <label className="field-label" htmlFor="habit-goal">Daily goal</label>
          <Stepper id="habit-goal" text={fields.goal} setText={(goal) => change({ goal })} least={1}
            minusLabel="Lower the goal by one" plusLabel="Raise the goal by one" describedBy="habit-goal-note" />
          <p id="habit-goal-note" className="note">A day is done once its amount reaches the goal.</p>
        </div>
      )}
      {fields.mode === "count" && (
        <ChipChoice legend="On tap" name="on-tap" labels={ON_TAP_LABELS} chosen={fields.onTap}
          choose={(onTap) => change({ onTap })} />
      )}
    </>
  );
}

/**
 * A modal dialog named by the heading whose id is `titleId`, or by several elements, their ids with spaces between, shown
 * while `open`. What it holds is made anew at each opening, so it starts from what it is given; showModal() puts the
 * focus on its first control, as a form's first field, or on the one with the attribute `autofocus`. `onClose` is called each time the dialog closes: when the user closes it, and also when `open` turns false, as after a
 * habit is created. While `locked`, the Escape key and a phone's back gesture do not close it.
 */
export function ModalDialog({ open, titleId, locked = false, onClose, children }: {
  open: boolean;
  titleId: string;
  locked?: boolean;
  onClose: () => void;
  children: ReactNode;
}) {
  const dialog = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const shown = dialog.current!;
    if (open && !shown.open) shown.showModal();
    else if (!open && shown.open) shown.close();
  }, [open]);

  // `closedby` keeps it open in the browsers that know the attribute; where only `onCancel` is known, it does.
  return (
    <dialog ref={dialog} className="habit-dialog" aria-labelledby={titleId} closedby={locked ? "none" : undefined}
      onCancel={(event) => locked && event.preventDefault()} onClose={onClose}>
      {open && children}
    </dialog>
  );
}

/**
 * Answers the message to show in the form when the request was not done, or null when the form has nothing to show:
 * the server has taken the request, or the sign-in has ended and the page has left the form.
 */
export type FormAction = () => Promise<string | null>;

/**
 * The form, starting from `start`, under the heading `title`, offering `choices` of categories, and, with `chooseMode`,
 * the choice of how the habit is tracked. Its submit button,
 * `submitLabel`, sends the habit asked to `submit`; `more`, when given, is one more button, as "Archive", left of
 * "Cancel".
 */
export function HabitForm({ title, titleId, start, chooseMode = false, choices, submitLabel, submit, cancel, more }: {
  title: string;
  titleId: string;
  start: HabitAsked;
  chooseMode?: boolean;
  choices: CategoryChoices;
  submitLabel: string;
  submit: (habit: HabitAsked) => Promise<string | null>;
  cancel: () => void;
  more?: { label: string; act: FormAction };
}) {
  const [colour, setColour] = useState<Colour>(start.colour);
  const [icon, setIcon] = useState<Icon>(start.icon);
  const [tracking, setTracking] = useState<TrackingAsked>(start.tracking);
  const [categories, setCategories] = useState<string[]>(start.categories);
  const [problem, setProblem] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function run(action: FormAction) {
    // A problem shown earlier, such as a category "Add" refused, is not left to stand for this action's answer.
    setProblem(null);
    setBusy(true);
    const refused = await action();
    setBusy(false);
    setProblem(refused);
  }

  // The form is busy while a category is added too, so that the habit is not sent before its new category exists.
  async function addCategory(name: string) {
    setBusy(true);
    const answer = await choices.add(name);
    setBusy(false);
    return answer;
  }

  function send(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const name = String(new FormData(event.currentTarget).get("name") ?? "");
    run(() => submit({ name, colour, icon, tracking, categories }));
  }

  return (
    <form onSubmit={send} style={{ "--c": COLOUR_HEX[colour] } as CSSProperties}>
      <h2 id={titleId}>{title}</h2>
      <label className="field-label" htmlFor="habit-name">Name</label>
      <input id="habit-name" name="name" autoComplete="off" defaultValue={start.name} />
      <TrackingChoice start={start.tracking} chooseMode={chooseMode} setTracking={setTracking} />
      <fieldset>
        <legend>Colour</legend>
        <div className="choices">
          {COLOURS.map((choice) => (
            <label key={choice} className="choice swatch" title={capitalised(choice)}
              style={{ "--c": COLOUR_HEX[choice] } as CSSProperties}>
              <input type="radio" name="colour" value={choice} checked={colour === choice}
                onChange={() => setColour(choice)} />
              <span className="sr-only">{capitalised(choice)}</span>
            </label>
          ))}
        </div>
      </fieldset>
      <fieldset>
        <legend>Icon</legend>
        <div className="choices">
          {Object.entries(DRAWN_ICONS).map(([name, label]) => (
            <label key={name} className="choice" title={label}>
              <input type="radio" name="icon" value={name} checked={icon === name} onChange={() => setIcon(name)} />
              <HabitIcon icon={name} />
              <span className="sr-only">{label}</span>
            </label>
          ))}
        </div>
        <label className="field-label" htmlFor="habit-emoji">Or an emoji</label>
        <input id="habit-emoji" className="emoji-field" autoComplete="off" value={isDrawnIcon(icon) ? "" : icon}
          onChange={(event) => setIcon(event.target.value.trim() || FIRST_ICON)} />
      </fieldset>
      <CategoryChoice categories={choices.categories} chosen={categories} setChosen={setCategories} add={addCategory}
        busy={busy} showProblem={setProblem} />
      <p className="problem" role="alert">{problem}</p>
      <div className="actions">
        {more && (
          <button type="button" className="more" disabled={busy} onClick={() => run(more.act)}>{more.label}</button>
        )}
        <button type="button" onClick={cancel}>Cancel</button>
        <button type="submit" className="primary" disabled={busy}>{submitLabel}</button>
      </div>
    </form>
  );
}

/** The dialog "New habit", with yes or no and no category chosen; `create` answers as a FormAction does. */
export function NewHabitDialog({ open, choices, create, onClose }: {
  open: boolean;
  choices: CategoryChoices;
  create: (habit: HabitAsked) => Promise<string | null>;
  onClose: () => void;
}) {
  return (
    <ModalDialog open={open} titleId="new-habit-title" onClose={onClose}>
      <HabitForm title="New habit" titleId="new-habit-title"
        start={{ name: "", colour: COLOURS[0], icon: FIRST_ICON, tracking: { mode: "yes-or-no" }, categories: [] }}
        chooseMode choices={choices} submitLabel="Create" submit={create} cancel={onClose} />
    </ModalDialog>
  );
}

"use client";

import { useEffect, useRef, useState, type CSSProperties, type FormEvent, type ReactNode } from "react";
import type { Category } from "../lib/categories";
import { COLOURS, DRAWN_ICONS, isDrawnIcon, type Colour, type DrawnIcon, type Icon } from "../lib/habit-looks";
import { CategoryChoice, type AddCategory } from "./categories";
import { COLOUR_HEX, HabitIcon } from "./looks";

// The form of a habit's name, colour and icon, one of ours or an emoji the user types, and its categories, in a dialog:
// here it creates a habit (use case 1; spec.md, "Build step 3, slice 1", answer 5), and app/edit-habit.tsx edits one
// with it (use case 6). The same form creates a category (use case 13; spec.md, "Build step 3, slice 5", point 1). It
// checks nothing itself: the server judges the name and the choices, and the form shows why it refused.

/** A habit as the form asks for it; `categories` are the names of its categories. */
export type HabitAsked = { name: string; colour: Colour; icon: Icon; categories: string[] };

/** What the form offers of categories: every category a habit can be put in, and how a new one is added. */
export type CategoryChoices = { categories: Category[]; add: AddCategory };

const FIRST_ICON = Object.keys(DRAWN_ICONS)[0] as DrawnIcon;

const capitalised = (word: string) => word[0].toUpperCase() + word.slice(1);

/**
 * A modal dialog named by the heading whose id is `titleId`, shown while `open`. What it holds is made anew at each
 * opening, so it starts from what it is given; showModal() puts the focus on its first control, as a form's first field.
 * `onClose` is called each time the dialog closes: when the user closes it, and also when `open` turns false, as after a
 * habit is created.
 */
export function ModalDialog({ open, titleId, onClose, children }: {
  open: boolean;
  titleId: string;
  onClose: () => void;
  children: ReactNode;
}) {
  const dialog = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const shown = dialog.current!;
    if (open && !shown.open) shown.showModal();
    else if (!open && shown.open) shown.close();
  }, [open]);

  return (
    <dialog ref={dialog} className="habit-dialog" aria-labelledby={titleId} onClose={onClose}>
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
 * The form, starting from `start`, under the heading `title`, offering `choices` of categories. Its submit button,
 * `submitLabel`, sends the habit asked to `submit`; `more`, when given, is one more button, as "Archive", left of
 * "Cancel".
 */
export function HabitForm({ title, titleId, start, choices, submitLabel, submit, cancel, more }: {
  title: string;
  titleId: string;
  start: HabitAsked;
  choices: CategoryChoices;
  submitLabel: string;
  submit: (habit: HabitAsked) => Promise<string | null>;
  cancel: () => void;
  more?: { label: string; act: FormAction };
}) {
  const [colour, setColour] = useState<Colour>(start.colour);
  const [icon, setIcon] = useState<Icon>(start.icon);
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
    run(() => submit({ name, colour, icon, categories }));
  }

  return (
    <form onSubmit={send} style={{ "--c": COLOUR_HEX[colour] } as CSSProperties}>
      <h2 id={titleId}>{title}</h2>
      <label className="field-label" htmlFor="habit-name">Name</label>
      <input id="habit-name" name="name" autoComplete="off" defaultValue={start.name} />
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

/** The dialog "New habit", with no category chosen; `create` answers as a FormAction does. */
export function NewHabitDialog({ open, choices, create, onClose }: {
  open: boolean;
  choices: CategoryChoices;
  create: (habit: HabitAsked) => Promise<string | null>;
  onClose: () => void;
}) {
  return (
    <ModalDialog open={open} titleId="new-habit-title" onClose={onClose}>
      <HabitForm title="New habit" titleId="new-habit-title"
        start={{ name: "", colour: COLOURS[0], icon: FIRST_ICON, categories: [] }} choices={choices}
        submitLabel="Create" submit={create} cancel={onClose} />
    </ModalDialog>
  );
}

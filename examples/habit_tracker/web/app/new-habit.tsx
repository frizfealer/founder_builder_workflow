"use client";

import { useEffect, useRef, useState, type CSSProperties, type FormEvent } from "react";
import { COLOURS, DRAWN_ICONS, isDrawnIcon, type Colour, type DrawnIcon, type Icon } from "../lib/habit-looks";
import { COLOUR_HEX, HabitIcon } from "./looks";

// The form that creates a habit (use case 1): a name, a choice of colour and of icon, one of ours or an emoji the user
// types, and "Create" (spec.md, "Build step 3, slice 1", answer 5). It checks nothing itself: the server judges the
// name and the choices, and the form shows why it refused.

/** What the form asks the server to create. */
export type HabitAsked = { name: string; colour: Colour; icon: Icon };

const FIRST_ICON = Object.keys(DRAWN_ICONS)[0] as DrawnIcon;

const capitalised = (word: string) => word[0].toUpperCase() + word.slice(1);

/**
 * A modal dialog, shown while `open`, which starts empty each time it opens. `create` answers null once the habit is
 * created, or the message to show when it was not; `onClose` is called when the user closes the dialog.
 */
export function NewHabitDialog({ open, create, onClose }: {
  open: boolean;
  create: (habit: HabitAsked) => Promise<string | null>;
  onClose: () => void;
}) {
  const dialog = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const shown = dialog.current!;
    if (open && !shown.open) shown.showModal();
    else if (!open && shown.open) shown.close();
  }, [open]);

  // The form is made anew at each opening, so it starts empty; showModal() puts the focus on its first field, the name.
  return (
    <dialog ref={dialog} className="new-habit" aria-labelledby="new-habit-title" onClose={onClose}>
      {open && <NewHabitForm create={create} cancel={onClose} />}
    </dialog>
  );
}

function NewHabitForm({ create, cancel }: { create: (habit: HabitAsked) => Promise<string | null>; cancel: () => void }) {
  const [colour, setColour] = useState<Colour>(COLOURS[0]);
  const [icon, setIcon] = useState<Icon>(FIRST_ICON);
  const [problem, setProblem] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const name = String(new FormData(event.currentTarget).get("name") ?? "");
    setBusy(true);
    const refused = await create({ name, colour, icon });
    setBusy(false);
    setProblem(refused);
  }

  return (
    <form onSubmit={submit} style={{ "--c": COLOUR_HEX[colour] } as CSSProperties}>
      <h2 id="new-habit-title">New habit</h2>
      <label className="field-label" htmlFor="habit-name">Name</label>
      <input id="habit-name" name="name" autoComplete="off" />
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
      <p className="problem" role="alert">{problem}</p>
      <div className="actions">
        <button type="button" onClick={cancel}>Cancel</button>
        <button type="submit" className="primary" disabled={busy}>Create</button>
      </div>
    </form>
  );
}

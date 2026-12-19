"use client";

import { useState, type CSSProperties } from "react";
import { FREE_ACTIVE_HABITS } from "../lib/full-version";
import type { ActiveChoice, HabitLook } from "../lib/habits";
import { COLOUR_HEX, HabitIcon } from "./looks";
import { ModalDialog } from "./new-habit";

// The list to choose FREE_ACTIVE_HABITS habits from, for either choice the free version asks of a user: which stay active
// when one more is restored (rule 8), or which keep working when a payment has ended (rule 7). No habit is chosen at
// first, so that none is archived or made read-only that the user did not leave out.

const WORDS = {
  active: {
    title: `Choose which ${FREE_ACTIVE_HABITS} habits stay active`,
    others: "The others are archived. Every habit keeps its days.",
  },
  working: {
    title: `Choose which ${FREE_ACTIVE_HABITS} habits keep working`,
    others: "The others are read-only until you pay or archive some. Every habit keeps its days.",
  },
};

/**
 * Shown while `habits`, those to choose from, are given. The habits chosen stay or keep what `toBe` says. `save` sends the choice and answers as a FormAction does.
 * `onClose` is called each time the dialog closes, as ModalDialog's is.
 */
export function ChooseHabitsDialog({ toBe, habits, save, onClose }: {
  toBe: keyof typeof WORDS;
  habits: HabitLook[] | null;
  save: (choice: ActiveChoice) => Promise<string | null>;
  onClose: () => void;
}) {
  return (
    <ModalDialog open={habits !== null} titleId="choose-habits-title" onClose={onClose}>
      {habits && <ChooseHabits words={WORDS[toBe]} habits={habits} save={save} cancel={onClose} />}
    </ModalDialog>
  );
}

function ChooseHabits({ words, habits, save, cancel }: {
  words: { title: string; others: string };
  habits: HabitLook[];
  save: (choice: ActiveChoice) => Promise<string | null>;
  cancel: () => void;
}) {
  const [chosen, setChosen] = useState<ReadonlySet<string>>(new Set());
  const [problem, setProblem] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const complete = chosen.size === FREE_ACTIVE_HABITS;

  function toggle(habitId: string) {
    const next = new Set(chosen);
    if (!next.delete(habitId)) next.add(habitId);
    setChosen(next);
  }

  async function send() {
    setProblem(null);
    setBusy(true);
    const ids = habits.map((habit) => habit.id);
    const refused = await save({
      chosen: ids.filter((id) => chosen.has(id)), others: ids.filter((id) => !chosen.has(id)),
    });
    setBusy(false);
    setProblem(refused);
  }

  return (
    <>
      <h2 id="choose-habits-title">{words.title}</h2>
      <p>{words.others}</p>
      <ul className="habit-choices" aria-label="Habits to choose from">
        {habits.map((habit) => (
          <li key={habit.id} style={{ "--c": COLOUR_HEX[habit.colour] } as CSSProperties}>
            <label>
              <input type="checkbox" checked={chosen.has(habit.id)} disabled={busy} onChange={() => toggle(habit.id)} />
              <HabitIcon icon={habit.icon} />
              <span>{habit.name}</span>
            </label>
          </li>
        ))}
      </ul>
      <p>{chosen.size} of {FREE_ACTIVE_HABITS} chosen</p>
      <p className="problem" role="alert">{problem}</p>
      <div className="actions">
        <button type="button" onClick={cancel}>Cancel</button>
        <button type="button" className={complete ? "primary" : "primary incomplete"} disabled={busy || !complete}
          onClick={send}>Keep these {FREE_ACTIVE_HABITS}</button>
      </div>
    </>
  );
}

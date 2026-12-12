import type { CSSProperties, ReactNode } from "react";
import type { HabitDays } from "../lib/habits";
import { COLOUR_HEX, HabitIcon } from "./looks";

// The body of the page at / (app/page.tsx) once the server has answered: the list of today's habits in the look of
// version A, or, with no habit, the invitation to create one (use case 3). Kept apart from the page so that the
// product's tests can render it without a browser (tests/todays-habits.test.ts).

/** The headline, "Monday 2 March" for "2026-03-02", or with its year, "Monday 2 March 2026". */
export function dayText(day: string, { withYear }: { withYear: boolean }): string {
  const parts = new Intl.DateTimeFormat("en-GB", {
    weekday: "long", day: "numeric", month: "long", year: "numeric", timeZone: "UTC",
  }).formatToParts(new Date(`${day}T00:00:00Z`));
  const part = (type: string) => parts.find((p) => p.type === type)!.value;
  const text = `${part("weekday")} ${part("day")} ${part("month")}`;
  return withYear ? `${text} ${part("year")}` : text;
}

export const doneToday = (habit: HabitDays) => habit.days[habit.days.length - 1].done;

/**
 * The list of today's habits, each row's button calling `tap` with the habit and whether it is now done; or, when
 * `habits` is empty, the invitation to create one, with `newHabitButton` as the way to create it.
 */
export function TodaysHabits({ habits, saving, tap, newHabitButton }: {
  habits: HabitDays[];
  saving: boolean;
  tap: (habitId: string, done: boolean) => void;
  newHabitButton: ReactNode;
}) {
  if (habits.length === 0) {
    return (
      <section className="invitation" aria-labelledby="invitation-title">
        <h2 id="invitation-title">Start your first habit</h2>
        <p>Create a habit with a name, a colour and an icon, then tap its circle here on each day you do it.</p>
        {newHabitButton}
      </section>
    );
  }
  return (
    <>
      <ul className="habits" aria-label="Today's habits">
        {habits.map((habit) => (
          <HabitRow key={habit.id} habit={habit} done={doneToday(habit)} saving={saving}
            tap={() => tap(habit.id, !doneToday(habit))} />
        ))}
      </ul>
      <p className="foot">
        Each bar is one week of the last {habits[0].weeks.length}, from Monday: the taller, the more days done.
      </p>
    </>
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

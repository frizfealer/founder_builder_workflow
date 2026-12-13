import type { CSSProperties, ReactNode } from "react";
import type { HabitDays } from "../lib/habits";
import type { Streaks } from "../lib/streaks";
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

/** "8 Dec" for "2025-12-08". */
const shortDate = (day: string) =>
  new Intl.DateTimeFormat("en-GB", { day: "numeric", month: "short", timeZone: "UTC" })
    .format(new Date(`${day}T00:00:00Z`));

export const doneToday = (habit: HabitDays) => habit.days[habit.days.length - 1].done;

/**
 * The current and the best streak side by side, in version A's words: "4 days in a row, best run 5", or, for a current
 * streak of 0, "Not kept yesterday, best run 3", where the 0 is given to screen readers only (spec.md, "Build step 3,
 * slice 3", points 1 and 2). So the line's text always holds "<n> day(s) in a row, best run <m>".
 */
function StreakLine({ streak: { current, best } }: { streak: Streaks }) {
  if (current > 0) {
    return <p className="streak">{`${current} ${current === 1 ? "day" : "days"} in a row, best run ${best}`}</p>;
  }
  return (
    <p className="streak">Not kept yesterday<span className="sr-only">: 0 days in a row</span>{`, best run ${best}`}</p>
  );
}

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

function HabitRow({ habit, done, saving, tap }: { habit: HabitDays; done: boolean; saving: boolean; tap: () => void }) {
  return (
    <li className="habit" style={{ "--c": COLOUR_HEX[habit.colour] } as CSSProperties}>
      <button type="button" className="check" aria-pressed={done} aria-label={habit.name} disabled={saving}
        onClick={tap} />
      <div className="habit-text">
        <div className="habit-name">
          <HabitIcon icon={habit.icon} named />
          <span>{habit.name}</span>
          <span className="sr-only">{done ? "Done today" : "Not done today"}</span>
        </div>
        <StreakLine streak={habit.streak} />
      </div>
      <div className="weeks-column">
        <div className="weeks" role="img" aria-label={
          `Days done in each of the last ${habit.weeks.length} weeks, oldest first: ` +
          habit.weeks.map((week) => week.done).join(", ")}>
          {habit.weeks.map((week) => (
            <span key={week.start} className={week.done === 0 ? "week none" : "week"}
              style={week.done === 0 ? undefined : { height: `${(100 * week.done) / 7}%` }} />
          ))}
        </div>
        <div className="week-dates" aria-hidden="true">
          <span>{shortDate(habit.weeks[0].start)}</span>
          <span>this week</span>
        </div>
      </div>
      <ul className="sr-only" aria-label={`${habit.name}, the last ${habit.days.length} days`}>
        {habit.days.map((day) => (
          <li key={day.date}>{dayText(day.date, { withYear: true })}: {day.done ? "done" : "not done"}</li>
        ))}
      </ul>
    </li>
  );
}

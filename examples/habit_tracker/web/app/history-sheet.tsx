import type { CSSProperties } from "react";
import type { HistoryView } from "../lib/habits";
import { isPartlyFilled, type ShownDay } from "../lib/tracking";
import { dayAmountText } from "./amount-text";
import { COLOUR_HEX } from "./looks";
import { dayText } from "./todays-habits";

// The body of the history view (app/history/page.tsx) once the server has answered: the sheet in the look of version
// B of the prototype (prototype/version-b.png; spec.md, "Build step 3, slice 2", points 3 and 6). Habits down the side
// and the days across; above them the dates and a bar per day for how many habits were done that day; on the right
// each habit's share of the days shown that are done. Kept apart from the page so that the product's tests can render it
// without a browser (tests/history-sheet.test.ts).

/** Columns a month's name may need before the next month's name: a month starting closer to it hides it. */
const MONTH_NAME_COLUMNS = 7;

const monthName = (date: string, withYear: boolean) =>
  new Intl.DateTimeFormat("en-GB", { month: "short", ...(withYear ? { year: "numeric" } : {}), timeZone: "UTC" })
    .format(new Date(`${date}T00:00:00Z`));

const dayOfMonth = (date: string) => Number(date.slice(8, 10));
const isMonday = (date: string) => new Date(`${date}T00:00:00Z`).getUTCDay() === 1;

/**
 * The month names across the top: one where each month starts, and one over the first day shown unless a month starts
 * within MONTH_NAME_COLUMNS of it. The first name shown and each January's carry the year.
 */
function monthNames(dates: string[]): (string | null)[] {
  const starts = dates.map((date, i) => dayOfMonth(date) === 1 || i === 0);
  const firstStart = dates.findIndex((date, i) => i > 0 && dayOfMonth(date) === 1);
  if (firstStart > 0 && firstStart < MONTH_NAME_COLUMNS) starts[0] = false;
  let named = false;
  return dates.map((date, i) => {
    if (!starts[i]) return null;
    const withYear = !named || date.slice(5, 7) === "01";
    named = true;
    return monthName(date, withYear);
  });
}

/**
 * The sheet of one page of the history view. A tap on a day calls `tap` with the habit and the day. A day of a habit
 * tracked by count or by measure also gives its amount where its full date is given, and says when it is partly filled
 * (rule 5a). A read-only habit's row says so, and its days take no tap (rule 7). With no habit, a line points to the
 * main screen, where a habit is created.
 */
export function HistorySheet({ view, saving, tap }: {
  view: HistoryView;
  saving: boolean;
  tap: (habit: HistoryView["habits"][number], day: ShownDay) => void;
}) {
  if (view.habits.length === 0) {
    return <p className="history-empty">No habit yet. Create one on the main screen, under &ldquo;Today&rdquo;.</p>;
  }
  const dates = view.habits[0].days.map((day) => day.date);
  const doneOn = dates.map((_, i) => view.habits.filter((habit) => habit.days[i].done).length);
  const months = monthNames(dates);
  const column = (i: number): CSSProperties => ({ gridColumn: i + 2 });
  return (
    <div className="sheet-wrap">
      <div className="sheet" style={{ "--days": dates.length } as CSSProperties}>
        {view.last === view.today && (
          <div className="sheet-row sheet-dates" aria-hidden="true">
            <span className="today-label" style={column(dates.length - 1)}>Today</span>
          </div>
        )}
        <div className="sheet-row sheet-dates" aria-hidden="true">
          {months.map((name, i) => name && <span key={dates[i]} style={column(i)}>{name}</span>)}
          <span className="share-head" style={column(dates.length)}>Done</span>
        </div>
        <div className="sheet-row sheet-dates" aria-hidden="true">
          {dates.map((date, i) => isMonday(date) && <span key={date} style={column(i)}>{dayOfMonth(date)}</span>)}
        </div>
        <div className="sheet-row sheet-totals" role="img"
          aria-label={`Habits done each day, oldest first: ${doneOn.join(", ")}`}>
          <span className="sheet-name sheet-label">Habits done</span>
          {doneOn.map((count, i) => (
            <span key={dates[i]} className="total"
              title={`${dayText(dates[i], { withYear: true })}: ${count} of ${view.habits.length}`}>
              <span style={{ height: count === 0 ? "1px" : `${(100 * count) / view.habits.length}%` }} />
            </span>
          ))}
        </div>
        {view.habits.map((habit) => {
          const done = habit.days.filter((day) => day.done).length;
          return (
            <div key={habit.id} className={habit.readOnly ? "sheet-row habit-row read-only" : "sheet-row habit-row"} role="group" aria-label={habit.name}
              style={{ "--c": COLOUR_HEX[habit.colour] } as CSSProperties}>
              <span className="sheet-name">
                <span className="swatch" />
                <span>{habit.name}{habit.readOnly && <span className="read-only-mark">Read-only</span>}</span>
              </span>
              {habit.days.map((day) => {
                const date = dayText(day.date, { withYear: true });
                const { tracking } = habit;
                const classes = ["day", day.done ? "done" : isPartlyFilled(day) ? "partly-filled" : "not-done"];
                if (isMonday(day.date)) classes.push("monday");
                if (day.date === view.today) classes.push("today");
                return (
                  <button key={day.date} type="button" className={classes.join(" ")} aria-pressed={day.done}
                    aria-label={`${habit.name}, ${date}`} disabled={saving || habit.readOnly}
                    title={tracking.mode === "yes-or-no" ? date : `${date}: ${dayAmountText(tracking, day)}`}
                    aria-haspopup={tracking.mode === "yes-or-no" ? undefined : "dialog"}
                    onClick={() => tap(habit, day)} />
                );
              })}
              <span className="share">
                {Math.round((100 * done) / habit.days.length)}%<span className="sr-only"> of these days done</span>
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
}

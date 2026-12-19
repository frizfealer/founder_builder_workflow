import {
  useEffect, useRef, useState, type CSSProperties, type KeyboardEvent, type PointerEvent, type ReactNode,
} from "react";
import type { HabitDays } from "../lib/habits";
import type { Streaks } from "../lib/streaks";
import { isPartlyFilled, tapOpensEditor, type AmountTracking, type ShownDay } from "../lib/tracking";
import { dayAmountText, ofGoalText, percentOfGoal } from "./amount-text";
import { COLOUR_HEX, HabitIcon } from "./looks";

// The body of the page at / (app/page.tsx) once the server has answered: the list of today's habits in the look of
// version A, or, with no habit, the invitation to create one (use case 3). Kept apart from the page so that the
// product's tests can render it without a browser (tests/todays-habits.test.ts). Each row also has a handle that moves
// the habit in the list, by dragging or by the arrow keys, and a button "Edit" (spec.md, "Build step 3, slice 4",
// points 1 and 4). The row of a habit tracked by count or by measure also shows today's amount, its round button's ring
// fills with it, and a button opens the amount editor whatever a tap does (rules 5a and 5b). A read-only habit's row
// says so, and its button does not take a tap (rule 7).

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

export const dayOfToday = (habit: HabitDays) => habit.days[habit.days.length - 1];
export const doneToday = (habit: HabitDays) => dayOfToday(habit).done;

/** The least of the ring, in percent, that a partly filled day fills: less is too short a stroke to see. */
const LEAST_FILL = 8;

/** How much of a round button's ring the day fills, in percent: its progress, but always a part that can be seen. */
function ringFill(tracking: AmountTracking, day: ShownDay): number {
  const percent = Math.min(100, percentOfGoal(tracking, day.amount ?? 0));
  return isPartlyFilled(day) ? Math.max(LEAST_FILL, percent) : percent;
}

/**
 * spec.md, "Build step 3, slice 3", points 1 and 2. The scenarios' step code reads both numbers from this line's text
 * with one regular expression, which test-handover.md ("Where the page shows them") gives: a change to the words breaks
 * it.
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
 * A drag of a habit's handle under way: the order of the list as it began, the middle of each row then, and the order
 * shown while the drag lasts.
 */
type Drag = { habitId: string; from: string[]; middles: Map<string, number>; order: string[] };

/** `order` with `habitId` taken out and put back at `place`, counted among the others. */
function moved(order: string[], habitId: string, place: number): string[] {
  const others = order.filter((id) => id !== habitId);
  return [...others.slice(0, place), habitId, ...others.slice(place)];
}

const sameOrder = (a: string[], b: string[]) => a.join() === b.join();

/**
 * The list of today's habits, each row's button calling `tap` with the habit, or `enterAmount` when a tap opens the
 * amount editor, as the button beside a habit's amount always does; its "Edit"
 * calling `edit` with the habit, or its "Archive", which only a read-only habit has, `archive`, and its handle
 * calling `reorder` with every habit's id in the new order when a drag ends in an order other than the one it began in,
 * or when an arrow key moves the habit one place, which it does not past the top or the bottom of the list; or, when `habits` is empty, the invitation to create one, with
 * `newHabitButton` as the way to create it. While `saving`, a row's buttons and its handle do nothing; the handle is
 * marked disabled (aria-disabled) and not made so, so that it keeps the focus.
 */
export function TodaysHabits({ habits, saving, tap, enterAmount, edit, archive, reorder, newHabitButton }: {
  habits: HabitDays[];
  saving: boolean;
  tap: (habit: HabitDays) => void;
  enterAmount: (habit: HabitDays) => void;
  edit: (habit: HabitDays) => void;
  archive: (habit: HabitDays) => void;
  reorder: (habitIds: string[]) => void;
  newHabitButton: ReactNode;
}) {
  const [drag, setDragShown] = useState<Drag | null>(null);
  // The same drag, and `reorder`, as the window's listeners read them while the drag lasts.
  const dragNow = useRef<Drag | null>(null);
  const reorderNow = useRef(reorder);
  reorderNow.current = reorder;
  const list = useRef<HTMLUListElement>(null);
  // The habit whose handle keeps the focus once a move by the keyboard has been drawn: React may redraw its row anew.
  const focusAfterMove = useRef<string | null>(null);
  const order = habits.map((habit) => habit.id);

  function setDrag(next: Drag | null) {
    dragNow.current = next;
    setDragShown(next);
  }

  useEffect(() => {
    if (focusAfterMove.current === null) return;
    list.current?.querySelector<HTMLElement>(`[data-handle="${focusAfterMove.current}"]`)?.focus();
    focusAfterMove.current = null;
  }, [habits]);

  // While a drag lasts, the pointer is followed on the whole window, wherever the moving rows put the handle.
  const dragging = drag !== null;
  useEffect(() => {
    if (!dragging) return;
    const follow = (event: globalThis.PointerEvent) => {
      const current = dragNow.current!;
      const above = [...current.middles].filter(([id, middle]) => id !== current.habitId && middle < event.pageY);
      const place = above.length;
      const order = moved(current.order, current.habitId, place);
      if (!sameOrder(order, current.order)) setDrag({ ...current, order });
    };
    const drop = () => {
      const { from, order } = dragNow.current!;
      setDrag(null);
      if (!sameOrder(order, from)) reorderNow.current(order);
    };
    const cancel = () => setDrag(null);
    window.addEventListener("pointermove", follow);
    window.addEventListener("pointerup", drop);
    window.addEventListener("pointercancel", cancel);
    return () => {
      window.removeEventListener("pointermove", follow);
      window.removeEventListener("pointerup", drop);
      window.removeEventListener("pointercancel", cancel);
    };
  }, [dragging]);

  if (habits.length === 0) {
    return (
      <section className="invitation" aria-labelledby="invitation-title">
        <h2 id="invitation-title">Start your first habit</h2>
        <p>Create a habit with a name, a colour and an icon, then tap its circle here on each day you do it.</p>
        {newHabitButton}
      </section>
    );
  }

  function startDrag(habitId: string, event: PointerEvent<HTMLButtonElement>) {
    if (saving || event.button !== 0) return;
    event.preventDefault();
    const middles = new Map<string, number>();
    for (const row of list.current!.querySelectorAll<HTMLElement>("[data-habit]")) {
      const box = row.getBoundingClientRect();
      middles.set(row.dataset.habit!, box.top + window.scrollY + box.height / 2);
    }
    setDrag({ habitId, from: order, middles, order });
  }

  function moveByKey(habitId: string, event: KeyboardEvent<HTMLButtonElement>) {
    const step = { ArrowUp: -1, ArrowDown: 1 }[event.key];
    if (step === undefined) return;
    event.preventDefault();
    const place = order.indexOf(habitId) + step;
    if (saving || place < 0 || place >= order.length) return;
    focusAfterMove.current = habitId;
    reorder(moved(order, habitId, place));
  }

  const byId = new Map(habits.map((habit) => [habit.id, habit]));
  const shown = drag ? drag.order.map((id) => byId.get(id)!) : habits;
  return (
    <>
      <p id="move-hint" className="sr-only">
        Drag a habit by its handle, or press the up or down arrow key on the handle, to move it in the list.
      </p>
      <ul className="habits" aria-label="Today's habits" ref={list}>
        {shown.map((habit) => (
          <HabitRow key={habit.id} habit={habit} saving={saving} dragged={drag?.habitId === habit.id}
            tap={() => tap(habit)} enterAmount={() => enterAmount(habit)}
            edit={() => edit(habit)} archive={() => archive(habit)} startDrag={(event) => startDrag(habit.id, event)}
            moveByKey={(event) => moveByKey(habit.id, event)} />
        ))}
      </ul>
      <p className="foot">
        Each bar is one week of the last {habits[0].weeks.length}, from Monday: the taller, the more days done.
      </p>
    </>
  );
}

function HabitRow({ habit, saving, dragged, tap, enterAmount, edit, archive, startDrag, moveByKey }: {
  habit: HabitDays;
  saving: boolean;
  dragged: boolean;
  tap: () => void;
  enterAmount: () => void;
  edit: () => void;
  archive: () => void;
  startDrag: (event: PointerEvent<HTMLButtonElement>) => void;
  moveByKey: (event: KeyboardEvent<HTMLButtonElement>) => void;
}) {
  const { tracking } = habit;
  const today = dayOfToday(habit);
  const amountId = tracking.mode === "yes-or-no" ? null : `amount-${habit.id}`;
  const described = [amountId, habit.readOnly && `read-only-${habit.id}`].filter(Boolean).join(" ");
  const opensEditor = tapOpensEditor(tracking);
  const look = ["habit", habit.readOnly && "read-only", dragged && "dragged"].filter(Boolean).join(" ");
  return (
    <li className={look} data-habit={habit.id}
      style={{ "--c": COLOUR_HEX[habit.colour] } as CSSProperties}>
      <button type="button" className="handle" aria-label={`Move ${habit.name}`} aria-describedby="move-hint"
        aria-disabled={saving} data-handle={habit.id} onPointerDown={startDrag} onKeyDown={moveByKey}>
        <svg viewBox="0 0 12 20" aria-hidden="true">
          {[4, 10, 16].map((y) => [3, 9].map((x) => <circle key={`${x},${y}`} cx={x} cy={y} r="1.6" />))}
        </svg>
      </button>
      <button type="button" className={tracking.mode === "yes-or-no" ? "check" : "check ring"} aria-pressed={today.done}
        aria-label={habit.name} aria-describedby={described || undefined}
        aria-haspopup={opensEditor ? "dialog" : undefined} disabled={saving || habit.readOnly}
        style={tracking.mode === "yes-or-no" ? undefined
          : { "--filled": `${ringFill(tracking, today)}%` } as CSSProperties}
        onClick={opensEditor ? enterAmount : tap} />
      <div className="habit-text">
        <div className="habit-name">
          <HabitIcon icon={habit.icon} named />
          <span>{habit.name}</span>
          <span className="sr-only">{today.done ? "Done today" : "Not done today"}</span>
        </div>
        <StreakLine streak={habit.streak} />
        {habit.readOnly && <p id={`read-only-${habit.id}`} className="read-only-mark">Read-only</p>}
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
      {habit.readOnly ? (
        <button type="button" className="edit" aria-label={`Archive ${habit.name}`} disabled={saving} onClick={archive}>
          Archive
        </button>
      ) : (
        <button type="button" className="edit" aria-label={`Edit ${habit.name}`} disabled={saving} onClick={edit}>
          Edit
        </button>
      )}
      {tracking.mode !== "yes-or-no" && (
        <div className="habit-amount">
          <p id={amountId!}>
            <span>{ofGoalText(tracking, today.amount ?? 0)}</span>
            {isPartlyFilled(today) && <span className="sr-only">Partly filled today</span>}
          </p>
          {!habit.readOnly && (
            <button type="button" aria-haspopup="dialog" disabled={saving} onClick={enterAmount}
              aria-label={`${tracking.mode === "count" ? "Enter total" : "Enter amount"} of ${habit.name}`}>
              {tracking.mode === "count" ? "Enter total" : "Enter amount"}
            </button>
          )}
        </div>
      )}
      <ul className="sr-only" aria-label={`${habit.name}, the last ${habit.days.length} days`}>
        {habit.days.map((day) => (
          <li key={day.date}>
            <span>{dayText(day.date, { withYear: true })}: {day.done ? "done" : "not done"}</span>
            {/* The comma parts the two texts, and keeps today's amount above the only text that is the amount alone,
                by which the scenarios' step code finds it (test-handover.md, "The main screen"). */}
            {tracking.mode !== "yes-or-no" && <span>{`, ${dayAmountText(tracking, day)}`}</span>}
          </li>
        ))}
      </ul>
    </li>
  );
}

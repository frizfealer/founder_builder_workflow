import { dayAt, type Day } from "./days";
import { assertTestSwitchesAreOn } from "./test-switches";

// The Clock (architecture notes, AD-5): the one place the product reads time. Every rule that names "today" asks it.
//
// It can be moved only while the test switches work (lib/test-switches.ts), which a local or test run has and the live
// product never has. Once moved, it stays at that instant until moved again, so a test sees no time pass between its steps.
//
// Better Auth reads time from Date, not from here, to tell when a sign-in link or a sign-in has expired. So the first
// move also makes Date, in this server process, read this clock: a test that moves the clock 16 minutes on finds the
// sign-in link expired, as the owner would 16 minutes later. The live product never moves the clock, so there Date is
// untouched.

type ClockState = { movedTo: Date | null; RealDate: DateConstructor };

// Kept on globalThis because Next.js may load this module once per route, and every route must read one clock. The
// real Date is kept from the first load, before any move.
const shared = globalThis as typeof globalThis & { habitTrackerClock?: ClockState };
const state = (shared.habitTrackerClock ??= { movedTo: null, RealDate: Date });

/** The current instant: real time, unless a local or test run has moved the clock. */
export function now(): Date {
  return new state.RealDate((state.movedTo ?? new state.RealDate()).getTime());
}

/** Moves the clock to an instant, where it stays. Throws unless the test switches work. */
export function moveClockTo(instant: Date): void {
  assertTestSwitchesAreOn();
  state.movedTo = new state.RealDate(instant.getTime());
  if (globalThis.Date === state.RealDate) globalThis.Date = dateReadingTheClock(state.RealDate);
}

const INSTANT = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2}(\.\d+)?)?(Z|[+-]\d{2}:\d{2})$/;

/** The instant a test asks for, in ISO 8601 with its offset or Z, or undefined for anything else. */
export function instantFrom(text: unknown): Date | undefined {
  const instant = typeof text === "string" && INSTANT.test(text) ? new state.RealDate(text) : undefined;
  return instant === undefined || Number.isNaN(instant.getTime()) ? undefined : instant;
}

/** Today in a time zone: the day it is there now, a day ending at midnight there (spec.md, rule 1). */
export function today(timeZone: string): Day {
  return dayAt(now(), timeZone);
}

/** Date as it is, except that `new Date()`, `Date()` and `Date.now()` give the clock's instant. */
function dateReadingTheClock(RealDate: DateConstructor): DateConstructor {
  return new Proxy(RealDate, {
    construct: (target, args, newTarget) => Reflect.construct(target, args.length === 0 ? [now().getTime()] : args, newTarget),
    apply: () => now().toString(),
    get: (target, property, receiver) => (property === "now" ? () => now().getTime() : Reflect.get(target, property, receiver)),
  });
}

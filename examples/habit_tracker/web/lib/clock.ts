import { dayAt, type Day } from "./days";
import { assertTestSwitchesAreOn } from "./test-switches";

// The Clock (architecture notes, AD-5): the one place the product reads time. Every rule that names "today" asks it.
//
// It can be moved only while the test switches work (lib/test-switches.ts), which a local or test run has and the live
// product never has. Once moved, it stays at that instant until moved again, so a test sees no time pass between its steps.

// Kept on globalThis because Next.js may load this module once per route, and every route must read one clock.
const shared = globalThis as typeof globalThis & { habitTrackerClock?: { movedTo: Date | null } };
const state = (shared.habitTrackerClock ??= { movedTo: null });

/** The current instant: real time, unless a local or test run has moved the clock. */
export function now(): Date {
  return state.movedTo ?? new Date();
}

/** Moves the clock to an instant, where it stays. Throws unless the test switches work. */
export function moveClockTo(instant: Date): void {
  assertTestSwitchesAreOn();
  state.movedTo = instant;
}

/** Today in a time zone: the day it is there now, a day ending at midnight there (decisions.md, rule 1). */
export function today(timeZone: string): Day {
  return dayAt(now(), timeZone);
}

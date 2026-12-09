import { dayAt, type Day } from "./days";

// The Clock (architecture notes, AD-5): the one place the product reads time. Every rule that names "today" asks it.
//
// It can be moved only while the setting MOVABLE_SETTING is "on", which `npm run start:local` and the tests turn on
// and the live product never has. Should the setting be on in a Render service, where Render sets RENDER, every
// attempt to move the clock fails, and the clock reads real time. Once moved, it stays at that instant until moved again, so a test sees no time pass between its steps.

const MOVABLE_SETTING = "HABIT_TRACKER_MOVABLE_CLOCK";

// Kept on globalThis because Next.js may load this module once per route, and every route must read one clock.
const shared = globalThis as typeof globalThis & { habitTrackerClock?: { movedTo: Date | null } };
const state = (shared.habitTrackerClock ??= { movedTo: null });

/** Whether the clock can be moved. Throws when the setting is on in a Render service. */
export function clockIsMovable(): boolean {
  const on = process.env[MOVABLE_SETTING] === "on";
  if (on && process.env.RENDER) {
    throw new Error(`${MOVABLE_SETTING} is on in a Render service: the live product's clock never moves (AD-5)`);
  }
  return on;
}

/** The current instant: real time, unless a local or test run has moved the clock. */
export function now(): Date {
  return state.movedTo ?? new Date();
}

/** Moves the clock to an instant, where it stays. Throws unless clockIsMovable(). */
export function moveClockTo(instant: Date): void {
  if (!clockIsMovable()) throw new Error(`the clock cannot be moved: ${MOVABLE_SETTING} is not on`);
  state.movedTo = instant;
}

/** Today in a time zone: the day it is there now, a day ending at midnight there (decisions.md, rule 1). */
export function today(timeZone: string): Day {
  return dayAt(now(), timeZone);
}

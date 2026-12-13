// Givens and Whens of slice 3 of build step 3 (spec.md, "Build step 3, slice 3"): streaks, in
// features/05-streaks.feature and the scenario of features/04-past-days.feature that the slice built. A Given puts the
// account in its state through the HTTP API of test-handover.md; a When acts on the page as the user would. The Thens
// are in thens/streaks.ts, and so is the check that the Given "the current streak of <habit> is <n>" calls.
import { expect } from '@playwright/test';
import { setDoneOn } from './check-in.steps';
import { Given, When } from './fixtures';
import { daysAfter, daysBetween, type Day } from './parameters';
import type { Product } from './product';
import { expectCurrentStreak } from './thens/streaks';
import type { HabitTracker } from './tracker';

/** Every day from `first` to `last`, both included. */
function daysFromTo(first: Day, last: Day): Day[] {
  const count = daysBetween(first, last);
  if (count < 0) throw new Error(`${last.text} comes before ${first.text}`);
  return Array.from({ length: count + 1 }, (_, n) => daysAfter(first, n));
}

async function setDoneFromTo(product: Product, tracker: HabitTracker, habit: string, first: Day, last: Day, done: boolean) {
  for (const day of daysFromTo(first, last)) await setDoneOn(product, tracker, habit, day, done);
}

Given('the user has a yes-or-no habit {string} due every day', async ({ tracker }, habit: string) => {
  // Every habit is due every day in this step (test-handover.md, "Streaks").
  await tracker.api.createHabit(habit);
});

Given('{string} was done every day from {day} to {day}', async ({ product, tracker }, habit: string, first: Day, last: Day) => {
  await setDoneFromTo(product, tracker, habit, first, last, true);
});

Given('{string} was not done from {day} to {day}', async ({ product, tracker }, habit: string, first: Day, last: Day) => {
  await setDoneFromTo(product, tracker, habit, first, last, false);
});

Given('{string} is not done on {day} or today', async ({ product, tracker }, habit: string, day: Day) => {
  await setDoneOn(product, tracker, habit, day, false);
  await tracker.api.setDoneToday(habit, false);
});

Given('the current streak of {string} is {int}', async ({ tracker }, habit: string, current: number) => {
  // A state the Givens before it lead to, checked as anyone opening the habit tracker now sees it, so the user's tab
  // stays as it was.
  await tracker.lookAfresh((screen) => expectCurrentStreak(screen, habit, current));
});

When('the user sees the current streak of {string}', async ({ tracker }, habit: string) => {
  const screen = await tracker.mainScreen();
  await expect(screen.streakLine(habit), `the streak line of "${habit}"`).toBeVisible();
});

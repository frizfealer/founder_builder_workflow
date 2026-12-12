// Givens and Whens of slice 1 of build step 3 (spec.md, "Build step 3, slice 1"): creating habits, in
// features/01-create-habit.feature, and the main screen, in the scenarios of features/03-today-list-and-history.feature
// that the slice built. A Given puts the account in its state through the HTTP API of test-handover.md; a When acts on
// the page as the user would. The Thens are in thens/habits.ts.
import { expect } from '@playwright/test';
import { Given, When, type Visitor } from './fixtures';
import type { HabitColour, HabitIcon } from './screens';
import type { HabitTracker } from './tracker';

/** A name of exactly `length` characters that says its length, so two such names of different lengths differ. */
function nameOfLength(length: number): string {
  const start = `A name of ${length} characters `;
  if (start.length > length) throw new Error(`A name of ${length} characters cannot say its length`);
  return start.padEnd(length, 'x');
}

/** The user tries to create a habit through the page; what came of it is for the Then steps to check. */
async function tryToCreate(tracker: HabitTracker, visitor: Visitor, name: string): Promise<void> {
  visitor.habitName = name;
  visitor.habitCountBefore = (await tracker.api.today()).habits.length;
  await (await tracker.screen()).tryToCreateHabit(name);
}

/** The user creates a habit through the page; the step fails, saying why, when the product does not create it. */
async function create(
  tracker: HabitTracker,
  visitor: Visitor,
  name: string,
  look: { colour?: HabitColour; icon?: HabitIcon } = {},
): Promise<void> {
  visitor.habitName = name;
  const outcome = await (await tracker.screen()).tryToCreateHabit(name, look);
  if (!outcome.created) throw new Error(`The habit "${name}" was not created: ${outcome.alert}`);
}

async function expectNoHabit(tracker: HabitTracker): Promise<void> {
  expect((await tracker.api.today()).habits, "the account's habits").toEqual([]);
}

// ---- Givens

// A new account starts with no habit (fixtures.ts); there is no way yet to archive or delete one, so an account with no
// active habit is one with no habit at all.
Given('the user has no habits', async ({ tracker }) => {
  await expectNoHabit(tracker);
});

Given('the user has no active habit', async ({ tracker }) => {
  await expectNoHabit(tracker);
});

Given('the user has a habit {string}', async ({ tracker }, habit: string) => {
  await tracker.api.createHabit(habit);
});

Given('the user has the habits {habits}, in that order', async ({ tracker }, habits: string[]) => {
  // A habit just created comes first, so the last of the list is created first (test-handover.md).
  for (const habit of [...habits].reverse()) await tracker.api.createHabit(habit);
});

Given('none of them is done today', async ({ tracker }) => {
  for (const habit of (await tracker.api.today()).habits) await tracker.api.setDoneTodayById(habit.id, false);
});

// ---- Whens

When(
  'the user creates a habit with the name {string}, the colour {colour} and {icon}',
  async ({ tracker, visitor }, name: string, colour: HabitColour, icon: HabitIcon) => {
    await create(tracker, visitor, name, { colour, icon });
  },
);

When('the user creates a habit with the name {string}', async ({ tracker, visitor }, name: string) => {
  await create(tracker, visitor, name);
});

When('the user creates a habit with a name of {int} characters', async ({ tracker, visitor }, length: number) => {
  await create(tracker, visitor, nameOfLength(length));
});

When('the user tries to create a habit with no name', async ({ tracker, visitor }) => {
  await tryToCreate(tracker, visitor, '');
});

When(
  'the user tries to create a habit with a name of {int} characters',
  async ({ tracker, visitor }, length: number) => {
    await tryToCreate(tracker, visitor, nameOfLength(length));
  },
);

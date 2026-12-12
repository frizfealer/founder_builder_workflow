// The Then steps of slice 1 of build step 3, creating habits (features/01-create-habit.feature) and the main screen
// (the scenarios of features/03-today-list-and-history.feature that the slice built), and the checks they call,
// written by task 235. A check is a function of what it reads, here in its slice's file, so a later slice adds its own
// file and changes none here: this folder is append-only (.claude/skills/manage/protected-paths.txt).
import { expect } from '@playwright/test';
import { Then, type Visitor } from '../fixtures';
import { TodayScreen, habitColours, habitIcons, todayNames, type HabitColour, type HabitIcon } from '../screens';
import type { HabitTracker } from '../tracker';

/**
 * Runs `check` on the screen the user is looking at and on the habit tracker opened afresh: what the user sees, and
 * what the server stored, since a page opened now shows only that.
 */
async function onScreenAndAfresh(tracker: HabitTracker, check: (screen: TodayScreen) => Promise<void>): Promise<void> {
  await check(await tracker.screen());
  await tracker.lookAfresh(check);
}

async function expectInList(screen: TodayScreen, habit: string): Promise<void> {
  await expect(screen.habitItem(habit)).toHaveCount(1);
}

/** The habit's round button is drawn in its colour, and its list item shows its icon, named by the icon's label. */
async function expectLook(screen: TodayScreen, habit: string, colour: HabitColour, icon: HabitIcon): Promise<void> {
  const item = screen.habitItem(habit);
  await expect(item.getByRole('button', { name: habit, exact: true })).toHaveCSS('border-color', habitColours[colour].border);
  await expect(item.getByRole('img', { name: habitIcons[icon], exact: true })).toBeVisible();
}

/** The list holds these habits and no other, each in its place. */
async function expectListInOrder(screen: TodayScreen, habits: string[]): Promise<void> {
  await expect(screen.habitItems).toHaveCount(habits.length);
  for (const [place, habit] of habits.entries()) {
    await expect(screen.habitItems.nth(place).getByRole('button', { name: habit, exact: true })).toBeVisible();
  }
}

function remembered<K extends keyof Visitor>(visitor: Visitor, key: K): NonNullable<Visitor[K]> {
  const value = visitor[key];
  if (value === undefined) throw new Error(`No step before this one tried to create a habit (${key} is not known)`);
  return value as NonNullable<Visitor[K]>;
}

/** The user has as many habits as before the try, through the HTTP API and on the habit tracker opened afresh. */
async function expectNoHabitCreated(tracker: HabitTracker, visitor: Visitor): Promise<void> {
  const before = remembered(visitor, 'habitCountBefore');
  expect((await tracker.api.today()).habits, 'the habits after the try').toHaveLength(before);
  await tracker.lookAfresh(async (screen) => {
    await expect(screen.habitItems).toHaveCount(before);
  });
}

Then("{string} is in the list of today's habits", async ({ tracker }, habit: string) => {
  await onScreenAndAfresh(tracker, (screen) => expectInList(screen, habit));
});

Then("that habit is in the list of today's habits", async ({ tracker, visitor }) => {
  const habit = remembered(visitor, 'habitName');
  await onScreenAndAfresh(tracker, (screen) => expectInList(screen, habit));
});

Then(
  '{string} has the colour {colour} and {icon}',
  async ({ tracker }, habit: string, colour: HabitColour, icon: HabitIcon) => {
    await onScreenAndAfresh(tracker, (screen) => expectLook(screen, habit, colour, icon));
  },
);

Then("the list of today's habits shows {habits}, in that order", async ({ tracker }, habits: string[]) => {
  await onScreenAndAfresh(tracker, (screen) => expectListInOrder(screen, habits));
});

Then("the list of today's habits shows two habits named {string}", async ({ tracker }, habit: string) => {
  await onScreenAndAfresh(tracker, async (screen) => {
    await expect(screen.habitItem(habit)).toHaveCount(2);
  });
});

Then('no habit is created', async ({ tracker, visitor }) => {
  await expectNoHabitCreated(tracker, visitor);
});

Then('no habit with that name is created', async ({ tracker, visitor }) => {
  const name = remembered(visitor, 'habitName');
  // A habit made under another name from it, such as the name cut to 50 characters, is a habit created too.
  await expectNoHabitCreated(tracker, visitor);
  expect((await tracker.api.today()).habits.map((h) => h.name), 'the names of the habits').not.toContain(name);
  await tracker.lookAfresh(async (screen) => {
    await expect(screen.habitItem(name)).toHaveCount(0);
  });
});

Then("the first thing the user sees is the list of today's habits", async ({ tracker }) => {
  // The habit tracker opened shows, at its own address and with no scrolling, the list of today's habits.
  const screen = await tracker.screen();
  expect(new URL(screen.page.url()).pathname, 'the address the habit tracker opens at').toBe(TodayScreen.path);
  await expect(screen.habitsList).toBeVisible();
  await expect(screen.habitItems.first()).toBeInViewport();
});

Then('the user is invited to create a habit', async ({ tracker }) => {
  const screen = await tracker.screen();
  await expect(screen.invitation).toBeVisible();
  await expect(screen.invitation.getByRole('button', { name: todayNames.newHabit, exact: true })).toBeEnabled();
});

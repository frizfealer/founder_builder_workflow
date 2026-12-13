// Givens and Whens of slice 2 of build step 3 (spec.md, "Build step 3, slice 2"): the history view, in the scenarios of
// features/03-today-list-and-history.feature that the slice built, and past days, in features/04-past-days.feature. A
// Given puts the account in its state through the HTTP API of test-handover.md; a When acts on the page as the user
// would. The Thens are in thens/history.ts.
import { expect } from '@playwright/test';
import { setDoneOn } from './check-in.steps';
import { Given, When, needsTestSwitches } from './fixtures';
import { dayOf, daysAfter, daysBetween, instantAt, oneYearBefore, type Day } from './parameters';
import { HistoryScreen, historyNames } from './screens';
import type { HabitTracker } from './tracker';

/** How far the clock moves at a time when the day moves far on: less than a sign-in lasts (test-handover.md). */
const CLOCK_STEP_DAYS = 25;

/** The history view in the tab the user is looking at, opened from the main screen when it is not shown there. */
async function historyView(tracker: HabitTracker): Promise<HistoryScreen> {
  const page = await tracker.lookingAt();
  if (new URL(page.url()).pathname === HistoryScreen.path) return new HistoryScreen(page);
  return HistoryScreen.openFrom(page);
}

/** Opens the history view and steps back until the habit's row shows the day; fails when it never does. */
async function showingDay(tracker: HabitTracker, habit: string, day: Day): Promise<HistoryScreen> {
  const view = await historyView(tracker);
  if (!(await view.showDay(habit, day.text))) throw new Error(`The history view never shows ${day.text} for "${habit}"`);
  return view;
}

/** Marks the day done, or clears it, with a click on its button, which must show the day in the other state first. */
async function tapDayInto(tracker: HabitTracker, habit: string, day: Day, done: boolean): Promise<void> {
  const view = await showingDay(tracker, habit, day);
  await expect(view.dayButton(habit, day.text, !done), `${day.text} is ${done ? 'not done' : 'done'} before`).toHaveCount(1);
  await view.tapDay(habit, day.text);
}

/**
 * The first row of the history view shows exactly the days from `first` to `last`, oldest first: the page a step back
 * leads to.
 */
async function expectPage(view: HistoryScreen, first: Day, last: Day): Promise<void> {
  const days = view.rows.first().getByRole('button');
  const page = `the page from ${first.text} to ${last.text}`;
  await expect(days, page).toHaveCount(daysBetween(first, last) + 1);
  await expect(days.first(), page).toHaveAccessibleName(historyNames.anyHabitsDay(first.text));
  await expect(days.last(), page).toHaveAccessibleName(historyNames.anyHabitsDay(last.text));
}

Given('the user has the habits {habits}', async ({ tracker }, habits: string[]) => {
  // A habit just created comes first, so the list shows them in the sentence's order.
  for (const habit of [...habits].reverse()) await tracker.api.createHabit(habit);
});

Given('the user created a yes-or-no habit {string} today', async ({ tracker }, habit: string) => {
  // The clock is at today (the Background), so the habit is created today.
  await tracker.api.createHabit(habit);
});

Given('{string} is done on {day} and {day}', async ({ product, tracker }, habit: string, first: Day, second: Day) => {
  for (const day of [first, second]) await setDoneOn(product, tracker, habit, day, true);
});

Given("the day has become {day} in the account's time zone", async ({ product, tracker }, day: Day) => {
  needsTestSwitches(product, 'the day moves forward');
  // The clock moves on less than a sign-in lasts at a time, with a visit after each move, so the sign-in stays alive.
  const { timeZone } = await tracker.api.today();
  const target = instantAt(timeZone, day, '12:00');
  for (let at = await product.clock(); at < target; ) {
    at = new Date(Math.min(at.getTime() + CLOCK_STEP_DAYS * 86_400_000, target.getTime()));
    await product.moveClock(at);
    await tracker.api.today();
  }
  expect((await tracker.api.today()).today, 'today in the account time zone').toBe(day.iso);
});

When('the user opens the history view', async ({ tracker }) => {
  await HistoryScreen.openFrom(await tracker.lookingAt());
});

When(
  'the user steps back 90 days at a time until {day} is shown',
  async ({ tracker }, day: Day) => {
    const view = await historyView(tracker);
    const today = dayOf((await tracker.api.today()).today);
    const oldest = oneYearBefore(today);
    // Each step shows the 90 days before the first day shown, or, on the earliest page, those from one year before
    // today (spec.md, rule 4).
    for (let last = today; (await view.rows.first().getByRole('button', { name: historyNames.anyHabitsDay(day.text) }).count()) === 0; ) {
      await expect(view.earlierButton, `"${historyNames.earlier}" before ${day.text} is shown`).toBeEnabled();
      await view.stepBack();
      last = daysAfter(last, -90);
      const first = daysAfter(last, -89);
      await expectPage(view, first.iso < oldest.iso ? oldest : first, last);
    }
  },
);

When('the user marks {day} done for {string}', async ({ tracker }, day: Day, habit: string) => {
  await tapDayInto(tracker, habit, day, true);
});

When('the user clears {day} for {string}', async ({ tracker }, day: Day, habit: string) => {
  await tapDayInto(tracker, habit, day, false);
});

When('the user tries to mark {day} done for {string}', async ({ tracker, visitor }, day: Day, habit: string) => {
  // Through the page, which may offer no button for the day, and through the HTTP API, which a later app calls as the
  // page does (AD-2): the server is the one judge of which days can be changed.
  const view = await historyView(tracker);
  const shown = await view.showDay(habit, day.text);
  if (shown && (await view.dayButton(habit, day.text, false).count()) === 1) await view.tapDay(habit, day.text);
  const markedOnPage = shown && (await view.dayButton(habit, day.text, true).count()) === 1;
  const apiStatus = await tracker.api.tryToMarkDone(habit, day.iso);
  visitor.markTry = { habit, day, markedOnPage, apiStatus };
});

// The Then steps of slice 2 of build step 3: the history view (features/03-today-list-and-history.feature) and past days
// (features/04-past-days.feature), and the checks they call. A Then reads the history view the user has open, as the
// sentence says "the history view shows" or "it shows"; "the user cannot mark <day>" also tries to mark the day through
// the HTTP API. '"Read" is done/not done on <day>' is the tracer's, in tracer.ts.
import { expect } from '@playwright/test';
import { Then, type Visitor } from '../fixtures';
import { dayOf, daysAfter, daysBetween, oneYearBefore, type Day } from '../parameters';
import { HistoryScreen, historyNames } from '../screens';
import type { HabitTracker } from '../tracker';

const DAYS_A_PAGE = 90;

/**
 * The history view open in the tab the user is looking at, with its heading and a habit's row shown; fails when that
 * tab shows another page.
 */
async function historyOnScreen(tracker: HabitTracker): Promise<HistoryScreen> {
  const page = await tracker.lookingAt();
  expect(new URL(page.url()).pathname, 'the page the user is looking at').toBe(HistoryScreen.path);
  const view = new HistoryScreen(page);
  await expect(view.heading, 'the heading of the history view').toBeVisible();
  await expect(view.rows.first(), "the history view's first habit row").toBeVisible();
  return view;
}

/** The habit has one row, holding one button per day from 89 days before today to today, oldest first. */
async function expectNinetyDaysEndingToday(view: HistoryScreen, habit: string, today: Day): Promise<void> {
  await expect(view.row(habit), `the rows of "${habit}"`).toHaveCount(1);
  const days = view.row(habit).getByRole('button');
  await expect(days, `the days shown for "${habit}"`).toHaveCount(DAYS_A_PAGE);
  for (let place = 0; place < DAYS_A_PAGE; place++) {
    const day = daysAfter(today, place - (DAYS_A_PAGE - 1));
    await expect(days.nth(place)).toHaveAccessibleName(historyNames.day(habit, day.text));
  }
}

async function expectShownDone(view: HistoryScreen, habit: string, day: Day, done: boolean): Promise<void> {
  await expect(view.dayButton(habit, day.text, done), `"${habit}" ${done ? 'done' : 'not done'} on ${day.text}`)
    .toHaveCount(1);
}

/** Whether "Earlier 90 days" is enabled, read once the view has the server's answer; false on the earliest page. */
async function canStepBack(view: HistoryScreen): Promise<boolean> {
  // Every day's button is disabled while the view waits for the server, and so is "Earlier 90 days".
  await expect(view.rows.first().getByRole('button').first()).toBeEnabled();
  return view.earlierButton.isEnabled();
}

/**
 * Steps back until the habit's row shows `dayText`, and says whether it does: false once the earliest page is shown
 * without it.
 */
export async function showDay(view: HistoryScreen, habit: string, dayText: string): Promise<boolean> {
  for (;;) {
    if ((await view.dayButton(habit, dayText).count()) > 0) return true;
    if (!(await canStepBack(view))) return false;
    await view.stepBack();
  }
}

/** Every habit's row starts on `day`, no row has the day before it, and the view cannot step back further. */
async function expectNoDayBefore(tracker: HabitTracker, view: HistoryScreen, day: Day): Promise<void> {
  const before = daysAfter(day, -1);
  for (const { name } of (await tracker.api.today()).habits) {
    const days = view.row(name).getByRole('button');
    await expect(days.first(), `the first day shown for "${name}"`).toHaveAccessibleName(historyNames.day(name, day.text));
    await expect(view.dayButton(name, before.text), `${before.text} for "${name}"`).toHaveCount(0);
  }
  expect(await canStepBack(view), `"${historyNames.earlier}" enabled`).toBe(false);
}

/**
 * The first row of the history view shows as many days as lie from `first` to `last`, the first of them `first` and
 * the last `last`, where `first` is 89 days before `last` or, on the earliest page, one year before today (spec.md,
 * rule 4): the page a step back from the page ending 90 days later leads to.
 */
export async function expectPageEndingOn(view: HistoryScreen, last: Day, today: Day): Promise<void> {
  const oldest = oneYearBefore(today);
  const ninetyDays = daysAfter(last, -(DAYS_A_PAGE - 1));
  const first = ninetyDays.iso < oldest.iso ? oldest : ninetyDays;
  const days = view.rows.first().getByRole('button');
  const page = `the page from ${first.text} to ${last.text}`;
  await expect(days, page).toHaveCount(daysBetween(first, last) + 1);
  await expect(days.first(), page).toHaveAccessibleName(historyNames.anyHabitsDay(first.text));
  await expect(days.last(), page).toHaveAccessibleName(historyNames.anyHabitsDay(last.text));
}

/**
 * The user's last try to mark `day` done left it not done on the page, and the HTTP API, which a later app calls as
 * the page does (AD-2), refuses to mark it with 422: the server is the one judge of which days can be changed, and for
 * a day the history view never shows, the page alone could not fail this check.
 */
async function expectCannotMark(tracker: HabitTracker, visitor: Visitor, day: Day): Promise<void> {
  const tried = visitor.markTry;
  if (!tried) throw new Error('No step before this one tried to mark a day');
  expect(tried.day.iso, 'the day the user tried to mark').toBe(day.iso);
  const view = await historyOnScreen(tracker);
  await showDay(view, tried.habit, day.text);
  await expect(view.dayButton(tried.habit, day.text, true), `"${tried.habit}" shown done on ${day.text}`).toHaveCount(0);
  const status = await tracker.api.tryToMarkDone(tried.habit, day.iso);
  expect(status, `the HTTP API's answer to marking "${tried.habit}" done on ${day.text}`).toBe(422);
}

Then('the history view shows the 90 days ending today for each of {habits}', async ({ tracker }, habits: string[]) => {
  const view = await historyOnScreen(tracker);
  const today = dayOf((await tracker.api.today()).today);
  for (const habit of habits) await expectNinetyDaysEndingToday(view, habit, today);
});

Then('the history view shows the 90 days ending today for {string}', async ({ tracker }, habit: string) => {
  const view = await historyOnScreen(tracker);
  await expectNinetyDaysEndingToday(view, habit, dayOf((await tracker.api.today()).today));
});

Then(
  'it shows {string} done on {day} and {day}, and not on {day}',
  async ({ tracker }, habit: string, first: Day, second: Day, notDone: Day) => {
    const view = await historyOnScreen(tracker);
    await expectShownDone(view, habit, first, true);
    await expectShownDone(view, habit, second, true);
    await expectShownDone(view, habit, notDone, false);
  },
);

Then('it shows {string} done on {day}, and not on {day}', async ({ tracker }, habit: string, done: Day, notDone: Day) => {
  const view = await historyOnScreen(tracker);
  await expectShownDone(view, habit, done, true);
  await expectShownDone(view, habit, notDone, false);
});

Then('the history view shows {string} done on {day}', async ({ tracker }, habit: string, day: Day) => {
  await expectShownDone(await historyOnScreen(tracker), habit, day, true);
});

Then('the history view shows no day before {day}', async ({ tracker }, day: Day) => {
  await expectNoDayBefore(tracker, await historyOnScreen(tracker), day);
});

Then('the user cannot mark {day}', async ({ tracker, visitor }, day: Day) => {
  await expectCannotMark(tracker, visitor, day);
});

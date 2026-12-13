// Givens and Whens of features/02-check-in-today.feature: use case 2, a check-in for today and its undo, and rules 1,
// 5, 5b and 12; "a signed-in user" is in sign-in.steps.ts, and the Thens in
// thens/tracer.ts. A Given puts the product in its state through the HTTP API of test-handover.md, acting for the
// signed-in user; a When acts on the page as the user would.
import { expect, type TestInfo } from '@playwright/test';
import { Given, When, needsTestSwitches } from './fixtures';
import { dayOf, daysBetween, instantAt, type Day } from './parameters';
import type { Product } from './product';
import type { TodayScreen } from './screens';
import type { HabitTracker } from './tracker';

/** Taps the habit, then keeps a screenshot of the screen with the scenario's results, as `after-tap-<n>.png`. */
async function tap(screen: TodayScreen, habit: string, testInfo: TestInfo): Promise<void> {
  await screen.tap(habit);
  const n = testInfo.attachments.filter((a) => a.name.startsWith('after tap')).length + 1;
  const path = testInfo.outputPath(`after-tap-${n}.png`);
  await screen.page.screenshot({ path, fullPage: true });
  await testInfo.attach(`after tap ${n}`, { path, contentType: 'image/png' });
}

Given('the user has a yes-or-no habit {string}', async ({ tracker }, habit: string) => {
  // Every habit is tracked as yes or no (test-handover.md).
  await tracker.api.createHabit(habit);
});

Given("today is {day} in the account's time zone", async ({ product, tracker }, day: Day) => {
  needsTestSwitches(product, `"today is ${day.text}" needs the clock at that day`);
  // 12:00 UTC falls on the same date in New York and in Tokyo, the two time zones these scenarios give the account,
  // so a scenario that changes the time zone keeps this day as today.
  await product.moveClock(new Date(`${day.iso}T12:00:00Z`));
  expect((await tracker.api.today()).today, 'today in the account time zone').toBe(day.iso);
});

Given('{string} is {doneness} today', async ({ tracker }, habit: string, done: boolean) => {
  await tracker.api.setDoneToday(habit, done);
});

/**
 * The days back from today the clock may go and come again with the sign-in still alive: it ends 30 days after the
 * last visit by the product's clock (test-handover.md, "Sign-in"), and a day of margin is kept.
 */
const CLOCK_MAY_GO_BACK_DAYS = 28;

/** Marks the habit done or not done on a day, as a Given such as '"Read" is done on <day>' says. */
export async function setDoneOn(product: Product, tracker: HabitTracker, habit: string, day: Day, done: boolean) {
  const { timeZone, today } = await tracker.api.today();
  if (daysBetween(day, dayOf(today)) > CLOCK_MAY_GO_BACK_DAYS) {
    // Written for that date with the clock left at today (test-handover.md, "The history view and past days").
    await tracker.api.setDoneOn(habit, day.iso, done);
    return;
  }
  needsTestSwitches(product, `"${habit}" ${done ? 'done' : 'not done'} on ${day.text} needs the clock at that day`);
  // Checked in at 00:30 on that day in the account's time zone, when it is still the day before in a time zone to its
  // west, such as New York's from Tokyo's: a product that stored the moment of the check-in, not its date, would show
  // it on the day before once the account moves to that time zone. The clock then goes back to where it was.
  const was = await product.clock();
  await product.moveClock(instantAt(timeZone, day, '00:30'));
  await tracker.api.setDoneToday(habit, done);
  await product.moveClock(was);
}

Given('{string} is {doneness} on {day}', async ({ product, tracker }, habit: string, done: boolean, day: Day) => {
  await setDoneOn(product, tracker, habit, day, done);
});

Given("the account's time zone is the time zone of {city}", async ({ tracker }, zone: string) => {
  await tracker.api.setTimeZone(zone);
});

Given('it is {time} on {day} in {city}', async ({ product }, time: string, day: Day, zone: string) => {
  needsTestSwitches(product, 'the clock is set to a given moment');
  await product.moveClock(instantAt(zone, day, time));
});

Given('a check-in cannot be saved just now', async ({ product }) => {
  needsTestSwitches(product, 'a check-in is made to fail');
  await product.makeCheckInsFail(true);
});

Given(
  'the user has the habit tracker open in two tabs, both showing {string} not done today',
  async ({ tracker }, habit: string) => {
    await tracker.api.setDoneToday(habit, false);
    for (const screen of await tracker.openTabs(2)) await screen.expectDoneToday(habit, false);
  },
);

When('the user taps {string} for today', async ({ tracker, $testInfo }, habit: string) => {
  await tap(await tracker.screen(), habit, $testInfo);
});

When('the user taps {string} for today in the first tab', async ({ tracker, $testInfo }, habit: string) => {
  await tap(await tracker.useTab(1), habit, $testInfo);
});

When('then the user taps {string} for today in the second tab', async ({ tracker, $testInfo }, habit: string) => {
  await tap(await tracker.useTab(2), habit, $testInfo);
});

When('it becomes {time} on {day} in {city}', async ({ product }, time: string, day: Day, zone: string) => {
  // The day moves forward; a page already open keeps the day it shows until it is opened again (test-handover.md).
  needsTestSwitches(product, 'the day moves forward');
  await product.moveClock(instantAt(zone, day, time));
});

When("the user changes the account's time zone to the time zone of {city}", async ({ tracker }, zone: string) => {
  await (await tracker.screen()).changeTimeZone(zone);
  // Saved once the habit tracker, opened again, shows the new time zone.
  await expect
    .poll(async () => {
      let shown = '';
      await tracker.lookAfresh(async (screen) => {
        shown = await screen.shownTimeZone();
      });
      return shown;
    })
    .toBe(zone);
});

When('the user opens the habit tracker again', async ({ tracker }) => {
  await tracker.openAgain();
});

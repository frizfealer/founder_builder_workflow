// Steps of features/02-check-in-today.feature: use case 2, a check-in for today and its undo, and rules 1, 5, 5b
// and 12 as far as the tracer builds them. A Given puts the product in its state through the HTTP API of
// test-handover.md; a When acts on the page as the user would; a Then reads what the page shows.
import { expect, type TestInfo } from '@playwright/test';
import { Given, Then, When, test } from './fixtures';
import { instantAt, type Day } from './parameters';
import type { Product } from './product';
import type { TodayScreen } from './screens';

/** How long a message that "goes away by itself" may stay; the handover gives 5 seconds. */
const MESSAGE_GOES_AWAY_WITHIN_MS = 15_000;

/** The live product's clock never moves and it has no test switches (AD-5): a step that needs them ends the scenario there. */
function needsTestSwitches(product: Product, what: string): void {
  test.skip(product.live, `Left out on the live product: ${what} (AD-5, test-handover.md).`);
}

/** Taps the habit, then keeps a screenshot of the screen with the scenario's results, as `after-tap-<n>.png`. */
async function tap(screen: TodayScreen, habit: string, testInfo: TestInfo): Promise<void> {
  await screen.tap(habit);
  const n = testInfo.attachments.filter((a) => a.name.startsWith('after tap')).length + 1;
  const path = testInfo.outputPath(`after-tap-${n}.png`);
  await screen.page.screenshot({ path, fullPage: true });
  await testInfo.attach(`after tap ${n}`, { path, contentType: 'image/png' });
}

// ---- Background

Given('a signed-in user', async ({ product }) => {
  // There is no sign-in yet: every request acts for one fixed user, who is "a signed-in user" of the scenarios
  // (test-handover.md, "The fixed user"). The user's data being served is that user being signed in.
  await product.today();
});

Given('the user has a yes-or-no habit {string}', async ({ product }, habit: string) => {
  // No habit can be added yet; the fixed user's one habit, "Read", is tracked as yes or no (test-handover.md).
  expect((await product.today()).habits.map((h) => h.name)).toContain(habit);
});

Given("today is {day} in the account's time zone", async ({ product, $testInfo }, day: Day) => {
  if (product.live) {
    $testInfo.annotations.push({
      type: 'left out on the live product',
      description: `"today is ${day.text}": the live clock cannot move (AD-5), so today is the live server's today.`,
    });
    return;
  }
  // 12:00 UTC falls on the same date in New York and in Tokyo, the two time zones these scenarios give the account,
  // so a scenario that changes the time zone keeps this day as today.
  await product.moveClock(new Date(`${day.iso}T12:00:00Z`));
  expect((await product.today()).today, 'today in the account time zone').toBe(day.iso);
});

// ---- Givens

Given('{string} is {doneness} today', async ({ product }, habit: string, done: boolean) => {
  await product.setDoneToday(habit, done);
});

Given('{string} is done on {day}', async ({ product }, habit: string, day: Day) => {
  needsTestSwitches(product, `"${habit}" done on ${day.text} needs the clock at that day`);
  // Checked in at 00:30 on that day in the account's time zone, when it is still the day before in a time zone to its
  // west, such as New York's from Tokyo's: a product that stored the moment of the check-in, not its date, would show
  // it on the day before once the account moves to that time zone. The clock then goes back to where it was.
  const { timeZone } = await product.today();
  const was = await product.clock();
  await product.moveClock(instantAt(timeZone, day, '00:30'));
  await product.setDoneToday(habit, true);
  await product.moveClock(was);
});

Given("the account's time zone is the time zone of {city}", async ({ product }, zone: string) => {
  await product.setTimeZone(zone);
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
  async ({ product, tracker }, habit: string) => {
    await product.setDoneToday(habit, false);
    for (const screen of await tracker.openTabs(2)) await screen.expectDoneToday(habit, false);
  },
);

// ---- Whens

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

// ---- Thens

Then('{string} is {doneness} today', async ({ tracker }, habit: string, done: boolean) => {
  // What the habit tracker shows when it is opened now: what the server stored for today.
  let today = '';
  await tracker.lookAfresh(async (screen) => {
    today = await screen.shownDay();
    await screen.expectDoneToday(habit, done);
  });
  // And the screen the user is on shows the same, unless it still shows a day that has ended since it was opened.
  const onScreen = tracker.openScreen();
  if (onScreen && (await onScreen.shownDay()) === today) await onScreen.expectDoneToday(habit, done);
});

Then('{string} returns to {doneness} today', async ({ tracker }, habit: string, done: boolean) => {
  await (await tracker.screen()).expectDoneToday(habit, done);
});

Then('the second tab shows {string} done today', async ({ tracker }, habit: string) => {
  await (await tracker.useTab(2)).expectDoneToday(habit, true);
});

Then('{string} is {doneness} on {day}', async ({ tracker }, habit: string, done: boolean, day: Day) => {
  await tracker.lookAfresh((screen) => screen.expectDoneOn(habit, day.text, done));
});

Then('the user sees a short message that the check-in was not saved and to try again', async ({ tracker }) => {
  await (await tracker.screen()).expectCheckInNotSavedMessage();
});

Then('the message goes away by itself', async ({ tracker }) => {
  await (await tracker.screen()).expectMessageGoesAway(MESSAGE_GOES_AWAY_WITHIN_MS);
});

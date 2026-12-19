// Givens and Whens of a lapsed payment and a cancelled subscription (spec.md, rule 7, and "Build step 4", points 3 and
// 4), in features/07-sign-in-payment-free-limit.feature. The Thens are in thens/lapsed-payment.ts.
import { expect } from '@playwright/test';
import { Given, When, needsTestSwitches, type Visitor } from './fixtures';
import { giveCheckIns, unnamedHabits } from './free-limit.steps';
import { daysAfter, instantAt, type Day } from './parameters';
import { CLOCK_MAY_MOVE_ON_DAYS, type Product } from './product';
import { ReadOnlyWarning, SettingsScreen } from './screens';
import { signedInWithGoogle } from './sign-in.steps';
import { expectReadOnly } from './thens/lapsed-payment';
import type { HabitTracker } from './tracker';

/** The provider then refuses payments again, so that a user pays later only if a sentence says the provider accepts it. */
async function payForFullVersion(product: Product, tracker: HabitTracker, paidUntil?: Date): Promise<void> {
  await product.acceptPayments(paidUntil);
  await tracker.api.payForFullVersion();
  await product.refusePayments();
}

/**
 * Creates the habits, the first the oldest, and leaves the user on the version they had. The free version refuses a
 * fourth active habit, so a user whose payment has lapsed pays once more, and that payment lapses too.
 */
async function createOldestFirst(product: Product, tracker: HabitTracker, visitor: Visitor, habits: string[]): Promise<void> {
  if (visitor.paymentLapsed) await payForFullVersion(product, tracker);
  for (const habit of habits) await tracker.api.createHabit(habit);
  if (visitor.paymentLapsed) await product.reportSubscription('lapsed');
  visitor.activeHabits = habits;
}

Given('a signed-in user who has paid for the full version up to {day}', async ({ product, tracker }, until: Day) => {
  needsTestSwitches(product, 'a payment for a given time needs the clock and the stand-in for Stripe');
  // Paid as long before `until` as the clock may move on between two visits, so the scenario can name any day between.
  const paidOn = daysAfter(until, -CLOCK_MAY_MOVE_ON_DAYS);
  await product.moveClock(new Date(`${paidOn.iso}T12:00:00Z`));
  await signedInWithGoogle(product, tracker);
  const { timeZone } = await tracker.api.today();
  await payForFullVersion(product, tracker, instantAt(timeZone, until, '23:59'));
});

Given('a signed-in user whose payment has lapsed', async ({ product, tracker, visitor }) => {
  await signedInWithGoogle(product, tracker);
  await payForFullVersion(product, tracker);
  await product.reportSubscription('lapsed');
  expect(await tracker.api.version(), 'the version of a user whose payment has lapsed').toBe('free');
  visitor.paymentLapsed = true;
});

Given('the user has {count} active habits', async ({ product, tracker, visitor }, count: number) => {
  const habits = unnamedHabits(count, 'Active');
  await createOldestFirst(product, tracker, visitor, habits);
  await giveCheckIns(tracker, visitor, habits);
});

Given(
  'the user has {count} active habits, created in this order: {habits}',
  async ({ product, tracker, visitor }, count: number, habits: string[]) => {
    expect(habits, 'the habits the sentence names').toHaveLength(count);
    await createOldestFirst(product, tracker, visitor, habits);
  },
);

Given(
  'the user has {count} active habits, and {habits} are read-only',
  async ({ product, tracker, visitor }, count: number, readOnly: string[]) => {
    // Until the user has chosen, the three oldest keep working, so the read-only ones are created last.
    const working = unnamedHabits(count - readOnly.length, 'Active');
    await createOldestFirst(product, tracker, visitor, [...working, ...readOnly]);
    for (const habit of readOnly) await expectReadOnly(tracker, habit);
  },
);

Given(
  'the user has chosen {habits} to keep working, so {habits} are read-only',
  async ({ tracker }, chosen: string[], readOnly: string[]) => {
    // On the page, though a Given goes through the HTTP API (README.md): the one scenario whose When makes this choice
    // is still @planned, for the export file it needs, so without this no scenario would see the choice in a browser.
    const warning = new ReadOnlyWarning((await tracker.mainScreen()).page);
    await warning.chooseHabits(chosen);
    await expect(warning.region, 'the warning, which goes away once the choice is stored').toBeHidden();
    for (const habit of readOnly) await expectReadOnly(tracker, habit);
  },
);

Given(
  'the payment provider reports on {day} that the user has cancelled the subscription',
  async ({ product, tracker }, day: Day) => {
    needsTestSwitches(product, 'the stand-in for Stripe reports the cancellation');
    const { timeZone } = await tracker.api.today();
    await product.moveClock(instantAt(timeZone, day, '12:00'));
    await product.reportSubscription('cancelled');
    // This is also the visit that keeps the sign-in alive when the clock next moves on (test-handover.md, "Sign-in").
    expect((await tracker.api.payment()).fullUntil, 'the day the cancelled subscription ends').not.toBeNull();
  },
);

When('the user pays for the full version on the payment page', async ({ tracker }) => {
  const settings = await SettingsScreen.openFrom((await tracker.mainScreen()).page);
  await (await settings.openPaymentPage('month')).pay();
});

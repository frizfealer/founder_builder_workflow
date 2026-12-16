// The Then steps of slice 2 of build step 4: the offer to pay that a fourth habit brings, and paying for the full
// version (features/07-sign-in-payment-free-limit.feature), and the checks they call. Each check builds its locators
// here from the names in screens.ts, and waits here until what it reads is shown, for the reasons the top of
// categories.ts (locators) and `historyAfresh` in edit-archive.ts (waits) give.
import { expect, type Locator, type Page } from '@playwright/test';
import { Then, type Visitor } from '../fixtures';
import {
  SettingsScreen,
  newHabitNames,
  offerNames,
  payButtons,
  paymentPageNames,
  priceText,
  settingsNames,
  todayNames,
  type Period,
} from '../screens';
import type { HabitTracker } from '../tracker';

const PERIODS = Object.keys(payButtons) as Period[];

/** Words that offer the full version for one payment, whether or not they name an amount. */
const LIFETIME = /life[ -]?time|for life|for ?ever|one[ -](?:time|off)|\bonce\b|(?:single|one) payment/i;

/**
 * What the area shows in words, with what a screen reader or a tooltip adds to it, each run of spaces as one. Content
 * drawn by a style sheet or in a picture escapes it. A copy of `wordsShown` in free-limit.ts, which is not exported
 * there.
 */
async function wordsShown(area: Locator): Promise<string> {
  const words = await area.evaluate((root) => {
    const attributes = ['aria-label', 'alt', 'title', 'placeholder', 'value'];
    const shown = [root, ...root.querySelectorAll('*')].filter((el) => el.checkVisibility());
    const added = shown.flatMap((el) => attributes.map((name) => el.getAttribute(name) ?? '')).filter((text) => text !== '');
    return [(root as HTMLElement).innerText, ...added].join(' | ');
  });
  return words.replace(/\s+/g, ' ');
}

/**
 * What could be a price in the area besides `prices`: every number that does not count habits, in any currency or none,
 * and every currency sign or common currency word. An amount in words with no such currency word ("sixty zloty")
 * escapes it.
 */
async function otherPrices(area: Locator, prices: string[]): Promise<string[]> {
  let words = await wordsShown(area);
  for (const price of prices) words = words.replaceAll(price, ' ');
  words = words.replace(/\b\d+ (?:active )?habits?\b/g, ' ');
  return words.match(/\d+(?:[.,]\d+)*|\p{Sc}|\b(?:dollars?|euros?|pounds?|USD|EUR|GBP)\b/giu) ?? [];
}

function offerIn(page: Page): Locator {
  return page.getByRole('dialog', { name: offerNames.dialog, exact: true });
}

/** The one price for `period` among the offer's prices, as the offer shows it. */
async function offeredPrice(offer: Locator, period: Period): Promise<string> {
  const price = offer
    .getByRole('list', { name: offerNames.prices, exact: true })
    .getByText(new RegExp(`^\\S+ US dollars a ${period}$`));
  await expect(price, `the offer's price a ${period}`).toBeVisible();
  return (await price.innerText()).trim();
}

/** Tries to create a habit on the main screen open in `page`, and leaves to the caller what the product makes of it. */
async function clickCreate(page: Page, name: string): Promise<void> {
  await page.getByRole('button', { name: todayNames.newHabit, exact: true }).click();
  const dialog = page.getByRole('dialog', { name: newHabitNames.dialog, exact: true });
  await dialog.getByRole('textbox', { name: newHabitNames.nameField, exact: true }).fill(name);
  await dialog.getByRole('button', { name: newHabitNames.create, exact: true }).click();
}

/** The page is the payment page for `price` and for no other, and can be paid. */
export async function expectPaymentPage(page: Page, price: string): Promise<void> {
  await expect(page.getByRole('heading', { level: 1, name: paymentPageNames.heading, exact: true })).toBeVisible();
  await expect(page.getByText(price, { exact: true }), 'the price on the payment page').toBeVisible();
  expect(await otherPrices(page.locator('body'), [price]), `what the payment page shows besides "${price}"`).toEqual([]);
  await expect(page.getByRole('button', { name: paymentPageNames.pay, exact: true })).toBeEnabled();
}

function remembered<K extends 'activeHabits' | 'habitName'>(visitor: Visitor, key: K): NonNullable<Visitor[K]> {
  const value = visitor[key];
  if (value === undefined) throw new Error(`No step before this one set ${key}`);
  return value as NonNullable<Visitor[K]>;
}

/** The user's active habits are exactly these, through the HTTP API and on the habit tracker opened afresh. */
async function expectActiveHabits(tracker: HabitTracker, habits: string[]): Promise<void> {
  const names = (await tracker.api.today()).habits.map((h) => h.name);
  expect([...names].sort(), 'the active habits').toEqual([...habits].sort());
  await tracker.lookAfresh(async ({ page }) => {
    const list = page.getByRole('list', { name: todayNames.habitsList, exact: true });
    for (const habit of habits) {
      await expect(list.getByRole('button', { name: habit, exact: true }), `"${habit}" in the list`).toBeVisible();
    }
    // Each habit has one handle, and the lists inside its item have none, so the handles count the habits.
    await expect(list.getByRole('button', { name: new RegExp(`^${todayNames.move('')}`) })).toHaveCount(habits.length);
  });
}

Then('the fourth habit is not added', async ({ tracker, visitor }) => {
  const fourth = remembered(visitor, 'habitName');
  await expectActiveHabits(tracker, remembered(visitor, 'activeHabits'));
  expect((await tracker.api.archivedHabits()).map((h) => h.name), 'the archived habits').not.toContain(fourth);
});

Then(
  'the offer to pay appears, with the monthly and the yearly price: {int} US dollars a month and {int} a year',
  async ({ tracker }, monthly: number, yearly: number) => {
    const offer = offerIn(await tracker.lookingAt());
    await expect(offer, 'the offer to pay').toBeVisible();
    const prices = [priceText(monthly, 'month'), priceText(yearly, 'year')];
    const list = offer.getByRole('list', { name: offerNames.prices, exact: true });
    for (const price of prices) await expect(list.getByText(price, { exact: true }), `"${price}" in the offer`).toBeVisible();
    expect(await otherPrices(offer, prices), 'what the offer shows besides its two prices').toEqual([]);
  },
);

Then('the offer leads to the payment page', async ({ tracker }) => {
  // In tabs of their own, each with the offer brought up again, so the user's tab keeps the offer for the next step.
  for (const period of PERIODS) {
    await tracker.lookAfresh(async ({ page }) => {
      await clickCreate(page, 'Another fourth habit');
      const offer = offerIn(page);
      const price = await offeredPrice(offer, period);
      await offer.getByRole('button', { name: payButtons[period], exact: true }).click();
      await expectPaymentPage(page, price);
    });
  }
});

Then('the offer shows no lifetime price', async ({ tracker }) => {
  const offer = offerIn(await tracker.lookingAt());
  const prices: string[] = [];
  for (const period of PERIODS) prices.push(await offeredPrice(offer, period));
  // Whatever the offer calls a lifetime price, it is not the one for a month or the one for a year.
  expect(await otherPrices(offer, prices), 'what the offer shows besides its monthly and yearly price').toEqual([]);
  expect(await wordsShown(offer), 'the words of the offer').not.toMatch(LIFETIME);
});

Then('the user has the full version', async ({ tracker }) => {
  expect(await tracker.api.version(), 'the version the product says the user has').toBe('full');
  await tracker.inNewTab(async (page) => {
    await page.goto(SettingsScreen.path);
    const fullVersion = page.getByRole('region', { name: settingsNames.fullVersion, exact: true });
    await expect(fullVersion.getByText(settingsNames.hasFullVersion, { exact: true })).toBeVisible();
    expect(await otherPrices(fullVersion, []), 'the prices still shown to a user who has paid').toEqual([]);
    await expect(fullVersion.getByRole('button'), 'the buttons still shown to a user who has paid').toHaveCount(0);
  });
});

Then('the user can add a fourth active habit', async ({ tracker, visitor }) => {
  const fourth = 'Fourth habit';
  await tracker.lookAfresh(async ({ page }) => {
    await clickCreate(page, fourth);
    const list = page.getByRole('list', { name: todayNames.habitsList, exact: true });
    await expect(list.getByRole('button', { name: fourth, exact: true }), `"${fourth}" in the list`).toBeVisible();
  });
  await expectActiveHabits(tracker, [...remembered(visitor, 'activeHabits'), fourth]);
});

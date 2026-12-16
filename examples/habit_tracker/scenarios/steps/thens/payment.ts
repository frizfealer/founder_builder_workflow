// The Then steps of slice 2 of build step 4: the offer to pay that a fourth habit brings, and paying for the full
// version (features/07-sign-in-payment-free-limit.feature), and the checks they call. Each check builds its locators
// here from the names in screens.ts, and waits here until what it reads is shown, for the reasons the top of
// categories.ts (locators) and `historyAfresh` in edit-archive.ts (waits) give.
import { expect, type Locator, type Page } from '@playwright/test';
import { Then, type Visitor } from '../fixtures';
import {
  SettingsScreen,
  anyPriceText,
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

/**
 * Words that offer the full version for one payment, whether or not they name an amount. "Once" counts only as how often
 * the user pays ("pay once", "buy it once"), not as "at once", "once you pay" or "pay once a month". The words for a
 * lifetime count wherever they stand, so "your habits are kept for ever" is taken for an offer too.
 */
const LIFETIME = new RegExp(
  [
    'life[ -]?time|for life|for ?ever|one[ -](?:time|off)|once and for all',
    String.raw`\b(?:pay|paid|payment|buy|bought|purchased?|charged?) (?:(?:it|for it|just|only) )?once\b(?! (?:a|per|each|every|you|we|it|the|your)\b)`,
    String.raw`\b(?:single|one) payment\b(?! (?:a|per|each|every|page)\b)`,
  ].join('|'),
  'i',
);

/** Where a number of its own starts: not inside a longer number, and not after a currency sign, as the "5" of "€5". */
const NUMBER_START = String.raw`(?<![\d.,\p{Sc}]|\p{Sc} )`;
const MONTH =
  '(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)';
const DAY_OF_MONTH = String.raw`(?:0?[1-9]|[12]\d|3[01])(?:st|nd|rd|th)?`;
/** "5 March 2027", "March 5, 2027", each with or without its year, "March 2027" and "2027-03-05". */
const DATE = new RegExp(
  [
    String.raw`${NUMBER_START}${DAY_OF_MONTH} ${MONTH}\b(?:,? \d{4}\b)?`,
    String.raw`\b${MONTH} (?:\d{4}|${DAY_OF_MONTH}(?:,? \d{4})?)\b`,
    String.raw`\b\d{4}-\d{2}-\d{2}\b`,
  ].join('|'),
  'gu',
);
/** A number of something that is not money: "3 active habits", "14 days", "a 30-day trial", "44%". */
const COUNT = new RegExp(
  String.raw`${NUMBER_START}\d+(?:[.,]\d+)*(?: ?%|(?:[ -](?:active|archived|more|free|full|whole))?[ -](?:habits?|categor(?:y|ies)|check-ins?|minutes?|hours?|days?|weeks?|months?|years?)\b)`,
  'giu',
);

/** An amount in figures, with or without a currency, or in words with a common currency ("sixty US dollars"). */
const AMOUNT =
  /\d+(?:[.,]\d+)*|\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|[a-z]+teen|[a-z]+ty|hundred|thousand|few)(?: US)? (?:dollars?|euros?|pounds?|USD|EUR|GBP)\b/giu;

/** Matches an amount paid each `period`: "3 US dollars a month", "$3/month", "3 US dollars monthly". */
function amountEach(period: Period): RegExp {
  return new RegExp(String.raw`\d[^\d|\n.]{0,25}?(?:(?:\b(?:a|per|each|every) |/ ?)${period}\b|\b${period}ly\b)`, 'i');
}

/**
 * A copy of `wordsShown` in free-limit.ts, which says what it gives and what escapes it; this folder is append-only, so
 * that file cannot be changed to export it. Here each run of spaces is one space, and a new line or a tab stays, so
 * that a number at the end of a line does not count what the next line begins with.
 */
async function wordsShown(area: Locator): Promise<string> {
  const words = await area.evaluate((root) => {
    const attributes = ['aria-label', 'alt', 'title', 'placeholder', 'value'];
    const shown = [root, ...root.querySelectorAll('*')].filter((el) => el.checkVisibility());
    const added = shown.flatMap((el) => attributes.map((name) => el.getAttribute(name) ?? '')).filter((text) => text !== '');
    return [(root as HTMLElement).innerText, ...added].join(' | ');
  });
  return words.replace(/[^\S\n\t]+/g, ' ');
}

function withoutDatesAndCounts(words: string): string {
  return words.replace(DATE, ' | ').replace(COUNT, ' | ');
}

/**
 * The amounts in the area besides `prices`: every number that is no date and counts nothing COUNT names, in any currency
 * or none, since a currency may be one this file does not know. So a number of anything else ("2 devices") is taken for
 * a price. An amount in words with no currency AMOUNT names ("sixty zloty") escapes it.
 */
async function otherPrices(area: Locator, prices: string[]): Promise<string[]> {
  let words = await wordsShown(area);
  for (const price of prices) words = words.replaceAll(price, ' | ');
  return withoutDatesAndCounts(words).match(AMOUNT) ?? [];
}

/** The periods for which the area shows a price, whatever its amount and currency. */
async function periodsWithPrice(area: Locator): Promise<Period[]> {
  const words = withoutDatesAndCounts(await wordsShown(area));
  return PERIODS.filter((period) => amountEach(period).test(words));
}

function offerIn(page: Page): Locator {
  return page.getByRole('dialog', { name: offerNames.dialog, exact: true });
}

/** The one price for `period` among the offer's prices, as the offer shows it. */
async function offeredPrice(offer: Locator, period: Period): Promise<string> {
  const price = offer
    .getByRole('list', { name: offerNames.prices, exact: true })
    .getByText(anyPriceText(period));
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
    // Not exact, so that the same paragraph may say more, such as until when the user has paid.
    await expect(fullVersion.getByText(settingsNames.hasFullVersion)).toBeVisible();
    // Only what offers the full version is refused: a paying user may be shown other buttons, dates and the price they pay.
    for (const period of PERIODS) {
      const payButton = page.getByRole('button', { name: payButtons[period], exact: true });
      await expect(payButton, `"${payButtons[period]}", still shown to a user who has paid`).toHaveCount(0);
    }
    expect(await periodsWithPrice(fullVersion), 'both prices, still shown to a user who has paid').not.toEqual(PERIODS);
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

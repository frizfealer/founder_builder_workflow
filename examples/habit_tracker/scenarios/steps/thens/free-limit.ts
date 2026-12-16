// The Then steps of slice 1 of build step 4: the free limit, the offer to pay and the prices in Settings
// (features/07-sign-in-payment-free-limit.feature), and the checks they call. '"<habit>" is in the list of today's
// habits' is habits.ts's, and '"<habit>" is in the list of archived habits' edit-archive.ts's. Each check builds its
// locators here from the names in screens.ts, and waits here until the page it reads is shown, for the reasons
// the top of categories.ts (locators) and `historyAfresh` in edit-archive.ts (waits) give.
import { expect, type Locator, type Page } from '@playwright/test';
import { Then, type Visitor } from '../fixtures';
import { SettingsScreen, archivedNames, chooseActiveNames, historyNames, offerNames, settingsNames, todayNames } from '../screens';
import type { HabitTracker } from '../tracker';

const AMOUNT = String.raw`\d+(?:[.,]\d+)*`;
const US_DOLLARS = String.raw`(?:(?<![a-z])U\.?S\.?\s*)?(?:\$|(?<![a-z])(?:dollars?|USD)(?![a-z]))`;
/** Any other currency sign, a dollar sign with another country's letters ("CA$"), or a currency's name or code. */
const OTHER_MONEY = [
  String.raw`(?<![a-z])[a-z]{1,2}\$`,
  String.raw`\p{Sc}`,
  String.raw`(?<![a-z])(?:Canadian|Australian|New Zealand|Hong Kong|Singapore)\s+dollars?(?![a-z])`,
  String.raw`(?<![a-z])(?:euros?|pounds?|cents?|pence|francs?|yen|yuan|rupees?|pesos?|kron(?:a|or|e|er))(?![a-z])`,
  String.raw`(?<![a-z])(?:EUR|GBP|CAD|AUD|NZD|HKD|SGD|CHF|JPY|CNY|INR|MXN|BRL|SEK|NOK|DKK|PLN|KRW|ZAR)(?![a-z])`,
].join('|');
const MONEY = `(?:${US_DOLLARS}|${OTHER_MONEY})`;
const PERIOD = String.raw`\s*(?:(?:/|\b(?:a|an|per|each|every)\b)\s*(?:month|year|week|day)\b|\b(?:monthly|yearly|annually|weekly|daily)\b)`;
/**
 * A price in any of these wordings: an amount of money with or without a period, a number with no currency and its
 * period right after it ("20 a year", "20/year"), or a word or sign for money alone ("a few dollars"). With no
 * currency, any other wording escapes it, such as "twenty a year", "Yearly: 20" or "20 for a year". A price in a
 * currency that MONEY lacks escapes it too, or is read without its currency.
 */
const PRICE = new RegExp(
  [
    `${MONEY}\\s*${AMOUNT}(?:${PERIOD})?`,
    `${AMOUNT}\\s*${MONEY}(?:${PERIOD})?`,
    `${AMOUNT}${PERIOD}`,
    MONEY,
  ].join('|'),
  'giu',
);

/** Words that offer the full version for one payment. */
const LIFETIME = /life[ -]?time|for life|for ?ever|one[ -](?:time|off)|(?:pay|paid|payment) once|(?:single|one) payment/i;

/**
 * What the area shows in words, with what a screen reader or a tooltip adds to it. Content drawn by a style sheet or in
 * a picture escapes it.
 */
async function wordsShown(area: Locator): Promise<string> {
  return area.evaluate((root) => {
    const attributes = ['aria-label', 'alt', 'title', 'placeholder', 'value'];
    const shown = [root, ...root.querySelectorAll('*')].filter((el) => el.checkVisibility());
    const added = shown.flatMap((el) => attributes.map((name) => el.getAttribute(name) ?? '')).filter((text) => text !== '');
    return [(root as HTMLElement).innerText, ...added].join(' | ');
  });
}

/**
 * The different prices the area shows, each as "<amount> a <period>", "<amount> once" for one with no period, or the
 * words themselves for money with no amount. The amount is a number alone for US dollars or no currency, and a number
 * with its currency as shown for any other ("3 euros a month"). So one price in US dollars shown twice, or in two
 * wordings, is one price here, and the same number in another currency is a different price.
 */
async function pricesShown(area: Locator): Promise<string[]> {
  const prices = [...(await wordsShown(area)).matchAll(PRICE)].map(([words]) => {
    const number = new RegExp(AMOUNT).exec(words)?.[0];
    if (number === undefined) return words;
    const currency = new RegExp(MONEY, 'iu').exec(words)?.[0] ?? '';
    const inUsDollars = currency === '' || new RegExp(`^${US_DOLLARS}$`, 'iu').test(currency);
    const amount = `${Number(number.replaceAll(',', ''))}${inUsDollars ? '' : ` ${currency.toLowerCase()}`}`;
    const period = /month|year|annual|week|da[yi]/i.exec(words)?.[0].toLowerCase();
    if (period === undefined) return `${amount} once`;
    return `${amount} a ${{ annual: 'year', dai: 'day' }[period] ?? period}`;
  });
  return [...new Set(prices)].sort();
}

/** The area shows one price a month and one a year, each in US dollars or with no currency, and no other. */
async function expectMonthlyAndYearlyPrice(area: Locator, where: string): Promise<void> {
  await expect
    .poll(() => pricesShown(area), { message: `the prices ${where} shows: one a month and one a year` })
    .toEqual(expect.arrayContaining([expect.stringMatching(/^\S+ a month$/), expect.stringMatching(/^\S+ a year$/)]));
  expect(await pricesShown(area), `the prices ${where} shows`).toHaveLength(2);
}

function itemsOfTodaysList(page: Page): Locator {
  // A copy of `TodayScreen.habitItems` in screens.ts, which says how it tells a habit's item.
  return page
    .getByRole('list', { name: todayNames.habitsList, exact: true })
    .getByRole('listitem')
    .filter({ has: page.getByRole('button') });
}

/** Opens the history view by its link on the main screen open in `page`, and waits for its heading and a habit's row. */
async function openHistory(page: Page): Promise<void> {
  await page.getByRole('link', { name: todayNames.history, exact: true }).click();
  await expect(page.getByRole('heading', { level: 1, name: historyNames.heading, exact: true })).toBeVisible();
  await expect(page.getByRole('group').first(), "the history view's first habit row").toBeVisible();
}

/** The user is looking at Settings, with its row "Full version"; gives back the page and that row. */
async function settingsOnScreen(tracker: HabitTracker): Promise<{ page: Locator; fullVersion: Locator }> {
  const page = await tracker.lookingAt();
  expect(new URL(page.url()).pathname, 'the page the user is looking at').toBe(SettingsScreen.path);
  await expect(page.getByRole('heading', { level: 1, name: settingsNames.heading, exact: true })).toBeVisible();
  const fullVersion = page.getByRole('region', { name: settingsNames.fullVersion, exact: true });
  await expect(fullVersion, 'the row "Full version" in settings').toBeVisible();
  return { page: page.locator('body'), fullVersion };
}

/** The user has `count` habits that are not archived, through the HTTP API and on the habit tracker opened afresh. */
async function expectActiveHabits(tracker: HabitTracker, count: number): Promise<string[]> {
  const names = (await tracker.api.today()).habits.map((h) => h.name);
  expect(names, 'the active habits').toHaveLength(count);
  await tracker.lookAfresh(async ({ page }) => {
    await expect(itemsOfTodaysList(page), "the habits of the list of today's habits").toHaveCount(count);
  });
  return names;
}

/** The user's tab shows the list to choose from: a checkbox they can check for each of the habits, and for no other. */
async function expectListToChooseFrom(tracker: HabitTracker, habits: string[]): Promise<void> {
  const page = await tracker.lookingAt();
  const dialog = page.getByRole('dialog', { name: chooseActiveNames.dialog, exact: true });
  await expect(dialog, `the dialog "${chooseActiveNames.dialog}"`).toBeVisible();
  const list = dialog.getByRole('list', { name: chooseActiveNames.list, exact: true });
  await expect(list.getByRole('checkbox'), 'the habits to choose from').toHaveCount(habits.length);
  for (const habit of habits) {
    await expect(list.getByRole('checkbox', { name: habit, exact: true }), `the checkbox of "${habit}"`).toBeEnabled();
  }
  await expect(dialog.getByRole('button', { name: chooseActiveNames.keep, exact: true })).toBeVisible();
}

async function expectTodaysListShows(tracker: HabitTracker, habits: string[]): Promise<void> {
  await tracker.lookAfresh(async ({ page }) => {
    const items = itemsOfTodaysList(page);
    await expect(items, "the habits of the list of today's habits").toHaveCount(habits.length);
    for (const habit of habits) {
      const button = page.getByRole('button', { name: habit, exact: true });
      await expect(items.filter({ has: button }), `"${habit}" in the list of today's habits`).toHaveCount(1);
    }
  });
}

/**
 * Runs `look` with the habits active, since no answer of the product shows an archived habit's days (test-handover.md,
 * "Water and Stretch keep their check-ins"), and then puts each habit back as it was.
 */
async function whileActive(tracker: HabitTracker, habits: string[], look: () => Promise<void>): Promise<void> {
  const active = (await tracker.api.today()).habits.map((h) => h.name);
  const toRestore = habits.filter((h) => !active.includes(h));
  // As many others as are restored make room for them under the free limit.
  const aside = active.filter((h) => !habits.includes(h)).slice(0, toRestore.length);
  for (const habit of aside) await tracker.api.archive(habit);
  for (const habit of toRestore) await tracker.api.restore(habit);
  await look();
  for (const habit of toRestore) await tracker.api.archive(habit);
  for (const habit of aside) await tracker.api.restore(habit);
}

/** The history view shows each habit done on every day a Given marked it done. */
async function expectCheckInsKept(tracker: HabitTracker, visitor: Visitor, habits: string[]): Promise<void> {
  await whileActive(tracker, habits, () =>
    tracker.lookAfresh(async ({ page }) => {
      await openHistory(page);
      for (const habit of habits) {
        const days = visitor.checkIns?.get(habit);
        if (!days?.length) throw new Error(`No step before this one gave "${habit}" a check-in to keep`);
        const row = page.getByRole('group', { name: habit, exact: true });
        for (const day of days) {
          const done = row.getByRole('button', { name: historyNames.day(habit, day.text), exact: true, pressed: true });
          await expect(done, `"${habit}" done on ${day.text}`).toHaveCount(1);
        }
      }
    }),
  );
}

/**
 * Neither the list of today's habits, nor the history view, nor the list of archived habits shows a price. Each is read
 * once it shows a habit, since a page still loading shows no price either.
 */
async function expectNoPriceOutsideSettings(tracker: HabitTracker): Promise<void> {
  await tracker.lookAfresh(async ({ page }) => {
    const expectNoPrice = async (where: string) =>
      expect(await pricesShown(page.locator('body')), `the prices ${where} shows`).toEqual([]);
    const openToday = async () => {
      await page.getByRole('link', { name: historyNames.today, exact: true }).click();
      await expect(itemsOfTodaysList(page).first(), "a habit in the list of today's habits").toBeVisible();
    };

    await expect(itemsOfTodaysList(page).first(), "a habit in the list of today's habits").toBeVisible();
    await expectNoPrice("the list of today's habits");

    await openHistory(page);
    await expectNoPrice('the history view');

    await openToday();
    await page.getByRole('link', { name: todayNames.archivedHabits, exact: true }).click();
    await expect(page.getByRole('heading', { level: 1, name: archivedNames.heading, exact: true })).toBeVisible();
    const archived = page.getByRole('list', { name: archivedNames.list, exact: true }).getByRole('listitem');
    await expect(archived.first(), 'a habit in the list of archived habits').toBeVisible();
    await expectNoPrice('the list of archived habits');
  });
}

Then('the user has {count} active habits', async ({ tracker }, count: number) => {
  await expectActiveHabits(tracker, count);
});

Then('the user still has {count} active habits', async ({ tracker, visitor }, count: number) => {
  if (!visitor.activeHabits) throw new Error('No step before this one gave the user active habits');
  // "Still": they are the ones the user had, not as many others.
  const names = await expectActiveHabits(tracker, count);
  expect([...names].sort(), 'the active habits').toEqual([...visitor.activeHabits].sort());
});

Then('the offer to pay appears', async ({ tracker }) => {
  const offer = (await tracker.lookingAt()).getByRole('dialog', { name: offerNames.dialog, exact: true });
  await expect(offer, 'the offer to pay').toBeVisible();
  await expectMonthlyAndYearlyPrice(offer, 'the offer to pay');
});

Then(
  'the user is shown a list of {habits} to choose which three stay active',
  async ({ tracker }, habits: string[]) => {
    await expectListToChooseFrom(tracker, habits);
  },
);

Then("the list of today's habits shows {habits}", async ({ tracker }, habits: string[]) => {
  await expectTodaysListShows(tracker, habits);
});

Then('nothing is lost: {habits} keep their check-ins', async ({ tracker, visitor }, habits: string[]) => {
  await expectCheckInsKept(tracker, visitor, habits);
});

Then(
  'the user sees the full version offered at {int} US dollars a month and {int} a year',
  async ({ tracker }, monthly: number, yearly: number) => {
    const { fullVersion } = await settingsOnScreen(tracker);
    const prices = fullVersion.getByRole('list', { name: settingsNames.prices, exact: true });
    await expect(prices.getByText(`${monthly} US dollars a month`, { exact: true }), 'the monthly price').toBeVisible();
    await expect(prices.getByText(`${yearly} US dollars a year`, { exact: true }), 'the yearly price').toBeVisible();
  },
);

Then('these are the only two prices shown', async ({ tracker }) => {
  // "These" are the two the step before this one saw here, so when the page shows two prices, it shows those two.
  const { page } = await settingsOnScreen(tracker);
  expect(await pricesShown(page), 'the prices settings shows').toHaveLength(2);
});

Then('no lifetime price is shown', async ({ tracker }) => {
  const { page } = await settingsOnScreen(tracker);
  // Whatever the page calls a lifetime price, it is not for a month or a year. So any price that is not is refused, one
  // for a week or a day and money with no amount among them.
  const others = (await pricesShown(page)).filter((price) => !/ a (?:month|year)$/.test(price));
  expect(others, 'the prices settings shows that are not for a month or a year').toEqual([]);
  expect(await wordsShown(page), 'the words of settings').not.toMatch(LIFETIME);
});

Then('the prices are shown in settings', async ({ tracker }) => {
  const { fullVersion } = await settingsOnScreen(tracker);
  await expectMonthlyAndYearlyPrice(fullVersion, 'the row "Full version" in settings');
});

Then(
  "no price is shown in the list of today's habits, the history view or the list of archived habits",
  async ({ tracker }) => {
    await expectNoPriceOutsideSettings(tracker);
  },
);

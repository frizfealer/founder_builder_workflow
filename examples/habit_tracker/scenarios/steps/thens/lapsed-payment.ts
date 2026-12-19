// The Then steps of slice 3 of build step 4: what a user keeps once a payment has lapsed or a cancelled subscription has
// run out (features/07-sign-in-payment-free-limit.feature), and the checks they call. Each check builds its locators here
// from the names in screens.ts, for the reasons the top of categories.ts gives.
import { expect, type Locator, type Page } from '@playwright/test';
import { Then, type Visitor } from '../fixtures';
import { dayOf, daysAfter } from '../parameters';
import {
  chooseWorkingNames,
  historyNames,
  offerNames,
  payButtons,
  paymentPageNames,
  readOnlyWarningNames,
  todayNames,
} from '../screens';
import type { HabitTracker } from '../tracker';

function activeHabits(visitor: Visitor): string[] {
  if (!visitor.activeHabits) throw new Error('No step before this one gave the user active habits');
  return visitor.activeHabits;
}

function itemOf(page: Page, habit: string): Locator {
  // A copy of `TodayScreen.habitItem` in screens.ts.
  return page
    .getByRole('list', { name: todayNames.habitsList, exact: true })
    .getByRole('listitem')
    .filter({ has: page.getByRole('button', { name: habit, exact: true }) });
}

/**
 * On the habit tracker opened afresh, the user taps each habit, which shows it done, and it is still done when the habit
 * tracker is opened again. A habit already done today is first tapped to undo that. Each habit is left done today.
 */
async function expectCanCheckIn(tracker: HabitTracker, visitor: Visitor, habits: string[]): Promise<void> {
  const today = dayOf((await tracker.api.today()).today);
  await tracker.lookAfresh(async ({ page }) => {
    for (const habit of habits) {
      const item = itemOf(page, habit);
      const button = item.getByRole('button', { name: habit, exact: true });
      await expect(button, `the round button of "${habit}"`).toBeEnabled();
      await expect(item.getByText(todayNames.readOnly, { exact: true }), `"${habit}" marked read-only`).toHaveCount(0);
      const tapToShow = async (done: boolean) => {
        await button.click();
        await expect(button, `"${habit}" ${done ? 'done' : 'not done'} after a tap`).toHaveAttribute('aria-pressed', `${done}`);
      };
      if ((await button.getAttribute('aria-pressed')) === 'true') await tapToShow(false);
      await tapToShow(true);
    }
  });
  await tracker.lookAfresh(async ({ page }) => {
    for (const habit of habits) {
      const done = itemOf(page, habit).getByRole('button', { name: habit, exact: true, pressed: true });
      await expect(done, `"${habit}" done, on the habit tracker opened again`).toBeVisible();
    }
  });
  const checkIns = (visitor.checkIns ??= new Map());
  for (const habit of habits) checkIns.set(habit, [...(checkIns.get(habit) ?? []), today]);
}

/**
 * The habit is shown on the main screen and in the history view, marked read-only, with no day there that can be tapped;
 * and the HTTP API, which a later app calls as the page does (AD-2), refuses to check it in today or yesterday and to
 * edit it, with the 403 test-handover.md gives ("Lapsed and cancelled payments").
 */
export async function expectReadOnly(tracker: HabitTracker, habit: string): Promise<void> {
  await tracker.lookAfresh(async ({ page }) => {
    const item = itemOf(page, habit);
    await expect(item.getByText(todayNames.readOnly, { exact: true }), `"${habit}" marked read-only`).toBeVisible();
    await expect(item.getByRole('button', { name: habit, exact: true }), `the round button of "${habit}"`).toBeDisabled();

    await page.getByRole('link', { name: todayNames.history, exact: true }).click();
    await expect(page.getByRole('heading', { level: 1, name: historyNames.heading, exact: true })).toBeVisible();
    const row = page.getByRole('group', { name: habit, exact: true });
    await expect(row.getByText(historyNames.readOnly, { exact: true }), `"${habit}" marked read-only in the history view`)
      .toBeVisible();
    await expect(row.getByRole('button'), `the days of "${habit}"`).not.toHaveCount(0);
    await expect(row.getByRole('button', { disabled: false }), `the days of "${habit}" that can be tapped`).toHaveCount(0);
  });

  const { today, habits } = await tracker.api.today();
  const stored = habits.find((h) => h.name === habit);
  if (!stored) throw new Error(`The user has no active habit named "${habit}"`);
  for (const day of [dayOf(today), daysAfter(dayOf(today), -1)]) {
    const status = await tracker.api.tryToMarkDone(habit, day.iso);
    expect(status, `the HTTP API's answer to marking "${habit}" done on ${day.text}`).toBe(403);
  }
  const edit = await tracker.api.tryToEdit(stored.id, { name: stored.name, colour: stored.colour, icon: stored.icon });
  expect(edit.status, `the HTTP API's answer to an edit of "${habit}"`).toBe(403);
}

/**
 * Each of the user's habits is still on the main screen, and the history view shows it done on every day the scenario's
 * steps marked it done. Only the 90 days the history view opens with are read: a check-in before them fails the check.
 */
async function expectNothingDeleted(tracker: HabitTracker, visitor: Visitor): Promise<void> {
  const habits = activeHabits(visitor);
  await tracker.lookAfresh(async ({ page }) => {
    for (const habit of habits) {
      await expect(itemOf(page, habit), `"${habit}" in the list of today's habits`).toHaveCount(1);
    }
    await page.getByRole('link', { name: todayNames.history, exact: true }).click();
    await expect(page.getByRole('heading', { level: 1, name: historyNames.heading, exact: true })).toBeVisible();
    for (const habit of habits) {
      const days = visitor.checkIns?.get(habit);
      if (!days?.length) throw new Error(`No step before this one gave "${habit}" a check-in that could be deleted`);
      const row = page.getByRole('group', { name: habit, exact: true });
      for (const day of days) {
        const done = row.getByRole('button', { name: historyNames.day(habit, day.text), exact: true, pressed: true });
        await expect(done, `"${habit}" done on ${day.text}`).toHaveCount(1);
      }
    }
  });
}

function warningOn(page: Page): Locator {
  return page.getByRole('region', { name: readOnlyWarningNames.heading, exact: true });
}

/**
 * The screen the user looks at shows the warning with its two ways out; each is then followed in a tab of its own, so
 * the user's tab keeps the warning: one leads by the offer to a page that can be paid, the other to a choice of three of
 * the user's habits, which is not made.
 */
async function expectReadOnlyWarning(tracker: HabitTracker, visitor: Visitor): Promise<void> {
  const habits = activeHabits(visitor);
  const warning = warningOn(await tracker.lookingAt());
  await expect(warning, 'the warning that some habits are read-only').toBeVisible();
  for (const name of [readOnlyWarningNames.pay, readOnlyWarningNames.choose]) {
    await expect(warning.getByRole('button', { name, exact: true }), `"${name}" in the warning`).toBeEnabled();
  }

  await tracker.lookAfresh(async ({ page }) => {
    await warningOn(page).getByRole('button', { name: readOnlyWarningNames.pay, exact: true }).click();
    const offer = page.getByRole('dialog', { name: offerNames.dialog, exact: true });
    await expect(offer, 'the offer to pay').toBeVisible();
    await offer.getByRole('button', { name: payButtons.month, exact: true }).click();
    await expect(page.getByRole('heading', { level: 1, name: paymentPageNames.heading, exact: true })).toBeVisible();
    await expect(page.getByRole('button', { name: paymentPageNames.pay, exact: true })).toBeEnabled();
  });

  await tracker.lookAfresh(async ({ page }) => {
    await warningOn(page).getByRole('button', { name: readOnlyWarningNames.choose, exact: true }).click();
    const dialog = page.getByRole('dialog', { name: chooseWorkingNames.dialog, exact: true });
    const list = dialog.getByRole('list', { name: chooseWorkingNames.list, exact: true });
    await expect(list.getByRole('checkbox'), 'the habits to choose from').toHaveCount(habits.length);
    for (const habit of habits) {
      await expect(list.getByRole('checkbox', { name: habit, exact: true }), `the checkbox of "${habit}"`).toBeEnabled();
    }
    // The last three, since the first three can be the ones that work before any choice.
    for (const habit of habits.slice(-3)) await list.getByRole('checkbox', { name: habit, exact: true }).check();
    await expect(dialog.getByRole('button', { name: chooseWorkingNames.keep, exact: true })).toBeEnabled();
  });
}

Then('the user can check in all {count} habits', async ({ tracker, visitor }, count: number) => {
  const habits = activeHabits(visitor);
  expect(habits, 'the habits the steps before this one gave the user').toHaveLength(count);
  await expectCanCheckIn(tracker, visitor, habits);
});

Then('the user can check in {habits}', async ({ tracker, visitor }, habits: string[]) => {
  await expectCanCheckIn(tracker, visitor, habits);
});

Then('{string} is still read-only', async ({ tracker }, habit: string) => {
  await expectReadOnly(tracker, habit);
});

Then('nothing is deleted', async ({ tracker, visitor }) => {
  await expectNothingDeleted(tracker, visitor);
});

Then(
  'the user sees a warning that offers to pay, or to choose which three habits keep working',
  async ({ tracker, visitor }) => {
    await expectReadOnlyWarning(tracker, visitor);
  },
);

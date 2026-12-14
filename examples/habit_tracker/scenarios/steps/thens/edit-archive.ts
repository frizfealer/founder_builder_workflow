// The Then steps of slice 4 of build step 3: editing, archiving, restoring, deleting and ordering habits
// (features/06-edit-archive-reorder-delete.feature), and the checks they call. '"<habit>" is in the list of today's
// habits' and "the list of today's habits shows ..., in that order" are slice 1's, in habits.ts. A sentence that says
// what the user cannot do is checked as something absent and as something present: the dialog or screen the absence
// is looked for in must be shown first, or the absence check would pass on a page that never showed it.
import { expect, type Locator } from '@playwright/test';
import { Then } from '../fixtures';
import type { Day } from '../parameters';
import {
  ArchivedScreen,
  HistoryScreen,
  archivedNames,
  editHabitNames,
  habitColours,
  historyNames,
  todayNames,
  type HabitColour,
  type TodayScreen,
} from '../screens';
import type { HabitTracker } from '../tracker';
import { showDay } from './history';
import type { TodayChecks } from './tracer-checks';

/**
 * A control that would choose how a habit is tracked: its accessible name speaks of tracking, of yes or no, of a count,
 * a measure or a mode. Kept here, in the append-only folder, so that what "cannot change the tracking mode" looks for
 * cannot change once a scenario relies on it.
 */
const TRACKING_MODE = /track|yes[ -]or[ -]no|\bcount\b|measure|\bmode\b/i;

/** A control that would delete a habit. Kept here for the same reason as `TRACKING_MODE`. */
const DELETE = /\bdelete\b|\bremove\b/i;

/**
 * The ARIA widget roles a user chooses or acts with (WAI-ARIA 1.2, "Widget roles", without progressbar, scrollbar,
 * separator and tabpanel, which offer no choice), and 'group', which names a set of them, as a fieldset "Tracking"
 * would.
 */
const CONTROL_ROLES = [
  'button', 'checkbox', 'combobox', 'grid', 'gridcell', 'group', 'link', 'listbox', 'menu', 'menubar', 'menuitem',
  'menuitemcheckbox', 'menuitemradio', 'option', 'radio', 'radiogroup', 'searchbox', 'slider', 'spinbutton', 'switch',
  'tab', 'tablist', 'textbox', 'tree', 'treegrid', 'treeitem',
] as const;

/**
 * Sees the controls in the page now, shown or hidden, such as those of a closed menu. A control the page adds only when
 * something is opened, or one named in words `named` does not match, escapes it; the HTTP API half of each Then covers
 * a server that would make the change.
 */
async function expectNoControl(area: Locator, named: RegExp, where: string): Promise<void> {
  for (const role of CONTROL_ROLES) {
    await expect(area.getByRole(role, { name: named, includeHidden: true }), `a ${role} named like ${named} in ${where}`)
      .toHaveCount(0);
  }
}

/**
 * A copy of `onScreenAndAfresh` in habits.ts, which says what it does. That file does not export it, and this folder
 * is append-only, so habits.ts cannot be changed to export it.
 */
async function onScreenAndAfresh(tracker: HabitTracker, check: (screen: TodayScreen) => Promise<void>): Promise<void> {
  await check(await tracker.screen());
  await tracker.lookAfresh(check);
}

/** The today screen is shown, and no item of its list is the habit's. */
async function expectNotInList(screen: TodayScreen, habit: string): Promise<void> {
  await expect(screen.shown, "the list of today's habits, or the invitation when there is none").toBeVisible();
  await expect(screen.habitItem(habit), `"${habit}" in the list of today's habits`).toHaveCount(0);
}

async function expectInListWithColour(screen: TodayScreen, habit: string, colour: HabitColour): Promise<void> {
  const item = screen.habitItem(habit);
  await expect(item, `"${habit}" in the list of today's habits`).toHaveCount(1);
  await expect(item.getByRole('button', { name: habit, exact: true })).toHaveCSS('border-color', habitColours[colour].border);
}

/**
 * Hands `look` the history view, opened by its link on the main screen in a tab of its own, as the server now has it,
 * once its heading and its first habit's row, or the text for no habit, are shown: without that wait, a check that a
 * habit has no row would pass on the main screen. The wait copies that of `HistoryScreen.openFrom` in screens.ts,
 * which is not append-only: a later slice could weaken it there, under a Then this slice made.
 */
async function historyAfresh(tracker: HabitTracker, look: (view: HistoryScreen) => Promise<void>): Promise<void> {
  await tracker.lookAfresh(async (screen) => {
    await screen.page.getByRole('link', { name: todayNames.history, exact: true }).click();
    const view = new HistoryScreen(screen.page);
    await expect(view.heading, 'the heading of the history view').toBeVisible();
    const noHabit = screen.page.getByText(historyNames.noHabit, { exact: true });
    await expect(view.rows.first().or(noHabit), "the history view's first habit row, or the text for no habit")
      .toBeVisible();
    await look(view);
  });
}

/**
 * Hands `look` the list of archived habits, opened by its link on the main screen in a tab of its own, once its
 * heading and its list, or the text for no archived habit, are shown. The wait copies that of `ArchivedScreen.openFrom`
 * in screens.ts, for the reasons `historyAfresh` gives.
 */
async function archivedAfresh(tracker: HabitTracker, look: (list: ArchivedScreen) => Promise<void>): Promise<void> {
  await tracker.lookAfresh(async (screen) => {
    await screen.archivedHabitsLink.click();
    const list = new ArchivedScreen(screen.page);
    await expect(list.heading, 'the heading of the list of archived habits').toBeVisible();
    const noArchivedHabit = screen.page.getByText(archivedNames.noArchivedHabit, { exact: true });
    await expect(list.list.or(noArchivedHabit), 'the list of archived habits, or the text for no archived habit')
      .toBeVisible();
    await look(list);
  });
}

async function expectInArchivedList(list: ArchivedScreen, habit: string): Promise<void> {
  await expect(list.item(habit), `"${habit}" in the list of archived habits`).toHaveCount(1);
  await expect(list.restoreButton(habit)).toBeVisible();
}

/**
 * The dialog "Edit habit" the user has open is the habit's form, with its name, colours and icons; none of its
 * controls chooses how the habit is tracked; and the HTTP API, which a later app calls as the page does (AD-2), refuses
 * an edit that keeps the habit's name, colour and icon and asks to track it by count, with the reason test-handover.md
 * gives ("Editing, archiving, deleting and ordering habits").
 */
async function expectTrackingModeFixed(tracker: HabitTracker, habit: string): Promise<void> {
  const screen = await tracker.screen();
  const dialog = screen.editDialog;
  await expect(dialog, 'the dialog "Edit habit"').toBeVisible();
  await expect(dialog.getByRole('textbox', { name: editHabitNames.nameField, exact: true }), 'the name in the dialog').toHaveValue(habit);
  await expect(dialog.getByRole('radio'), "the dialog's colours and icons").not.toHaveCount(0);
  await expectNoControl(dialog, TRACKING_MODE, 'the dialog "Edit habit"');
  const stored = (await tracker.api.today()).habits.find((h) => h.name === habit);
  if (!stored) throw new Error(`The user has no habit named "${habit}" in the list of today's habits`);
  const answer = await tracker.api.tryToEdit(stored.id, {
    name: stored.name, colour: stored.colour, icon: stored.icon, tracking: 'count',
  });
  expect(answer, `the HTTP API's answer to tracking "${habit}" by count`).toEqual({
    status: 400,
    body: { error: "only a habit's name, colour and icon can be changed" },
  });
}

/**
 * A tap presses the habit's round button on `screen` and a second tap releases it, as a yes-or-no habit's does
 * (test-handover.md, "Editing, archiving, deleting and ordering habits"); it ends as it began.
 */
async function expectYesOrNo(screen: TodayChecks, habit: string): Promise<void> {
  const button = screen.habitItem(habit).getByRole('button', { name: habit, exact: true });
  await expect(button, `the round button of "${habit}"`).toBeVisible();
  const done = (await button.getAttribute('aria-pressed')) === 'true';
  await screen.tap(habit);
  await screen.expectDoneToday(habit, !done);
  await screen.tap(habit);
  await screen.expectDoneToday(habit, done);
}

/**
 * The habit is on the main screen with its "Edit", and neither the main screen nor its dialog "Edit habit" has a
 * control to delete; the list of archived habits is shown with no item and no "Delete" for it; and the HTTP API
 * refuses to delete it, which leaves it in the list of today's habits.
 */
async function expectCannotDelete(tracker: HabitTracker, habit: string): Promise<void> {
  await tracker.lookAfresh(async (screen) => {
    await expect(screen.habitItem(habit), `"${habit}" in the list of today's habits`).toHaveCount(1);
    await expectNoControl(screen.page.locator('body'), DELETE, 'the main screen');
    const dialog = await screen.openEditDialog(habit);
    await expect(dialog.getByRole('button'), 'the buttons of the dialog "Edit habit"').not.toHaveCount(0);
    await expectNoControl(dialog, DELETE, 'the dialog "Edit habit"');
  });
  await archivedAfresh(tracker, async (list) => {
    await expect(list.item(habit), `"${habit}" in the list of archived habits`).toHaveCount(0);
    await expect(list.deleteButton(habit), `the button to delete "${habit}"`).toHaveCount(0);
  });
  const status = await tracker.api.tryToDelete(habit);
  expect(status, `the HTTP API's answer to deleting "${habit}"`).toBe(409);
  expect((await tracker.api.today()).habits.map((h) => h.name), "the habits of today's list").toContain(habit);
}

Then(
  "{string} is in the list of today's habits with the colour {colour}",
  async ({ tracker }, habit: string, colour: HabitColour) => {
    await onScreenAndAfresh(tracker, (screen) => expectInListWithColour(screen, habit, colour));
  },
);

Then("no habit named {string} is in the list of today's habits", async ({ tracker }, habit: string) => {
  await onScreenAndAfresh(tracker, (screen) => expectNotInList(screen, habit));
});

Then("{string} is not in the list of today's habits", async ({ tracker }, habit: string) => {
  await onScreenAndAfresh(tracker, (screen) => expectNotInList(screen, habit));
});

Then('the user cannot change the tracking mode of {string}', async ({ tracker }, habit: string) => {
  await expectTrackingModeFixed(tracker, habit);
});

Then('{string} is still a yes-or-no habit', async ({ tracker }, habit: string) => {
  await tracker.lookAfresh((screen) => expectYesOrNo(screen, habit));
});

Then('{string} is not in the history view', async ({ tracker }, habit: string) => {
  await historyAfresh(tracker, async (view) => {
    await expect(view.row(habit), `the row of "${habit}"`).toHaveCount(0);
  });
});

Then('{string} is in the history view, done on {day}', async ({ tracker }, habit: string, day: Day) => {
  await historyAfresh(tracker, async (view) => {
    await expect(view.row(habit), `the row of "${habit}"`).toHaveCount(1);
    expect(await showDay(view, habit, day.text), `${day.text} shown for "${habit}"`).toBe(true);
    await expect(view.dayButton(habit, day.text, true), `"${habit}" done on ${day.text}`).toHaveCount(1);
  });
});

Then('{string} is in the list of archived habits', async ({ tracker }, habit: string) => {
  // The list the user is looking at, when it is that list, and the list as the server now has it.
  const page = await tracker.lookingAt();
  if (new URL(page.url()).pathname === ArchivedScreen.path) await expectInArchivedList(new ArchivedScreen(page), habit);
  await archivedAfresh(tracker, (list) => expectInArchivedList(list, habit));
});

Then('the user cannot delete {string}', async ({ tracker }, habit: string) => {
  await expectCannotDelete(tracker, habit);
});

// The Then steps of slice 5 of build step 3: categories (features/13-categories.feature), and the checks they call.
// Each check reads the page through locators it builds here from the names in screens.ts, so a later slice that
// changes a screen's methods cannot weaken what these sentences promise. The one screen method a check calls,
// `TodayScreen.openEditDialog`, only opens the habit's dialog: the check then finds the dialog itself and reads the
// habit's name in it.
import { expect, type Locator, type Page } from '@playwright/test';
import { Then } from '../fixtures';
import { editHabitNames, todayNames } from '../screens';
import type { HabitTracker } from '../tracker';

function editDialogOn(page: Page): Locator {
  return page.getByRole('dialog', { name: editHabitNames.dialog, exact: true });
}

/** The group "Categories" of the dialog "Edit habit", once the dialog and the group are shown. */
async function categoriesOf(dialog: Locator): Promise<Locator> {
  await expect(dialog, 'the dialog "Edit habit"').toBeVisible();
  const group = dialog.getByRole('group', { name: editHabitNames.categoriesGroup, exact: true });
  await expect(group, 'the group "Categories" of the dialog "Edit habit"').toBeVisible();
  return group;
}

/**
 * The habit is in each of the categories: through the HTTP API, they are among its `categories`; on the page, opened
 * afresh, they are checked in the group "Categories" of its dialog "Edit habit" (test-handover.md, "Reading a habit's
 * categories").
 */
async function expectInCategories(tracker: HabitTracker, habit: string, categories: string[]): Promise<void> {
  const stored = (await tracker.api.today()).habits.filter((h) => h.name === habit);
  expect(stored, `the habits named "${habit}"`).toHaveLength(1);
  for (const category of categories) {
    expect(stored[0].categories, `the categories of "${habit}" through the HTTP API`).toContain(category);
  }
  await tracker.lookAfresh(async (screen) => {
    await screen.openEditDialog(habit);
    const dialog = editDialogOn(screen.page);
    const group = await categoriesOf(dialog);
    await expect(dialog.getByRole('textbox', { name: editHabitNames.nameField, exact: true }), 'the name in the dialog')
      .toHaveValue(habit);
    for (const category of categories) {
      const box = group.getByRole('checkbox', { name: category, exact: true });
      await expect(box, `the checkbox "${category}" of "${habit}"`).toHaveCount(1);
      await expect(box, `the checkbox "${category}" of "${habit}"`).toBeChecked();
    }
  });
}

/**
 * The dialog "Edit habit" the user has open offers, in its group "Categories", exactly the ready-made list `names`, in
 * that order, followed by the categories the scenario's steps created and nothing else; and through the HTTP API the
 * ready-made categories are `names`, in that order, and the user's own are those `created`. So a list of one more or
 * one fewer, on the page or in the HTTP API, fails, and so does a category of the user's own that no step created.
 */
async function expectReadyMadeList(tracker: HabitTracker, names: string[], created: string[]): Promise<void> {
  const group = await categoriesOf(editDialogOn((await tracker.screen()).page));
  const { categories } = await tracker.api.today();
  expect(categories.filter((c) => c.readyMade).map((c) => c.name), 'the ready-made list through the HTTP API')
    .toEqual(names);
  const own = categories.filter((c) => !c.readyMade).map((c) => c.name);
  expect([...own].sort(), "the user's own categories through the HTTP API: those the scenario's steps created")
    .toEqual([...created].sort());
  const offered = [...names, ...own];
  const boxes = group.getByRole('checkbox');
  await expect(boxes, 'the checkboxes of the group "Categories"').toHaveCount(offered.length);
  for (const [place, name] of offered.entries()) {
    await expect(boxes.nth(place), `checkbox ${place + 1} of the group "Categories"`).toHaveAccessibleName(name);
  }
}

/** The list of today's habits on the screen the user is looking at holds one item, the habit's. */
async function expectListShowsOnly(tracker: HabitTracker, habit: string): Promise<void> {
  const page = (await tracker.screen()).page;
  const list = page.getByRole('list', { name: todayNames.habitsList, exact: true });
  await expect(list, "the list of today's habits").toBeVisible();
  // A copy of `TodayScreen.habitItems` in screens.ts, which says how it tells a habit's item: screens.ts is not
  // append-only, and a later slice could weaken it there, under this Then. The two change together.
  const items = list.getByRole('listitem').filter({ has: page.getByRole('button') });
  await expect(items, "the habits the list of today's habits shows").toHaveCount(1);
  await expect(items.first().getByRole('button', { name: habit, exact: true }), `the round button of "${habit}"`)
    .toBeVisible();
}

/** "fitness, art, study and evening": the names, in the sentence's order. */
function namesListed(words: string): string[] {
  return words.split(/, | and /);
}

Then('{string} is in {string}', async ({ tracker }, habit: string, category: string) => {
  await expectInCategories(tracker, habit, [category]);
});

Then('{string} is in both categories', async ({ tracker, visitor }, habit: string) => {
  const categories = visitor.categoriesPut;
  if (categories?.length !== 2) throw new Error('No step before this one put a habit in two categories');
  await expectInCategories(tracker, habit, categories);
});

Then(/^the ready-made list offers (.+)$/, async ({ tracker, visitor }, words: string) => {
  await expectReadyMadeList(tracker, namesListed(words), visitor.categoriesCreated ?? []);
});

Then("the list of today's habits shows {string} only", async ({ tracker }, habit: string) => {
  await expectListShowsOnly(tracker, habit);
});

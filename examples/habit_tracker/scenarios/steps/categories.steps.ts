// Givens and Whens of slice 5 of build step 3 (spec.md, "Build step 3, slice 5"): categories, in
// features/13-categories.feature. The Thens are in thens/categories.ts.
import { expect } from '@playwright/test';
import { Given, When, type Visitor } from './fixtures';
import type { HabitTracker } from './tracker';

/** Fails unless the category is one of the ready-made list, as a sentence that picks it "from the ready-made list" says. */
async function expectReadyMade(tracker: HabitTracker, category: string): Promise<void> {
  const readyMade = (await tracker.api.today()).categories.filter((c) => c.readyMade).map((c) => c.name);
  expect(readyMade, 'the ready-made list').toContain(category);
}

/** The user checks the categories in the habit's dialog "Edit habit" and saves it; fails when it is not saved. */
async function putIn(tracker: HabitTracker, visitor: Visitor, habit: string, categories: string[]): Promise<void> {
  visitor.categoriesPut = categories;
  await (await tracker.mainScreen()).editHabit(habit, { toCategories: categories });
}

/**
 * Remembers the category the scenario created; its name given again, in any case, means the same one (test-handover.md,
 * "Categories").
 */
function rememberCreated(visitor: Visitor, category: string): void {
  const created = visitor.categoriesCreated ?? [];
  if (!created.some((c) => c.toLowerCase() === category.toLowerCase())) created.push(category);
  visitor.categoriesCreated = created;
}

Given('the user also has the habits {habits}', async ({ tracker }, habits: string[]) => {
  await tracker.api.createHabitsInOrder(habits);
});

Given('the user has created the category {string}', async ({ tracker, visitor }, category: string) => {
  await tracker.api.createCategory(category);
  rememberCreated(visitor, category);
});

Given('only {string} is in the category {string}', async ({ tracker, visitor }, habit: string, category: string) => {
  await tracker.api.createCategory(category);
  rememberCreated(visitor, category);
  for (const each of (await tracker.api.today()).habits) {
    const others = each.categories.filter((c) => c.toLowerCase() !== category.toLowerCase());
    await tracker.api.setCategories(each.id, each.name === habit ? [...others, category] : others);
  }
});

When(
  'the user puts {string} in the category {string} from the ready-made list',
  async ({ tracker, visitor }, habit: string, category: string) => {
    await expectReadyMade(tracker, category);
    await putIn(tracker, visitor, habit, [category]);
  },
);

When('the user puts {string} in {string}', async ({ tracker, visitor }, habit: string, category: string) => {
  await putIn(tracker, visitor, habit, [category]);
});

When(
  'the user puts {string} in {string} and in the category {string} from the ready-made list',
  async ({ tracker, visitor }, habit: string, own: string, readyMade: string) => {
    await expectReadyMade(tracker, readyMade);
    await putIn(tracker, visitor, habit, [own, readyMade]);
  },
);

When('the user chooses a category for {string}', async ({ tracker }, habit: string) => {
  // The dialog "Edit habit" stays open, its group "Categories" offering the categories (test-handover.md).
  await (await tracker.mainScreen()).openEditDialog(habit);
});

When('the user creates the category {string}', async ({ tracker, visitor }, category: string) => {
  await (await tracker.mainScreen()).createCategory(category);
  rememberCreated(visitor, category);
});

When("the user chooses {string} in the list of today's habits", async ({ tracker }, category: string) => {
  await (await tracker.mainScreen()).chooseCategory(category);
});

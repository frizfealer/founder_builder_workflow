// Givens and Whens of slice 4 of build step 3 (spec.md, "Build step 3, slice 4"): editing, archiving, restoring,
// deleting and ordering habits, in features/06-edit-archive-reorder-delete.feature. The Thens are in
// thens/edit-archive.ts.
import { Given, When } from './fixtures';
import { ArchivedScreen, type HabitColour } from './screens';
import type { HabitTracker } from './tracker';

/** The list of archived habits in the tab the user is looking at, opened from the main screen when it is not shown. */
async function archivedList(tracker: HabitTracker): Promise<ArchivedScreen> {
  const page = await tracker.lookingAt();
  if (new URL(page.url()).pathname === ArchivedScreen.path) return new ArchivedScreen(page);
  return ArchivedScreen.openFrom((await tracker.mainScreen()).page);
}

Given(
  'the user has a yes-or-no habit {string} with the colour {colour}',
  async ({ tracker }, habit: string, colour: HabitColour) => {
    // A habit created with no tracking named is tracked as yes or no (test-handover.md).
    await tracker.api.createHabit(habit, colour);
  },
);

Given('the user has a yes-or-no habit {string} that is not archived', async ({ tracker }, habit: string) => {
  // A habit just created is not archived.
  await tracker.api.createHabit(habit);
});

Given('the user has an archived habit {string}', async ({ tracker }, habit: string) => {
  await tracker.api.createArchivedHabit(habit);
});

When(
  'the user changes the name of {string} to {string} and its colour to {colour}',
  async ({ tracker }, habit: string, name: string, colour: HabitColour) => {
    await (await tracker.mainScreen()).editHabit(habit, { name, colour });
  },
);

When('the user edits {string}', async ({ tracker }, habit: string) => {
  // The dialog "Edit habit" stays open, for the Then steps to read.
  await (await tracker.mainScreen()).openEditDialog(habit);
});

When('the user archives {string}', async ({ tracker }, habit: string) => {
  await (await tracker.mainScreen()).archive(habit);
});

When('the user restores {string}', async ({ tracker }, habit: string) => {
  const archived = await archivedList(tracker);
  // An offer to pay is left open, for the steps after this one to read and answer. Otherwise, back to the main screen,
  // where the habit is used: a Then of today's habits reads the screen the user looks at.
  if ((await archived.restore(habit)) === 'restored') await archived.openToday();
});

When("the user drags {string} to the top of the list of today's habits", async ({ tracker }, habit: string) => {
  await (await tracker.mainScreen()).dragToTop(habit);
});

When('the user deletes {string} from the list of archived habits', async ({ tracker, visitor }, habit: string) => {
  // The dialog that asks for a confirmation stays open, for "the user confirms" or "the user does not confirm".
  await (await archivedList(tracker)).askToDelete(habit);
  visitor.deleteAsked = habit;
});

When('the user does not confirm', async ({ tracker, visitor }) => {
  const habit = visitor.deleteAsked;
  if (habit === undefined) throw new Error('No step before this one asked to delete a habit');
  await (await archivedList(tracker)).cancelDelete(habit);
});

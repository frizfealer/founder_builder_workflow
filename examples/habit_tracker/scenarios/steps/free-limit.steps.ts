// Givens and Whens of the free limit (spec.md, rule 8), the offer to pay (rule 8a) and the prices in Settings ("Build
// step 4", point 1), in features/07-sign-in-payment-free-limit.feature. The Thens are in thens/free-limit.ts, and in
// thens/payment.ts for the offer that a fourth habit brings.
import { Given, When, type Visitor } from './fixtures';
import { dayOf, daysAfter, type Day } from './parameters';
import { ArchivedScreen, ChooseActiveHabits, HistoryScreen, OfferToPay, SettingsScreen } from './screens';
import { signedInWithGoogle } from './sign-in.steps';
import type { HabitTracker } from './tracker';

// "A signed-in free user" is any signed-in user who has not paid (test-handover.md, "The free limit, the offer to pay
// and Settings").

/** Names that no sentence uses, so "the user adds a habit "Read"" adds a name the user does not have yet. */
export function unnamedHabits(count: number, kind: 'Active' | 'Archived'): string[] {
  return Array.from({ length: count }, (_, n) => `${kind} habit ${n + 1}`);
}

/** Creates the archived habits first, so `createArchivedHabit` sets none of the active ones aside to make room. */
async function createHabits(tracker: HabitTracker, visitor: Visitor, active: string[], archived: string[]): Promise<void> {
  for (const habit of archived) await tracker.api.createArchivedHabit(habit);
  await tracker.api.createHabitsInOrder(active);
  visitor.activeHabits = active;
}

/**
 * Three past days to mark the habit done on, remembered for "keep their check-ins". No two habits get the same day, so
 * days moved from one habit to another are seen; two of the days are older than the main screen's last 7, and all are
 * among the 90 days the history view opens with.
 */
async function chooseCheckIns(tracker: HabitTracker, visitor: Visitor, habit: string): Promise<Day[]> {
  const checkIns = (visitor.checkIns ??= new Map());
  const today = dayOf((await tracker.api.today()).today);
  const days = [1, 9, 40].map((back) => daysAfter(today, -(back + checkIns.size)));
  checkIns.set(habit, days);
  return days;
}

/** For a Given that names no check-in, before a Then that says check-ins are kept, which needs some to be there. */
export async function giveCheckIns(tracker: HabitTracker, visitor: Visitor, habits: string[]): Promise<void> {
  for (const habit of habits) {
    for (const day of await chooseCheckIns(tracker, visitor, habit)) await tracker.api.setDoneOn(habit, day.iso, true);
  }
}

Given('a signed-in free user', async ({ product, tracker }) => {
  await signedInWithGoogle(product, tracker);
});

Given('a signed-in free user with {count} active habits', async ({ product, tracker, visitor }, active: number) => {
  await signedInWithGoogle(product, tracker);
  await createHabits(tracker, visitor, unnamedHabits(active, 'Active'), []);
});

Given(
  'a signed-in free user with {count} active habits and {count} archived habits',
  async ({ product, tracker, visitor }, active: number, archived: number) => {
    await signedInWithGoogle(product, tracker);
    await createHabits(tracker, visitor, unnamedHabits(active, 'Active'), unnamedHabits(archived, 'Archived'));
  },
);

Given('a signed-in free user with an active habit and an archived habit', async ({ product, tracker, visitor }) => {
  await signedInWithGoogle(product, tracker);
  await createHabits(tracker, visitor, unnamedHabits(1, 'Active'), unnamedHabits(1, 'Archived'));
});

Given(
  'a signed-in free user with the active habits {habits}',
  async ({ product, tracker, visitor }, habits: string[]) => {
    await signedInWithGoogle(product, tracker);
    await createHabits(tracker, visitor, habits, []);
    await giveCheckIns(tracker, visitor, habits);
  },
);

Given('the user has an archived habit {string} with check-ins', async ({ tracker, visitor }, habit: string) => {
  const days = await chooseCheckIns(tracker, visitor, habit);
  await tracker.api.createArchivedHabit(habit, days.map((day) => day.iso));
});

When('the user adds a habit {string}', async ({ tracker }, habit: string) => {
  // A refusal does not fail this step: whether the habit was added is for the Then steps to check.
  await (await tracker.mainScreen()).tryToCreateHabit(habit);
});

When('the user tries to add a fourth active habit', async ({ tracker, visitor }) => {
  visitor.habitName = 'Fourth habit';
  await (await tracker.mainScreen()).tryToCreateHabit(visitor.habitName);
});

When('the user does not pay', async ({ tracker }) => {
  await new OfferToPay(await tracker.lookingAt()).decline();
});

When('the user chooses {habits}', async ({ tracker }, habits: string[]) => {
  await new ChooseActiveHabits(await tracker.lookingAt()).choose(habits);
});

When('the user opens settings', async ({ tracker }) => {
  await SettingsScreen.openFrom((await tracker.mainScreen()).page);
});

When(
  "the user opens the list of today's habits, the history view, the list of archived habits and settings",
  async ({ tracker }) => {
    const { page } = await tracker.mainScreen();
    await (await HistoryScreen.openFrom(page)).openToday();
    await (await ArchivedScreen.openFrom(page)).openToday();
    await SettingsScreen.openFrom(page);
  },
);

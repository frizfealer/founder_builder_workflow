// The Then steps of slice 3 of build step 3: a habit's current and best streak (features/05-streaks.feature and the
// scenario "A marked past day counts in the streak" of features/04-past-days.feature), and the checks they call. The
// page shows both streaks on the main screen only (spec.md, "Build step 3, slice 3", point 1), so a Then reads them
// there, in the tab the user is looking at.
import { expect } from '@playwright/test';
import { Then } from '../fixtures';
import type { TodayScreen } from '../screens';

type Streak = { current: number; best: number };

/**
 * The two numbers of the streak line's text, the current streak first and the best second (test-handover.md,
 * "Streaks"). It is kept here, in the append-only folder, and not taken from `todayNames.streakLine`, so that an edit
 * to the locator in screens.ts cannot change which number a Then checks.
 */
const streakNumbers = /(\d+) days? in a row, best run (\d+)$/;

/** The two numbers of the habit's streak line; undefined while the habit has no such line. */
async function shownStreak(screen: TodayScreen, habit: string): Promise<Streak | undefined> {
  const line = screen.streakLine(habit);
  if ((await line.count()) !== 1) return undefined;
  const match = streakNumbers.exec((await line.textContent()) ?? '');
  return match ? { current: Number(match[1]), best: Number(match[2]) } : undefined;
}

async function expectShownStreak(screen: TodayScreen, habit: string, which: keyof Streak, value: number): Promise<void> {
  await expect(screen.streakLine(habit), `the streak line of "${habit}"`).toBeVisible();
  await expect
    .poll(async () => (await shownStreak(screen, habit))?.[which], { message: `the ${which} streak of "${habit}"` })
    .toBe(value);
}

export async function expectCurrentStreak(screen: TodayScreen, habit: string, current: number): Promise<void> {
  await expectShownStreak(screen, habit, 'current', current);
}

Then('the current streak of {string} is {int}', async ({ tracker }, habit: string, current: number) => {
  await expectCurrentStreak(await tracker.mainScreen(), habit, current);
});

// "Beside it": the best streak is in the one line that holds the current streak.
Then('the best streak of {string}, {int}, is shown beside it', async ({ tracker }, habit: string, best: number) => {
  await expectShownStreak(await tracker.mainScreen(), habit, 'best', best);
});

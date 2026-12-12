// The Then steps of the sign-in scenarios of features/07-sign-in-payment-free-limit.feature, and the checks they call,
// written by task 225. A check is a function of what it reads, here in its slice's file, so a later slice adds its
// own file and changes none here: this folder is append-only (.claude/skills/manage/protected-paths.txt).
import { expect } from '@playwright/test';
import { Then } from '../fixtures';
import { SignInScreen, TodayScreen, openHabitTracker, todayNames } from '../screens';
import type { HabitTracker } from '../tracker';

/** The screen the visitor looks at is the sign-in screen, with both ways to sign in. */
async function expectAskedToSignIn(tracker: HabitTracker): Promise<void> {
  const screen = new SignInScreen(await tracker.lookingAt());
  await expect(screen.heading).toBeVisible();
  await expect(screen.withGoogleButton).toBeVisible();
  await expect(screen.emailAddressField).toBeVisible();
  await expect(screen.emailMeALinkButton).toBeVisible();
}

/** The screen the visitor looks at, once it shows either screen, shows no list of habits and no habit's state. */
async function expectNoHabits(tracker: HabitTracker): Promise<void> {
  const page = await tracker.lookingAt();
  const today = new TodayScreen(page);
  await expect(today.habitsList.or(new SignInScreen(page).heading)).toBeVisible();
  await expect(today.habitsList).toHaveCount(0);
  await expect(page.getByText(todayNames.doneToday, { exact: true })).toHaveCount(0);
  await expect(page.getByText(todayNames.notDoneToday, { exact: true })).toHaveCount(0);
}

/**
 * The browser is signed in: the HTTP API answers it for an account with an email address, and the screen the user
 * looks at shows "Signed in as" that address and "Sign out".
 */
async function expectSignedIn(tracker: HabitTracker): Promise<void> {
  const { email } = await tracker.api.today();
  expect(email, 'the address of the account the browser is signed in to').toBeTruthy();
  const screen = await tracker.screen();
  await expect(screen.signedInAs(email!)).toBeVisible();
  await expect(screen.signOutButton).toBeVisible();
}

/** The browser is not signed in: the HTTP API refuses it, and the habit tracker opened now shows the sign-in screen. */
async function expectNotSignedIn(tracker: HabitTracker): Promise<void> {
  expect(await tracker.api.todayStatus(), "GET /api/today with the browser's cookies").toBe(401);
  await tracker.inNewTab(async (tab) => {
    await openHabitTracker(tab);
    await expect(new SignInScreen(tab).heading).toBeVisible();
    await expect(new TodayScreen(tab).habitsList).toHaveCount(0);
  });
}

/** The habit tracker opened now shows `zone` as the account's time zone. */
async function expectTimeZone(tracker: HabitTracker, zone: string): Promise<void> {
  await tracker.lookAfresh(async (screen) => {
    await expect(screen.timeZoneField).toHaveValue(zone);
  });
}

Then('the visitor is asked to sign in, with Google or a link sent by email', async ({ tracker }) => {
  await expectAskedToSignIn(tracker);
});

Then('the visitor/user is asked to sign in', async ({ tracker }) => {
  await expectAskedToSignIn(tracker);
});

Then('the visitor sees no habits', async ({ tracker }) => {
  await expectNoHabits(tracker);
});

Then('the visitor/user is signed in', async ({ tracker }) => {
  await expectSignedIn(tracker);
});

Then('the visitor/user is not signed in', async ({ tracker }) => {
  await expectNotSignedIn(tracker);
});

Then("the account's time zone is the time zone of {city}", async ({ tracker }, zone: string) => {
  await expectTimeZone(tracker, zone);
});

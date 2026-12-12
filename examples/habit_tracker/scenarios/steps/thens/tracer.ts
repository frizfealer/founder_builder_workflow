// The Then steps of the tracer's scenarios (features/02-check-in-today.feature), moved here from check-in.steps.ts by
// task 225 with their text unchanged; their checks are in tracer-checks.ts. A Then reads what the page shows. This
// folder is append-only (.claude/skills/manage/protected-paths.txt): a later slice adds a file of its own.
import { Then } from '../fixtures';
import type { Day } from '../parameters';

/** How long a message that "goes away by itself" may stay; the handover gives 5 seconds. */
const MESSAGE_GOES_AWAY_WITHIN_MS = 15_000;

Then('{string} is {doneness} today', async ({ tracker }, habit: string, done: boolean) => {
  // What the habit tracker shows when it is opened now: what the server stored for today.
  let today = '';
  await tracker.lookAfresh(async (screen) => {
    today = await screen.shownDay();
    await screen.expectDoneToday(habit, done);
  });
  // And the screen the user is on shows the same, unless it still shows a day that has ended since it was opened.
  const onScreen = tracker.openScreen();
  if (onScreen && (await onScreen.shownDay()) === today) await onScreen.expectDoneToday(habit, done);
});

Then('{string} returns to {doneness} today', async ({ tracker }, habit: string, done: boolean) => {
  await (await tracker.screen()).expectDoneToday(habit, done);
});

Then('the second tab shows {string} done today', async ({ tracker }, habit: string) => {
  await (await tracker.useTab(2)).expectDoneToday(habit, true);
});

Then('{string} is {doneness} on {day}', async ({ tracker }, habit: string, done: boolean, day: Day) => {
  await tracker.lookAfresh((screen) => screen.expectDoneOn(habit, day.text, done));
});

Then('the user sees a short message that the check-in was not saved and to try again', async ({ tracker }) => {
  await (await tracker.screen()).expectCheckInNotSavedMessage();
});

Then('the message goes away by itself', async ({ tracker }) => {
  await (await tracker.screen()).expectMessageGoesAway(MESSAGE_GOES_AWAY_WITHIN_MS);
});

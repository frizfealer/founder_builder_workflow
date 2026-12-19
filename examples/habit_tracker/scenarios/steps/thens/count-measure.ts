// The Then steps of build step 6: tracking by count and by measure (features/11-track-by-count.feature and
// features/12-track-by-measure.feature), and the checks they call. '"<habit>" is done/not done today' is the tracer's,
// in tracer.ts, and reads only the mark, not the amount; "the current streak of <habit> is <n>" is slice 3's of build
// step 3, in streaks.ts.
import { expect, type Locator } from '@playwright/test';
import { Then, type Visitor } from '../fixtures';
import { dayOf } from '../parameters';
import { AmountEditor, todayNames, trackingNames, type AmountKind, type OnTap, type TodayScreen } from '../screens';
import type { HabitTracker } from '../tracker';

/**
 * The parts of the line that gives today's amount beside the goal, as `3 of 8` or `5.25 of 10 km`. Kept here, in the
 * append-only folder, and not taken from `todayNames.amountLine`, so that an edit to the locator in screens.ts cannot
 * change which number a Then checks.
 */
const AMOUNT_LINE = /^(\d+(?:\.\d+)?) of (\d+(?:\.\d+)?)(?: (.+))?$/;

type ShownAmount = { amount: string; goal: string; unit?: string };

/** What the alert of a refused save must say is accepted (spec.md, rules 5b and 5d), however it words the rest. */
const SAYS_WHAT_IS_ACCEPTED: Record<AmountKind, RegExp[]> = {
  total: [/whole number/i, /\b0 or more\b/i],
  amount: [/\bnumber\b/i, /\b0 or more\b/i, /\bup to two decimals\b/i],
};

/**
 * In characters. spec.md gives no length for "a short message"; this leaves room to reword the longest one
 * test-handover.md gives for an amount not accepted, which has 69.
 */
const SHORT_MESSAGE = 120;

/** The furthest, in CSS pixels, a message may be from the field and still be "beside where the amount was typed". */
const BESIDE = 40;

/**
 * A copy of `onScreenAndAfresh` in habits.ts, which says what it does. That file does not export it, and this folder
 * is append-only, so habits.ts cannot be changed to export it.
 */
async function onScreenAndAfresh(tracker: HabitTracker, check: (screen: TodayScreen) => Promise<void>): Promise<void> {
  await check(await tracker.screen());
  await tracker.lookAfresh(check);
}

/** Today's amount, goal and unit as the habit's list item shows them; undefined while it has no one such line. */
async function shownAmount(screen: TodayScreen, habit: string): Promise<ShownAmount | undefined> {
  const texts = await screen.amountLine(habit).allInnerTexts();
  const match = texts.length === 1 ? AMOUNT_LINE.exec(texts[0].trim()) : null;
  return match ? { amount: match[1], goal: match[2], unit: match[3] } : undefined;
}

/**
 * The habit's item is shown, and its line of today's amount holds what `expected` names; `unit: undefined` says that the
 * line has no unit, as a count's has none.
 */
async function expectShown(screen: TodayScreen, habit: string, expected: Partial<ShownAmount>): Promise<void> {
  await expect(screen.habitItem(habit), `"${habit}" in the list of today's habits`).toHaveCount(1);
  await expect
    .poll(() => shownAmount(screen, habit), { message: `today's amount, goal and unit of "${habit}"` })
    .toMatchObject(expected);
}

async function expectMark(screen: TodayScreen, habit: string, done: boolean): Promise<void> {
  const button = screen.habitItem(habit).getByRole('button', { name: habit, exact: true, pressed: done });
  await expect(button, `the round button of "${habit}", ${done ? 'done' : 'not done'}`).toBeVisible();
}

function partlyFilled(screen: TodayScreen, habit: string): Locator {
  return screen.habitItem(habit).getByText(todayNames.partlyFilled, { exact: true });
}

async function expectPartlyFilled(screen: TodayScreen, habit: string): Promise<void> {
  await expect(partlyFilled(screen, habit), `"${habit}" marked partly filled today`).toBeVisible();
  await expectMark(screen, habit, false);
  const shown = await shownAmount(screen, habit);
  expect(shown, `today's amount of "${habit}"`).toBeDefined();
  expect(Number(shown!.amount), `today's amount of "${habit}"`).toBeGreaterThan(0);
  expect(Number(shown!.amount), `today's amount of "${habit}"`).toBeLessThan(Number(shown!.goal));
}

async function expectNothing(screen: TodayScreen, habit: string): Promise<void> {
  await expectShown(screen, habit, { amount: '0' });
  await expectMark(screen, habit, false);
  await expect(partlyFilled(screen, habit), `"${habit}" marked partly filled today`).toHaveCount(0);
}

/** Hands `look` the dialog "Edit habit" of the habit, opened afresh: the settings the server holds. */
async function settingsAfresh(tracker: HabitTracker, habit: string, look: (dialog: Locator) => Promise<void>): Promise<void> {
  await tracker.lookAfresh(async (screen) => look(await screen.openEditDialog(habit)));
}

const goalField = (dialog: Locator) => dialog.getByRole('textbox', { name: trackingNames.goalField, exact: true });
const unitField = (dialog: Locator) => dialog.getByRole('textbox', { name: trackingNames.unitField, exact: true });
const onTapGroup = (dialog: Locator) => dialog.getByRole('group', { name: trackingNames.onTapGroup, exact: true });

/**
 * The editor is open in the tab the user is looking at, for this habit and for today, with the field for a total or an
 * amount ready to type in and holding what the habit has today.
 */
async function expectEditorOpen(tracker: HabitTracker, habit: string, kind: AmountKind): Promise<void> {
  const today = dayOf((await tracker.api.today()).today);
  const editor = new AmountEditor(await tracker.lookingAt());
  await expect(editor.dialogToday(habit, today.text), `the amount editor for "${habit}" today`).toBeVisible();
  await expect(editor.field(kind), `the ${kind} in the editor`).toBeEditable();
  const { amountToday } = await tracker.api.trackedHabit(habit);
  await expect(editor.field(kind), `the ${kind} in the editor`).toHaveValue(String(amountToday));
}

/** The message of the refused save, in the editor the user still has open. */
function refusal(editor: AmountEditor): Locator {
  return editor.dialog.getByRole('alert').filter({ hasText: /\S/ });
}

/**
 * The user's last save was of `typed`; the editor is still open on it and says it was not saved; and today still has the
 * amount and the mark it had before, on the user's screen and on the habit tracker opened afresh.
 */
async function expectNotAccepted(tracker: HabitTracker, visitor: Visitor, kind: AmountKind, typed: string): Promise<void> {
  const last = visitor.amountSave;
  if (!last) throw new Error('No step before this one saved an amount');
  expect(last.typed, `the ${kind} the user typed`).toBe(typed);
  const editor = new AmountEditor(await tracker.lookingAt());
  await expect(editor.field(kind), `the ${kind} in the editor still open`).toHaveValue(typed);
  await expect(refusal(editor), 'the message in the editor').toContainText(/not saved/i);
  for (const part of SAYS_WHAT_IS_ACCEPTED[kind]) await expect(refusal(editor), 'the message in the editor').toContainText(part);
  const { amount, done } = last.before;
  // A day is partly filled when it is not done and has an amount above 0 (test-handover.md).
  const partlyFilledMarks = !done && amount > 0 ? 1 : 0;
  await onScreenAndAfresh(tracker, async (screen) => {
    await expectShown(screen, last.habit, { amount: String(amount) });
    await expectMark(screen, last.habit, done);
    await expect(partlyFilled(screen, last.habit), `"${last.habit}" marked partly filled today`).toHaveCount(partlyFilledMarks);
  });
}

async function expectShortMessageBeside(tracker: HabitTracker, kind: AmountKind): Promise<void> {
  const editor = new AmountEditor(await tracker.lookingAt());
  const message = refusal(editor);
  await expect(message, 'the message in the editor').toBeInViewport();
  for (const part of SAYS_WHAT_IS_ACCEPTED[kind]) await expect(message, 'what the message says is accepted').toContainText(part);
  expect((await message.innerText()).trim().length, 'the length of the message').toBeLessThanOrEqual(SHORT_MESSAGE);
  const field = await editor.field(kind).boundingBox();
  const said = await message.boundingBox();
  if (!field || !said) throw new Error('The field or the message is not drawn');
  const across = Math.max(said.x - (field.x + field.width), field.x - (said.x + said.width), 0);
  const down = Math.max(said.y - (field.y + field.height), field.y - (said.y + said.height), 0);
  expect(Math.hypot(across, down), 'the pixels between the field and the message').toBeLessThanOrEqual(BESIDE);
}

Then('{string} is a count habit with a daily goal of {amount}', async ({ tracker }, habit: string, goal: string) => {
  await onScreenAndAfresh(tracker, (screen) => expectShown(screen, habit, { goal, unit: undefined }));
  await settingsAfresh(tracker, habit, async (dialog) => {
    await expect(goalField(dialog), 'the daily goal').toHaveValue(goal);
    // Of the three modes, only a count has "On tap", and only a measure a unit (test-handover.md).
    await expect(onTapGroup(dialog), 'the "on tap" setting').toBeVisible();
    await expect(unitField(dialog), 'the unit').toHaveCount(0);
  });
});

Then('the "on tap" setting of {string} is {onTap}', async ({ tracker }, habit: string, onTap: OnTap) => {
  await settingsAfresh(tracker, habit, async (dialog) => {
    const chosen = onTapGroup(dialog).getByRole('radio', { checked: true });
    await expect(chosen, 'the "on tap" setting chosen').toHaveCount(1);
    await expect(chosen, 'the "on tap" setting chosen').toHaveAccessibleName(trackingNames.onTap[onTap]);
  });
});

Then(
  '{string} is a measure habit with the unit {string} and a daily goal of {amount}',
  async ({ tracker }, habit: string, unit: string, goal: string) => {
    await onScreenAndAfresh(tracker, (screen) => expectShown(screen, habit, { goal, unit }));
    await settingsAfresh(tracker, habit, async (dialog) => {
      await expect(unitField(dialog), 'the unit').toHaveValue(unit);
      await expect(goalField(dialog), 'the daily goal').toHaveValue(goal);
      await expect(onTapGroup(dialog), 'the "on tap" setting').toHaveCount(0);
    });
  },
);

Then('{string} has {amount} today', async ({ tracker }, habit: string, amount: string) => {
  await onScreenAndAfresh(tracker, (screen) => expectShown(screen, habit, { amount, unit: undefined }));
});

Then('{string} has {amount} {word} today', async ({ tracker }, habit: string, amount: string, unit: string) => {
  await onScreenAndAfresh(tracker, (screen) => expectShown(screen, habit, { amount, unit }));
});

Then('{string} has nothing today', async ({ tracker }, habit: string) => {
  await onScreenAndAfresh(tracker, (screen) => expectNothing(screen, habit));
});

Then('today shows as partly filled for {string}', async ({ tracker }, habit: string) => {
  await onScreenAndAfresh(tracker, (screen) => expectPartlyFilled(screen, habit));
});

Then("the editor opens for today's total of {string}", async ({ tracker }, habit: string) => {
  await expectEditorOpen(tracker, habit, 'total');
});

Then("the editor opens for today's amount of {string}", async ({ tracker }, habit: string) => {
  await expectEditorOpen(tracker, habit, 'amount');
});

Then('the total {amount} is not accepted', async ({ tracker, visitor }, total: string) => {
  await expectNotAccepted(tracker, visitor, 'total', total);
});

Then('the amount {amount} is not accepted', async ({ tracker, visitor }, amount: string) => {
  await expectNotAccepted(tracker, visitor, 'amount', amount);
});

Then(
  'the user sees a short message, beside where the amount was typed, saying what is accepted',
  async ({ tracker }) => {
    await expectShortMessageBeside(tracker, 'amount');
  },
);

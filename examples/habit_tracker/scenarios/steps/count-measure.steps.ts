// Givens and Whens of build step 6 (spec.md, "Build step 6"): tracking by count and by measure, in
// features/11-track-by-count.feature and features/12-track-by-measure.feature. A Given puts the account in its state
// through the HTTP API of test-handover.md; a When acts on the page as the user would. The Thens are in
// thens/count-measure.ts; "the user taps <habit> for today" is in check-in.steps.ts.
import { defineParameterType } from 'playwright-bdd';
import { Given, When, type Visitor } from './fixtures';
import type { AmountOnDay } from './parameters';
import { AmountEditor, type AmountKind, type NewTracking, type OnTap } from './screens';
import type { HabitTracker } from './tracker';

/** What the user chooses in the amount editor, quoted as a sentence quotes it. */
defineParameterType({
  name: 'editorChoice',
  regexp: /"minus one"|"return to 0"/,
  transformer: (words: string) => (words === '"minus one"' ? 'minusOne' : 'returnToZero') as 'minusOne' | 'returnToZero',
});

/** Fails when the habit is not a measure in the unit the sentence names, which the HTTP API's amounts leave out. */
async function expectUnit(tracker: HabitTracker, habit: string, unit: string): Promise<void> {
  const { tracking } = await tracker.api.trackedHabit(habit);
  if (tracking.mode !== 'measure' || tracking.unit !== unit) throw new Error(`"${habit}" is not a measure in ${unit}`);
}

async function create(tracker: HabitTracker, habit: string, tracking: NewTracking): Promise<void> {
  const alert = await (await tracker.screen()).tryToCreateHabit(habit, { tracking });
  if (alert !== undefined) throw new Error(`The habit "${habit}" was not created: ${alert}`);
}

/**
 * Saves in the amount editor the user has open, and remembers the save. Whether the amount was stored or refused is for
 * the Then steps to check.
 */
async function save(
  tracker: HabitTracker,
  visitor: Visitor,
  act: (editor: AmountEditor) => Promise<unknown>,
  typed?: string,
): Promise<void> {
  const editor = new AmountEditor(await tracker.lookingAt());
  const habit = await editor.habit();
  visitor.amountSave = { habit, typed, before: (await tracker.api.trackedHabit(habit)).amountToday };
  await act(editor);
}

async function enter(tracker: HabitTracker, visitor: Visitor, kind: AmountKind, typed: string): Promise<void> {
  await save(tracker, visitor, (editor) => editor.enter(kind, typed), typed);
}

Given('the user has a count habit {string} with a daily goal of {amount}', async ({ tracker }, habit: string, goal: string) => {
  // The sentence names no "on tap" setting: "add one" is what the dialog "New habit" starts with (test-handover.md).
  await tracker.api.createHabit(habit, undefined, { mode: 'count', goal: Number(goal), onTap: 'add-one' });
});

Given(
  'the user has a count habit {string} with a daily goal of {amount} and the "on tap" setting {onTap}',
  async ({ tracker }, habit: string, goal: string, onTap: OnTap) => {
    await tracker.api.createHabit(habit, undefined, { mode: 'count', goal: Number(goal), onTap });
  },
);

Given(
  'the user has a measure habit {string} with the unit {string} and a daily goal of {amount}',
  async ({ tracker }, habit: string, unit: string, goal: string) => {
    await tracker.api.createHabit(habit, undefined, { mode: 'measure', goal: Number(goal), unit });
  },
);

Given('{string} has {amount} today', async ({ tracker }, habit: string, amount: string) => {
  await tracker.api.setAmountToday(habit, Number(amount));
});

Given('{string} has {amount} {word} today', async ({ tracker }, habit: string, amount: string, unit: string) => {
  await expectUnit(tracker, habit, unit);
  await tracker.api.setAmountToday(habit, Number(amount));
});

Given('{string} has nothing today', async ({ tracker }, habit: string) => {
  await tracker.api.setAmountToday(habit, 0);
});

Given('{string} had {amountsOnDays}', async ({ tracker }, habit: string, amounts: AmountOnDay[]) => {
  for (const { amount, unit, day } of amounts) {
    if (unit !== undefined) await expectUnit(tracker, habit, unit);
    await tracker.api.setAmountOn(habit, day.iso, Number(amount));
  }
});

When(
  'the user creates a count habit {string} with a daily goal of {amount} and the "on tap" setting {onTap}',
  async ({ tracker }, habit: string, goal: string, onTap: OnTap) => {
    await create(tracker, habit, { mode: 'count', goal, onTap });
  },
);

When(
  'the user creates a measure habit {string} with the unit {string} and a daily goal of {amount}',
  async ({ tracker }, habit: string, unit: string, goal: string) => {
    await create(tracker, habit, { mode: 'measure', goal, unit });
  },
);

When("the user opens the editor for today's total of {string}", async ({ tracker }, habit: string) => {
  await (await tracker.mainScreen()).openAmountEditor(habit, 'total');
});

When('the user types the total {amount}', async ({ tracker, visitor }, total: string) => {
  await enter(tracker, visitor, 'total', total);
});

When('the user enters the amount {amount}', async ({ tracker, visitor }, amount: string) => {
  await enter(tracker, visitor, 'amount', amount);
});

When('the user enters the amount {amount} for {string} today', async ({ tracker, visitor }, amount: string, habit: string) => {
  await (await tracker.mainScreen()).openAmountEditor(habit, 'amount');
  await enter(tracker, visitor, 'amount', amount);
});

When('the user chooses {editorChoice}', async ({ tracker, visitor }, choice: 'minusOne' | 'returnToZero') => {
  // A choice is stored by "Save", which closes the editor: for a second choice the user opens it again.
  const last = visitor.amountSave;
  if (last && !(await new AmountEditor(await tracker.lookingAt()).dialog.isVisible())) {
    await (await tracker.mainScreen()).openAmountEditor(last.habit, 'total');
  }
  await save(tracker, visitor, (editor) => editor.choose(choice));
});

When('the user changes the "on tap" setting of {string} to {onTap}', async ({ tracker }, habit: string, onTap: OnTap) => {
  await (await tracker.mainScreen()).editHabit(habit, { onTap });
});

When('the user changes the daily goal of {string} to {amount}', async ({ tracker }, habit: string, goal: string) => {
  await (await tracker.mainScreen()).editHabit(habit, { goal });
});

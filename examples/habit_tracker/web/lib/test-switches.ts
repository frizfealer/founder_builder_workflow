// The switches of a local or test run, which the live product never has: the movable clock (lib/clock.ts, AD-5), a
// failure forced on check-ins, as the scenarios of rule 12 need (DECISIONS.md: "the failures a scenario needs are
// forced by switches on it"), and acting for the tracer's fixed user while no one is signed in, which keeps the
// tracer's scenarios running until their step code signs a user in (task 224); and giving a new account the habit
// "Read", which the earlier scenarios' Givens rely on until their step code creates it (spec.md, "Build step 3, slice
// 1", answer 6: owner, 2026-12-12; task 237 removes it). A switch only forces a failure, moves the clock, stands for a
// signed-in user or sets what a new account starts with; it never replaces a rule.
//
// They work only while the setting SETTING is "on", which `npm run start:local` and the tests turn on. Should the
// setting be on in a Render service, where Render sets RENDER, every use of a switch throws. The stand-ins for Google
// and the email service (lib/google.ts, lib/email.ts) take the place of the real ones under the same setting.

const SETTING = "HABIT_TRACKER_TEST_SWITCHES";

// Kept on globalThis because Next.js may load this module once per route, and every route must read one switch.
const shared = globalThis as typeof globalThis & {
  habitTrackerFailingCheckIns?: { on: boolean };
  habitTrackerFixedUser?: { on: boolean };
  habitTrackerReadForNewAccounts?: { on: boolean };
};
const failingCheckIns = (shared.habitTrackerFailingCheckIns ??= { on: false });
const fixedUser = (shared.habitTrackerFixedUser ??= { on: true });
const readForNewAccounts = (shared.habitTrackerReadForNewAccounts ??= { on: true });

/** Whether the test switches work. Throws when the setting is on in a Render service. */
export function testSwitchesAreOn(): boolean {
  const on = process.env[SETTING] === "on";
  if (on && process.env.RENDER) {
    throw new Error(`${SETTING} is on in a Render service: the live product has no test switches (AD-5)`);
  }
  return on;
}

export function assertTestSwitchesAreOn(): void {
  if (!testSwitchesAreOn()) throw new Error(`the test switches do not work: ${SETTING} is not on`);
}

/** Makes every check-in fail to save, as when the database cannot be reached, until turned off. */
export function failCheckIns(on: boolean): void {
  assertTestSwitchesAreOn();
  failingCheckIns.on = on;
}

/** Whether a test has made check-ins fail to save. Always false on the live product. */
export function checkInsFail(): boolean {
  return failingCheckIns.on;
}

/** Whether a request with no signed-in account acts for the fixed user. On from the start of a local or test run. */
export function actForFixedUser(on: boolean): void {
  assertTestSwitchesAreOn();
  fixedUser.on = on;
}

/** Whether a request with no signed-in account acts for the fixed user: never without the setting, as live. */
export function actsForFixedUser(): boolean {
  return testSwitchesAreOn() && fixedUser.on;
}

/** Whether a new account starts with the habit "Read". On from the start of a local or test run. */
export function giveNewAccountsRead(on: boolean): void {
  assertTestSwitchesAreOn();
  readForNewAccounts.on = on;
}

/** Whether a new account starts with the habit "Read": never without the setting, so live a new account has none. */
export function newAccountsGetRead(): boolean {
  return testSwitchesAreOn() && readForNewAccounts.on;
}

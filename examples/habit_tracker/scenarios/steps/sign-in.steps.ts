// Givens and Whens of the sign-in scenarios of features/07-sign-in-payment-free-limit.feature (use case 7; section (b),
// row "Account"; rule 1), and "a signed-in user", which every scenario of a user starts from, with the opening of the
// habit tracker, by a visitor or a user; the Thens are in
// thens/sign-in.ts. Google and the email service are the product's stand-ins (test-handover.md, "Sign-in"), so on the
// live product only a visitor who is not signed in can be played: every other step here ends the scenario there.
import { expect } from '@playwright/test';
import { Given, When, needsTestSwitches, type Visitor } from './fixtures';
import { instantAt, type Day } from './parameters';
import type { GoogleAccount, Product } from './product';
import type { HabitTracker } from './tracker';

/** The Google account the stand-in confirms when a sentence names none. */
const GOOGLE_ACCOUNT: GoogleAccount = { email: 'ana@example.com', name: 'Ana' };

/** A browser that has not signed in is a visitor; locally the product must also stop acting for its fixed user. */
async function notSignedIn(product: Product): Promise<void> {
  if (!product.live) await product.actForFixedUser(false);
}

async function googleConfirms(product: Product, account: GoogleAccount): Promise<void> {
  needsTestSwitches(product, 'Google sign-in is the stand-in for Google');
  await product.confirmGoogleAccount(account);
}

/** Signs the scenario's browser in with Google, in a tab of its own, as a new account or the one Google's address has. */
async function signedInWithGoogle(product: Product, tracker: HabitTracker): Promise<void> {
  needsTestSwitches(product, 'a sign-in needs the stand-in for Google');
  await notSignedIn(product);
  await googleConfirms(product, GOOGLE_ACCOUNT);
  await tracker.signInWithGoogleAside();
}

/** The link in the newest email sent to `email`, once one has arrived: the one line of its text starting with http. */
async function linkSentTo(product: Product, email: string): Promise<string> {
  let link: string | undefined;
  await expect
    .poll(
      async () => {
        const newest = (await product.emails()).filter((e) => e.to === email).at(-1);
        link = newest?.text.split('\n').map((line) => line.trim()).find((line) => line.startsWith('http'));
        return link;
      },
      { message: `a sign-in email with a link arrives at ${email}` },
    )
    .toBeTruthy();
  return link!;
}

async function signInWithLink(tracker: HabitTracker, visitor: Visitor, link: string): Promise<void> {
  visitor.link = link;
  await tracker.open(link);
}

// ---- Givens

Given('a signed-in user', async ({ product, tracker }) => {
  await signedInWithGoogle(product, tracker);
});

Given("a signed-in user whose account's time zone is the time zone of {city}", async ({ product, tracker }, zone: string) => {
  await signedInWithGoogle(product, tracker);
  await tracker.api.setTimeZone(zone);
});

Given('a user who signed in on {day}', async ({ product, tracker }, day: Day) => {
  needsTestSwitches(product, 'a sign-in on a given day needs the clock at that day');
  await product.moveClock(new Date(`${day.iso}T12:00:00Z`));
  await signedInWithGoogle(product, tracker);
});

Given('a visitor who is not signed in', async ({ product }) => {
  await notSignedIn(product);
});

Given('a visitor whose browser is set to the time zone of {city}', async ({ product, tracker }, zone: string) => {
  await notSignedIn(product);
  await tracker.useBrowserInTimeZone(zone);
});

Given("Google sign-in confirms the visitor's Google account", async ({ product }) => {
  await googleConfirms(product, GOOGLE_ACCOUNT);
});

Given(
  "Google sign-in confirms the visitor's Google account, with the email address {string}",
  async ({ product }, email: string) => {
    await googleConfirms(product, { ...GOOGLE_ACCOUNT, email });
  },
);

Given('the email service delivers the emails the habit tracker sends', async ({ product }) => {
  needsTestSwitches(product, 'the email service is the stand-in that delivers every email');
  // The stand-in delivers every email the product sends; reading them fails here if it is not there.
  await product.emails();
});

Given(
  'the visitor has signed in with Google, marked {string} done today, and signed out',
  async ({ tracker }, habit: string) => {
    await (await tracker.signInScreen()).signInWithGoogle();
    // A new account starts with no habit, so the visitor creates the habit before marking it; the page, opened
    // again, shows it.
    await tracker.api.createHabit(habit);
    await tracker.open();
    const screen = await tracker.screen();
    await screen.tap(habit);
    await screen.expectDoneToday(habit, true);
    await screen.signOut();
  },
);

Given(
  'the visitor has signed in with the link in the email that arrived at {string}, and signed out',
  async ({ product, tracker, visitor }, email: string) => {
    await (await tracker.signInScreen()).askForLink(email);
    await signInWithLink(tracker, visitor, await linkSentTo(product, email));
    // "Sign out" shows only to someone signed in, so this also fails if the link did not sign the visitor in.
    await (await tracker.screen()).signOut();
  },
);

Given(
  'the visitor asked at {time} for a sign-in link to be sent to {string}',
  async ({ product, tracker, visitor }, time: string, email: string) => {
    needsTestSwitches(product, 'a link asked for at a given time needs the clock at that time');
    // Any day will do: only the minutes between asking and opening count. The clock stays there until moved.
    const day = (await product.clock()).toISOString().slice(0, 10);
    await product.moveClock(new Date(`${day}T${time}:00Z`));
    await (await tracker.signInScreen()).askForLink(email);
    visitor.link = await linkSentTo(product, email);
  },
);

// ---- Whens

When('the visitor/user opens the habit tracker', async ({ tracker }) => {
  await tracker.open();
});

When(/^the visitor signs (?:in|up) with Google$/, async ({ tracker }) => {
  await (await tracker.signInScreen()).signInWithGoogle();
});

When('the visitor asks for a sign-in link to be sent to {string}', async ({ tracker }, email: string) => {
  await (await tracker.signInScreen()).askForLink(email);
});

When(
  'the visitor opens the link in the email that arrives at {string}',
  async ({ product, tracker, visitor }, email: string) => {
    await signInWithLink(tracker, visitor, await linkSentTo(product, email));
  },
);

When('the visitor opens the same link again', async ({ tracker, visitor }) => {
  if (!visitor.link) throw new Error('The visitor has opened no link yet');
  await tracker.open(visitor.link);
});

When('the visitor opens the link in that email at {time}', async ({ product, tracker, visitor }, time: string) => {
  needsTestSwitches(product, 'the clock moves on');
  if (!visitor.link) throw new Error('No sign-in email was sent yet');
  const day = (await product.clock()).toISOString().slice(0, 10);
  await product.moveClock(new Date(`${day}T${time}:00Z`));
  await tracker.open(visitor.link);
});

When(
  "the user opens the habit tracker on {day} in the account's time zone",
  async ({ product, tracker }, day: Day) => {
    needsTestSwitches(product, 'the clock moves to that day');
    const { timeZone } = await tracker.api.today();
    await product.moveClock(instantAt(timeZone, day, '12:00'));
    await tracker.open();
  },
);

When('the user signs out', async ({ tracker }) => {
  await (await tracker.screen()).signOut();
});

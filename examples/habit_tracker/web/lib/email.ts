import { Resend } from "resend";
import { fromEnvironment } from "./environment";
import { assertTestSwitchesAreOn, testSwitchesAreOn } from "./test-switches";

// The email adapter (architecture notes, provider adapters): the one place the product sends an email. Live it goes
// through Resend (R3), with the key and the sender's address from the environment. In a local or test run, where the
// test switches work, a stand-in takes its place: it keeps each email it is given, for a test to read, and sends
// nothing (DECISIONS.md, "What a product's tests run against").

export type Email = { to: string; subject: string; text: string };

// Kept on globalThis because Next.js may load this module once per route, and every route must see one outbox.
const shared = globalThis as typeof globalThis & { habitTrackerOutbox?: Email[] };
const outbox = (shared.habitTrackerOutbox ??= []);

export async function sendEmail(email: Email): Promise<void> {
  if (testSwitchesAreOn()) {
    outbox.push(email);
    return;
  }
  const resend = new Resend(fromEnvironment("RESEND_API_KEY"));
  const { error } = await resend.emails.send({ from: fromEnvironment("EMAIL_FROM"), ...email });
  // The error's name only: its message may quote the address.
  if (error) throw new Error(`the email service refused an email: ${error.name}`);
}

/** Every email the stand-in was given since the product started, oldest first. Throws unless the test switches work. */
export function sentEmails(): readonly Email[] {
  assertTestSwitchesAreOn();
  return outbox;
}

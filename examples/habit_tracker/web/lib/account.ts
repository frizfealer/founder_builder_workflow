import { db } from "./db";

export type Account = { id: string; timeZone: string };

// The tracer's one fixed user (architecture notes, AD-7), made by migrations/1796688000000_tracer.sql. The sign-in
// slice replaces it, and changes resolveAccount alone.
const FIXED_ACCOUNT_ID = "00000000-0000-4000-8000-000000000001";

/**
 * The account a request acts for: the one place the HTTP API resolves it (AD-7), so every read and write is scoped to
 * that account. In the tracer it is always the fixed user, whoever asks.
 */
export async function resolveAccount(_request: Request): Promise<Account> {
  const { rows } = await db().query("SELECT id, time_zone FROM accounts WHERE id = $1", [FIXED_ACCOUNT_ID]);
  if (rows.length !== 1) throw new Error(`the fixed account ${FIXED_ACCOUNT_ID} is not in the database`);
  return { id: rows[0].id, timeZone: rows[0].time_zone };
}

/** Whether text is a time zone name the server knows, such as "America/New_York". */
export function isTimeZone(text: string): boolean {
  try {
    new Intl.DateTimeFormat("en", { timeZone: text });
    return true;
  } catch {
    return false;
  }
}

/** Sets the account's time zone, which decides when its day ends (decisions.md, rule 1). */
export async function setTimeZone(account: Account, timeZone: string): Promise<Account> {
  if (!isTimeZone(timeZone)) throw new Error(`not a time zone: ${timeZone}`);
  await db().query("UPDATE accounts SET time_zone = $2 WHERE id = $1", [account.id, timeZone]);
  return { ...account, timeZone };
}

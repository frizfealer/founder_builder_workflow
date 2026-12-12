import { sessionOf } from "./auth";
import { db } from "./db";
import { BROWSER_TIME_ZONE, refuse } from "./http";
import { log } from "./log";
import { actsForFixedUser, newAccountsGetRead } from "./test-switches";

// The account a request acts for (architecture notes, AD-7), resolved in this one place: every endpoint that reads or
// changes a habit, a check-in or the account reaches the account only through withAccount, so every read and write is
// scoped to the signed-in person's own account (D8).

/** `email` is the signed-in person's address; the tracer's fixed user has none. */
export type Account = { id: string; timeZone: string; email: string | null };

// The tracer's one fixed user, made by migrations/1796688000000_tracer.sql. No sign-in reaches it: only a local or
// test run acts for it, while no one is signed in (lib/test-switches.ts).
const FIXED_ACCOUNT_ID = "00000000-0000-4000-8000-000000000001";

/** Until a person picks another, the time zone of an account whose browser gave none or no valid one. */
const TIME_ZONE_WITHOUT_BROWSER = "UTC";

/**
 * Runs `act` for the request's account and answers what it answers. With no one signed in it answers 401, reading and
 * writing nothing, and logs the refusal with the request's method and `route`. `route` is the endpoint's path pattern,
 * such as "/api/habits/{habitId}/days/{date}": the log names the pattern, never the path itself, so nothing a visitor
 * typed reaches the log (R10). Cookies Better Auth sets on the way, such as a sign-in's new end, go with the answer.
 */
export async function withAccount(
  request: Request,
  route: string,
  act: (account: Account) => Promise<Response>,
): Promise<Response> {
  const { user, setCookies } = await sessionOf(request);
  let answer: Response;
  if (user) answer = await act(await accountOfPerson(user.id, user.email, request));
  else if (actsForFixedUser()) answer = await act(await fixedAccount());
  else {
    log(`request refused, no signed-in account: ${request.method} ${route}`);
    answer = refuse(401, "sign in first");
  }
  if (setCookies.length === 0) return answer;
  const headers = new Headers(answer.headers);
  for (const cookie of setCookies) headers.append("set-cookie", cookie);
  return new Response(answer.body, { status: answer.status, headers });
}

/**
 * The account of a person who has signed in, made at their first request after sign-up with the time zone their
 * browser gives (spec.md, rule 1), and with no habit (spec.md, "Build step 3, slice 1", answer 1). Under a local or
 * test run's switch it starts with one habit, "Read", tracked as yes or no, as the tracer's fixed user does
 * (lib/test-switches.ts).
 */
async function accountOfPerson(userId: string, email: string, request: Request): Promise<Account> {
  const found = await db().query("SELECT id, time_zone FROM accounts WHERE user_id = $1", [userId]);
  if (found.rows.length === 0) {
    const browserZone = request.headers.get(BROWSER_TIME_ZONE);
    const timeZone = browserZone && isTimeZone(browserZone) ? browserZone : TIME_ZONE_WITHOUT_BROWSER;
    const makeAccount = `INSERT INTO accounts (id, user_id, time_zone) VALUES (gen_random_uuid(), $1, $2)
                         ON CONFLICT (user_id) DO NOTHING RETURNING id`;
    // One statement, so that two first requests at once make one account, with one habit when it gets "Read".
    await db().query(
      newAccountsGetRead()
        ? `WITH made AS (${makeAccount})
           INSERT INTO habits (account_id, name, colour, icon, position) SELECT id, 'Read', 'green', 'book', 0 FROM made`
        : makeAccount,
      [userId, timeZone]);
    return accountOfPerson(userId, email, request);
  }
  return { id: found.rows[0].id, timeZone: found.rows[0].time_zone, email };
}

async function fixedAccount(): Promise<Account> {
  const { rows } = await db().query("SELECT id, time_zone FROM accounts WHERE id = $1", [FIXED_ACCOUNT_ID]);
  if (rows.length !== 1) throw new Error(`the fixed account ${FIXED_ACCOUNT_ID} is not in the database`);
  return { id: rows[0].id, timeZone: rows[0].time_zone, email: null };
}

export function isTimeZone(text: string): boolean {
  try {
    new Intl.DateTimeFormat("en", { timeZone: text });
    return true;
  } catch {
    return false;
  }
}

/** The time zone decides when the account's day ends (spec.md, rule 1). */
export async function setTimeZone(account: Account, timeZone: string): Promise<Account> {
  if (!isTimeZone(timeZone)) throw new Error(`not a time zone: ${timeZone}`);
  await db().query("UPDATE accounts SET time_zone = $2 WHERE id = $1", [account.id, timeZone]);
  return { ...account, timeZone };
}

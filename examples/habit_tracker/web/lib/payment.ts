import { randomUUID } from "node:crypto";
import type { Pool, PoolClient } from "pg";
import type { Account } from "./account";
import { db, transaction } from "./db";
import { productAddress } from "./environment";
import type { AccountVersion, PricePeriod } from "./full-version";
import { log } from "./log";
import { openPaymentPage, paymentEventFrom, subscriptionAtStripe } from "./stripe";

// Paying for the full version, and whether an account has it (use case 7; AD-7). Only an event whose signature is
// Stripe's gives it.
//
// Stripe may send an event twice, and events out of order, and says not to order them by their time
// (https://docs.stripe.com/webhooks, "Event ordering"). So an event is taken as word that a subscription has changed, and
// what is stored is the subscription as Stripe answers it is now: whichever event comes last, what it leaves is right.

/** The version the account is on. A subscription paid for once gives the full version, whatever became of it since. */
export async function accountVersion(accountId: string, client: Pool | PoolClient = db()): Promise<AccountVersion> {
  const { rows } = await client.query(
    `SELECT COALESCE(bool_or(paid_until IS NOT NULL), false) AS paid,
            COALESCE(bool_or(returned AND status IS DISTINCT FROM 'incomplete_expired'
                                      AND status IS DISTINCT FROM 'canceled'), false) AS awaited
       FROM subscriptions WHERE account_id = $1`,
    [accountId]);
  if (rows[0].paid) return "full";
  return rows[0].awaited ? "confirming" : "free";
}

export type PaymentStart =
  | { ok: true; paymentPage: string }
  | { ok: false; reason: "full" | "confirming" | "failed" };

/**
 * Opens a payment page for the account, for the price of `period`, and gives its address. Refused for an account that
 * has the full version, or whose payment is being confirmed. "failed", with its cause in the log, when no page could be
 * opened.
 */
export async function startPayment(account: Account, period: PricePeriod): Promise<PaymentStart> {
  const version = await accountVersion(account.id);
  if (version !== "free") return { ok: false, reason: version };
  const subscriptionId = randomUUID();
  try {
    const paymentPage = await openPaymentPage({
      period,
      subscriptionId,
      paidUrl: `${productAddress()}/api/payment/return?subscription=${subscriptionId}`,
      unpaidUrl: `${productAddress()}/settings`,
    });
    await db().query("INSERT INTO subscriptions (id, account_id) VALUES ($1, $2)", [subscriptionId, account.id]);
    return { ok: true, paymentPage };
  } catch (error) {
    log(`payment not started: ${messageOf(error)}`);
    return { ok: false, reason: "failed" };
  }
}

/** Notes that the user is back from the payment page with the payment made. An id of no payment of theirs does nothing. */
export async function returnedFromPayment(account: Account, subscriptionId: string): Promise<void> {
  await db().query(
    "UPDATE subscriptions SET returned = true WHERE id::text = $1 AND account_id = $2", [subscriptionId, account.id]);
}

/**
 * Takes an event sent to the product's address for events. "refused": its signature is not Stripe's, and nothing is
 * changed. "not stored": it failed and should be sent again. "taken": there is no need to send it again, as it is
 * stored, or is about nothing of ours. The first two are in the log.
 */
export async function takePaymentEvent(
  body: string, signature: string | null,
): Promise<"taken" | "refused" | "not stored"> {
  let what = "unread";
  try {
    const event = paymentEventFrom(body, signature);
    if (event === null) {
      log("payment event refused: its signature is not valid");
      return "refused";
    }
    what = `${event.type} ${event.id}`;
    if (event.stripeSubscriptionId === null) return "taken";
    const stored = await storeSubscription(event.stripeSubscriptionId);
    if (stored === "no account") log(`payment event ignored, ${what}: its subscription is no account's`);
    else if (stored.gained) log(`full version gained, account ${stored.accountId}`);
    return "taken";
  } catch (error) {
    log(`payment event not stored, ${what}: ${messageOf(error)}`);
    return "not stored";
  }
}

async function storeSubscription(
  stripeSubscriptionId: string,
): Promise<"no account" | { accountId: string; gained: boolean }> {
  return transaction(async (client) => {
    // Two events of one subscription at once take turns from before Stripe is asked, so that the answer stored last is
    // the newer one.
    await client.query("SELECT pg_advisory_xact_lock(hashtextextended($1, 0))", [stripeSubscriptionId]);
    const now = await subscriptionAtStripe(stripeSubscriptionId);
    const { rows } = await client.query(
      "SELECT account_id FROM subscriptions WHERE id::text = $1", [now.subscriptionId]);
    if (rows.length === 0) return "no account";
    const accountId: string = rows[0].account_id;
    const before = await accountVersion(accountId, client);
    await client.query(
      `UPDATE subscriptions
          SET stripe_subscription_id = $2, stripe_customer_id = $3, status = $4, paid_until = GREATEST(paid_until, $5),
              cancel_at = $6, ended_at = $7, end_reason = $8
        WHERE id::text = $1`,
      [now.subscriptionId, stripeSubscriptionId, now.customerId, now.status, now.paidUntil, now.cancelAt, now.endedAt,
        now.endReason]);
    return { accountId, gained: before !== "full" && (await accountVersion(accountId, client)) === "full" };
  });
}

function messageOf(error: unknown): string {
  return error instanceof Error ? error.message : "an error of no known kind";
}

import { randomUUID } from "node:crypto";
import type { PoolClient } from "pg";
import type { Account } from "./account";
import { accountStanding, accountVersion, endingOf, type Ending } from "./account-version";
import { db, transaction } from "./db";
import { productAddress } from "./environment";
import type { PricePeriod } from "./full-version";
import { forgetChosenHabits } from "./habits";
import { log } from "./log";
import { closePaymentPage, openPaymentPage, openPortal, paymentEventFrom, subscriptionAtStripe } from "./stripe";

// Paying for the full version, managing that payment, and what Stripe reports of it (use case 7; AD-7). Only an event
// whose signature is Stripe's changes whether an account has paid; which version that gives it is in
// lib/account-version.ts.
//
// Stripe may send an event twice, and events out of order, and says not to order them by their time
// (https://docs.stripe.com/webhooks, "Event ordering"). So an event is taken as word that a subscription has changed, and
// what is stored is the subscription as Stripe answers it is now: whichever event comes last, what it leaves is right.
// Only the end of the period paid is kept when Stripe's answer gives none or an earlier one, as after a failed charge.

export type PaymentStart =
  | { ok: true; paymentPage: string }
  | { ok: false; reason: "full" | "confirming" | "still-charged" | "failed" };

/**
 * Opens a payment page for the account, for the price of `period`, and gives its address. The page it opened for the
 * account before can no longer be paid by then, so that no one pays twice. Refused for an account that has the full
 * version, or whose payment is being confirmed, also when only Stripe knew of that payment; and while Stripe still tries
 * the card for a subscription the user cancelled ("still-charged"). "failed", with its cause in the log, when no page
 * could be opened or the earlier one not closed.
 */
export async function startPayment(account: Account, period: PricePeriod): Promise<PaymentStart> {
  try {
    return await transaction<PaymentStart>(async (client) => {
      // Two starts of one account at once take turns, so that the later one closes the page the earlier one opened.
      await client.query("SELECT pg_advisory_xact_lock(hashtextextended($1, 0))", [account.id]);
      let standing = await accountStanding(account.id, client);
      if (standing.version === "free") {
        await closeOpenPage(client, account);
        standing = await accountStanding(account.id, client);
      }
      if (standing.version !== "free") return { ok: false, reason: standing.version };
      if (standing.stillCharged) return { ok: false, reason: "still-charged" };
      const subscriptionId = randomUUID();
      const page = await openPaymentPage({
        period,
        subscriptionId,
        paidUrl: `${productAddress()}/api/payment/return?subscription=${subscriptionId}`,
        unpaidUrl: `${productAddress()}/settings`,
      });
      await client.query(
        "INSERT INTO subscriptions (id, account_id, payment_page_id) VALUES ($1, $2, $3)",
        [subscriptionId, account.id, page.id]);
      return { ok: true, paymentPage: page.address };
    });
  } catch (error) {
    log(`payment not started: ${messageOf(error)}`);
    return { ok: false, reason: "failed" };
  }
}

export type ManageStart = { ok: true; managePage: string } | { ok: false; reason: "nothing-to-manage" | "failed" };

/**
 * Opens Stripe's page to manage the account's payment (spec.md, "Build step 4", point 4), and gives its address. Refused
 * for an account that neither has the full version nor a card Stripe still tries ("nothing-to-manage"). "failed", with
 * its cause in the log, when the page could not be opened.
 */
export async function startManaging(account: Account): Promise<ManageStart> {
  try {
    const { version, stillCharged, customerId } = await accountStanding(account.id);
    if (version !== "full" && !stillCharged) return { ok: false, reason: "nothing-to-manage" };
    if (customerId === null) throw new Error("no customer of Stripe's is stored for the subscription");
    return { ok: true, managePage: await openPortal(customerId, `${productAddress()}/settings`) };
  } catch (error) {
    log(`page to manage the payment not opened: ${messageOf(error)}`);
    return { ok: false, reason: "failed" };
  }
}

async function closeOpenPage(client: PoolClient, account: Account): Promise<void> {
  const { rows } = await client.query(
    "SELECT id, payment_page_id FROM subscriptions WHERE account_id = $1 AND page_status = 'open'", [account.id]);
  if (rows.length === 0) return;
  await client.query(
    "UPDATE subscriptions SET page_status = $2 WHERE id = $1",
    [rows[0].id, await closePaymentPage(rows[0].payment_page_id)]);
}

/** Notes that the user is back from the payment page with the payment made. An id of no payment of theirs does nothing. */
export async function returnedFromPayment(account: Account, subscriptionId: string): Promise<void> {
  await db().query(
    "UPDATE subscriptions SET page_status = 'complete' WHERE id::text = $1 AND account_id = $2", [subscriptionId, account.id]);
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
    else {
      if (stored.gained) log(`full version gained, account ${stored.accountId}`);
      if (stored.ending) log(`${ENDING_LOGGED[stored.ending]}, account ${stored.accountId}`);
    }
    return "taken";
  } catch (error) {
    log(`payment event not stored, ${what}: ${messageOf(error)}`);
    return "not stored";
  }
}

const ENDING_LOGGED: Record<Ending, string> = { cancelled: "subscription cancelled", lapsed: "payment lapsed" };

/**
 * Stores the subscription as it is at Stripe now. `gained`: that gave the account the full version. `ending`: that the
 * subscription ends, and how, when it was not known before.
 */
async function storeSubscription(
  stripeSubscriptionId: string,
): Promise<"no account" | { accountId: string; gained: boolean; ending: Ending | null }> {
  return transaction(async (client) => {
    // Two events of one subscription at once take turns from before Stripe is asked, so that the answer stored last is
    // the newer one.
    await client.query("SELECT pg_advisory_xact_lock(hashtextextended($1, 0))", [stripeSubscriptionId]);
    const now = await subscriptionAtStripe(stripeSubscriptionId);
    const { rows } = await client.query(
      "SELECT account_id, status, cancel_at, end_reason FROM subscriptions WHERE id::text = $1", [now.subscriptionId]);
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
    const gained = before !== "full" && (await accountVersion(accountId, client)) === "full";
    if (gained) await forgetChosenHabits(client, accountId);
    const ending = endingOf({ status: now.status, cancel_at: now.cancelAt, end_reason: now.endReason });
    return { accountId, gained, ending: ending === endingOf(rows[0]) ? null : ending };
  });
}

function messageOf(error: unknown): string {
  return error instanceof Error ? error.message : "an error of no known kind";
}

import type { Pool, PoolClient } from "pg";
import { now } from "./clock";
import { db } from "./db";
import type { AccountVersion } from "./full-version";

// Which version an account is on, told from what is stored of its subscriptions (migrations/1797552000000_subscriptions.sql)
// and from the Clock (rule 7; AD-5, AD-7). Nothing is stored when the full version ends: it is told anew each time, so
// a cancelled subscription ends at its moment with no event.

type StoredSubscription = {
  page_status: string;
  status: string | null;
  paid_until: Date | null;
  cancel_at: Date | null;
  end_reason: string | null;
  stripe_customer_id: string | null;
};

/** How a subscription ends: the user cancelled it, or Stripe stopped trying to charge the card. */
export type Ending = "cancelled" | "lapsed";

/**
 * How the subscription ends or has ended, or null while it goes on. A failed charge alone, "past_due" at Stripe, is no
 * ending: Stripe still tries the card (spec.md, "Build step 4", point 3). Once it stops, it cancels the subscription
 * for the reason "payment_failed", as the setting in DEPLOY.md, step 9, has it do.
 */
export function endingOf(
  { status, cancel_at, end_reason }: Pick<StoredSubscription, "status" | "cancel_at" | "end_reason">,
): Ending | null {
  if (status === "canceled") return end_reason === "payment_failed" ? "lapsed" : "cancelled";
  return cancel_at === null ? null : "cancelled";
}

/**
 * The moment until which the subscription gives the full version, in milliseconds since the epoch: Infinity while it
 * goes on, also between the end of a period and the charge for the next, and -Infinity when it gives none.
 */
function givesFullUntil(subscription: StoredSubscription): number {
  const { status, paid_until: paidUntil, cancel_at: cancelAt } = subscription;
  if (paidUntil === null) return -Infinity;
  switch (endingOf(subscription)) {
    case null:
      return Infinity;
    case "lapsed":
      return -Infinity;
    case "cancelled":
      // Stripe charges for a new period up to an hour after it has begun, with the subscription "active" meanwhile: a
      // user who cancels in that hour is about to be charged for the period that cancel_at ends.
      return status === "active" ? Math.max(paidUntil.getTime(), cancelAt!.getTime()) : paidUntil.getTime();
  }
}

/**
 * Whether Stripe still tries the card for the period after the last one paid, of a subscription the user has cancelled.
 * A charge that succeeds brings the full version back until `cancel_at`, so a new payment could be a second one for the
 * same days. It ends when Stripe stops trying, which cancels the subscription, and at `cancel_at` at the latest.
 */
function isStillCharged({ status, cancel_at: cancelAt }: StoredSubscription): boolean {
  return status === "past_due" && cancelAt !== null && cancelAt.getTime() > now().getTime();
}

/**
 * The version the account is on; `fullUntil`, when the full version ends, or null when it goes on or the account has
 * none; `stillCharged`, whether an account without the full version has a cancelled subscription whose card Stripe still
 * tries, so that it must not pay anew; and `customerId`, Stripe's id of the customer who pays for the full version or
 * whose card is still tried, or null when there is none.
 */
export type AccountStanding = {
  version: AccountVersion;
  fullUntil: Date | null;
  stillCharged: boolean;
  customerId: string | null;
};

export async function accountStanding(accountId: string, client: Pool | PoolClient = db()): Promise<AccountStanding> {
  const { rows } = await client.query<StoredSubscription>(
    `SELECT page_status, status, paid_until, cancel_at, end_reason, stripe_customer_id
       FROM subscriptions WHERE account_id = $1`, [accountId]);
  let last: StoredSubscription | null = null;
  let until = now().getTime();
  for (const row of rows) {
    if (givesFullUntil(row) <= until) continue;
    last = row;
    until = givesFullUntil(row);
  }
  if (last) {
    return {
      version: "full", fullUntil: until === Infinity ? null : new Date(until), stillCharged: false,
      customerId: last.stripe_customer_id,
    };
  }
  const awaited = rows.some(({ page_status, status, paid_until }) => page_status === "complete" && paid_until === null
    && status !== "incomplete_expired" && status !== "canceled");
  const charged = rows.find(isStillCharged);
  return {
    version: awaited ? "confirming" : "free", fullUntil: null, stillCharged: charged !== undefined,
    customerId: charged?.stripe_customer_id ?? null,
  };
}

export async function accountVersion(accountId: string, client?: Pool | PoolClient): Promise<AccountVersion> {
  return (await accountStanding(accountId, client)).version;
}

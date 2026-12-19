// Stripe, as the product's own tests play it: what the stand-in is told to do and to answer (lib/stripe-stand-in.ts), a
// payment on its page, and events sent to the product as Stripe signs them; and the lines the product logs meanwhile.
import { randomUUID } from "node:crypto";
import { readFileSync } from "node:fs";
import type { Pool } from "pg";
import Stripe from "stripe";
import { expect, inject, vi } from "vitest";
import { STRIPE_STAND_IN_ENV } from "../scripts/local-product.mjs";
import { setClock } from "./users";
import { Visitor } from "./visitor";

/** The moment the payment tests start at; an event a test signs itself is signed then, unless it says otherwise. */
export const NOW = "2026-03-05T12:00:00Z";

export const seconds = (instant: string) => Date.parse(instant) / 1000;

export async function stripeWill(settings: {
  accepts: boolean; paidUntil?: string; sendsEvents?: boolean; closing?: "refused" | "failed";
}) {
  expect((await new Visitor().call("PUT", "/api/test/stripe", settings)).status).toBe(200);
}

export const startPayment = (user: Visitor, period: unknown = "month") => user.call("POST", "/api/payment", { period });

export async function openPaymentPage(user: Visitor, period?: string): Promise<string> {
  const started = await startPayment(user, period);
  expect(started.status, JSON.stringify(started.body)).toBe(201);
  return started.body.paymentPage;
}

/** Pays on the payment page, and gives the address at the product that the page sends the browser back to. */
export async function payOn(user: Visitor, paymentPage: string): Promise<string> {
  const paid = await user.call("POST", paymentPage);
  expect(paid.status).toBe(303);
  return paid.location!;
}

export async function version(user: Visitor): Promise<string> {
  const answer = await user.call("GET", "/api/payment");
  expect(answer.status).toBe(200);
  return answer.body.version;
}

export async function accountIdIn(database: Pool, user: Visitor): Promise<string> {
  const { rows } = await database.query(
    "SELECT a.id FROM accounts a JOIN auth_users u ON u.id = a.user_id WHERE u.email = $1", [(await user.today()).email]);
  return rows[0].id;
}

/** Stripe's id of the subscription of a user who has paid once. */
export async function subscriptionIdIn(database: Pool, user: Visitor): Promise<string> {
  const { rows } = await database.query(
    "SELECT stripe_subscription_id FROM subscriptions WHERE account_id = $1", [await accountIdIn(database, user)]);
  return rows[0].stripe_subscription_id;
}

/** Makes Stripe, asked for the subscription from now on, answer it as it was, if it had one, with `changes`. */
export async function atStripe(subscriptionId: string, changes: Record<string, unknown>) {
  const path = `/api/test/stripe/v1/subscriptions/${subscriptionId}`;
  const { status, body } = await new Visitor().call("GET", path);
  const before = status === 200 ? body : {};
  expect((await new Visitor().call("PUT", path, { ...before, ...changes })).status).toBe(200);
}

export const invoiceFor = (status: "paid" | "open", periodEnd: string) => ({
  id: `in_${randomUUID()}`, object: "invoice", status, lines: { data: [{ period: { end: seconds(periodEnd) } }] },
});

export const subscriptionEvent = (type: string, subscriptionId: string) => JSON.stringify(
  { id: `evt_${randomUUID()}`, object: "event", type, data: { object: { id: subscriptionId, object: "subscription" } } });

export const invoiceEvent = (type: string, subscriptionId: string) => JSON.stringify({
  id: `evt_${randomUUID()}`, object: "event", type,
  data: { object: { object: "invoice", parent: { subscription_details: { subscription: subscriptionId } } } },
});

export const signed = (event: string, { secret = STRIPE_STAND_IN_ENV.STRIPE_WEBHOOK_SECRET, at = seconds(NOW) } = {}) =>
  Stripe.webhooks.generateTestHeaderString({ payload: event, secret, timestamp: at });

export async function send(
  event: string, signature: string | null = signed(event), product = inject("baseUrl"),
): Promise<number> {
  const headers: Record<string, string> = signature === null ? {} : { "stripe-signature": signature };
  return (await fetch(`${product}/api/payment/events`, { method: "POST", headers, body: event })).status;
}

export const TEST_PRODUCT = { url: inject("baseUrl"), log: inject("serverLog") };

/** Half an hour into the month after the one paid for at NOW. */
export const WHILE_RETRIED = "2026-04-05T12:30:00Z";

/**
 * Has `user`, who paid for a month at NOW, cancel after the charge for the next month failed and while Stripe still tries
 * the card, and moves the clock to WHILE_RETRIED.
 */
export async function cancelWhileRetried(database: Pool, user: Visitor) {
  const subscriptionId = await subscriptionIdIn(database, user);
  // A visit on the way: a sign-in ends 30 days after the last.
  await setClock("2026-04-01T12:00:00Z");
  await user.today();
  await setClock(WHILE_RETRIED);
  const nextMonthEnds = "2026-05-05T12:00:00Z";
  await atStripe(subscriptionId, {
    status: "past_due", latest_invoice: invoiceFor("open", nextMonthEnds),
    cancel_at: seconds(nextMonthEnds), cancellation_details: { reason: "cancellation_requested" },
  });
  const event = subscriptionEvent("customer.subscription.updated", subscriptionId);
  expect(await send(event, signed(event, { at: seconds(WHILE_RETRIED) }))).toBe(200);
}

/** The lines the product logs while `act` runs, without their time. */
export async function loggedDuring(act: () => Promise<unknown>, product = TEST_PRODUCT): Promise<string[]> {
  const before = readFileSync(product.log).length;
  await act();
  // A line may reach the file after the answer reaches the test, so a request that logs a line of its own marks the end.
  await new Visitor("UTC", product.url).open("/api/auth/magic-link/verify?token=none");
  return vi.waitFor(() => {
    const lines = readFileSync(product.log).subarray(before).toString("utf8").split("\n").filter(Boolean)
      .map((line) => line.replace(/^\S+Z /, ""));
    expect(lines.at(-1)).toBe("sign-in failed, by a link sent by email: INVALID_TOKEN");
    return lines.slice(0, -1);
  });
}

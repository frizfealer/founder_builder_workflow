import Stripe from "stripe";
import { fromEnvironment, productAddress } from "./environment";
import type { PricePeriod } from "./full-version";
import { STAND_IN_PATH } from "./stripe-stand-in";
import { testSwitchesAreOn } from "./test-switches";

// The payment adapter (architecture notes, provider adapters, R4): the one place the product reaches Stripe. In a local
// or test run, where the test switches work, Stripe's library sends its requests to the stand-in instead
// (lib/stripe-stand-in.ts); everything else here is the same for both. An error thrown here never holds the key, an
// email address or Stripe's own message, which may quote either, so its message can go to the log.

const STRIPE = "https://api.stripe.com";

/** Stripe waits for the answer to an event while the product asks it for the subscription, so neither can take long. */
const TIMEOUT_MS = 10_000;

/** A key that moves no money (https://docs.stripe.com/keys). */
const TEST_KEY = /^(sk|rk)_test_/;

const PRICE_SETTINGS: Record<PricePeriod, string> = { month: "STRIPE_PRICE_MONTHLY", year: "STRIPE_PRICE_YEARLY" };

function stripe(): Stripe {
  const key = fromEnvironment("STRIPE_SECRET_KEY");
  if (!TEST_KEY.test(key)) {
    throw new Error("STRIPE_SECRET_KEY is not one of Stripe's test keys, which start with sk_test_ or rk_test_");
  }
  return new Stripe(key, {
    timeout: TIMEOUT_MS,
    maxNetworkRetries: 1,
    telemetry: false,
    httpClient: testSwitchesAreOn() ? Stripe.createFetchHttpClient(fetchFromStandIn) : undefined,
  });
}

function fetchFromStandIn(url: string | URL | Request, init?: RequestInit): Promise<Response> {
  return fetch(String(url).replace(STRIPE, `${productAddress()}${STAND_IN_PATH}`), init);
}

async function answerOf<T>(asked: Promise<T>): Promise<T> {
  try {
    return await asked;
  } catch (error) {
    if (!(error instanceof Stripe.errors.StripeError)) throw error;
    throw new Error(`the request to Stripe failed: ${[error.type, error.code].filter(Boolean).join(", ")}`);
  }
}

/**
 * Opens a page of Stripe's on which the price of `period` is paid by card, and gives its address and Stripe's id of it.
 * `subscriptionId` is our own id for the subscription it starts, which SubscriptionAtStripe gives back. Stripe sends the
 * user to `paidUrl` once the payment is made, and to `unpaidUrl` when they leave without paying.
 */
export async function openPaymentPage({ period, subscriptionId, paidUrl, unpaidUrl }: {
  period: PricePeriod;
  subscriptionId: string;
  paidUrl: string;
  unpaidUrl: string;
}): Promise<{ id: string; address: string }> {
  const page = await answerOf(stripe().checkout.sessions.create({
    mode: "subscription",
    line_items: [{ price: fromEnvironment(PRICE_SETTINGS[period]), quantity: 1 }],
    // Other ways to pay can fail days after the page has said the payment was made.
    allowed_payment_method_types: ["card"],
    subscription_data: { metadata: { subscription_id: subscriptionId } },
    success_url: paidUrl,
    cancel_url: unpaidUrl,
  }));
  if (!page.url) throw new Error("Stripe gave a payment page no address");
  return { id: page.id, address: page.url };
}

/**
 * Makes sure that a payment page can no longer be paid: "expired" when it never was, "complete" when it has been. Throws
 * when that is not sure, as when Stripe cannot be reached.
 */
export async function closePaymentPage(id: string): Promise<"expired" | "complete"> {
  // Closed first and read only when Stripe refuses, as it does for a page that is not open
  // (https://docs.stripe.com/api/checkout/sessions/expire): read first, it could still be paid before it is closed.
  const { status } = await answerOf(stripe().checkout.sessions.expire(id).catch((error) => {
    if (error instanceof Stripe.errors.StripeInvalidRequestError) return stripe().checkout.sessions.retrieve(id);
    throw error;
  }));
  switch (status) {
    case "expired":
      return "expired";
    case "complete":
      return "complete";
  }
  throw new Error(`Stripe refused to close the earlier payment page, whose status is ${status}`);
}

/**
 * An event Stripe sent. `stripeSubscriptionId` is Stripe's id of the subscription it is about, or null for an event of a
 * type that subscriptionOf does not read, even one about a subscription.
 */
export type PaymentEvent = { id: string; type: string; stripeSubscriptionId: string | null };

/**
 * Reads an event from the request's body exactly as it was received, and its Stripe-Signature header. Answers null when
 * the signature is not Stripe's for this body, or is more than five minutes old.
 */
export function paymentEventFrom(body: string, signature: string | null): PaymentEvent | null {
  const secret = fromEnvironment("STRIPE_WEBHOOK_SECRET");
  let event: Stripe.Event;
  try {
    event = Stripe.webhooks.constructEvent(body, signature ?? "", secret);
  } catch (error) {
    if (error instanceof Stripe.errors.StripeSignatureVerificationError) return null;
    throw error;
  }
  return { id: event.id, type: event.type, stripeSubscriptionId: subscriptionOf(event) };
}

function subscriptionOf(event: Stripe.Event): string | null {
  switch (event.type) {
    case "customer.subscription.updated":
    case "customer.subscription.deleted":
      return event.data.object.id;
    case "invoice.paid":
    case "invoice.payment_failed":
      return idOf(event.data.object.parent?.subscription_details?.subscription);
    default:
      return null;
  }
}

/**
 * A subscription as it is at Stripe now. `subscriptionId` is the id openPaymentPage was given, or null for a
 * subscription not started there. `paidUntil` is the end of the period its latest invoice is for, or null when that
 * invoice is not paid. The other fields are Stripe's, as migrations/1797552000000_subscriptions.sql says.
 */
export type SubscriptionAtStripe = {
  subscriptionId: string | null;
  customerId: string | null;
  status: string;
  paidUntil: Date | null;
  cancelAt: Date | null;
  endedAt: Date | null;
  endReason: string | null;
};

export async function subscriptionAtStripe(stripeSubscriptionId: string): Promise<SubscriptionAtStripe> {
  const found = await answerOf(stripe().subscriptions.retrieve(stripeSubscriptionId, { expand: ["latest_invoice"] }));
  return {
    subscriptionId: found.metadata.subscription_id ?? null,
    customerId: idOf(found.customer),
    status: found.status,
    paidUntil: periodPaidBy(found.latest_invoice),
    cancelAt: dateOf(found.cancel_at),
    endedAt: dateOf(found.ended_at),
    endReason: found.cancellation_details?.reason ?? null,
  };
}

/**
 * Read from the invoice, not from the subscription's current period: at a renewal the subscription moves to the new
 * period, still "active", before that period's charge is tried.
 */
function periodPaidBy(invoice: string | Stripe.Invoice | null): Date | null {
  if (invoice === null || typeof invoice === "string" || invoice.status !== "paid") return null;
  const ends = invoice.lines.data.map((line) => line.period.end);
  return ends.length === 0 ? null : dateOf(Math.max(...ends));
}

function idOf(object: string | { id: string } | null | undefined): string | null {
  return typeof object === "string" ? object : object?.id ?? null;
}

/** Stripe gives a moment in seconds. */
function dateOf(seconds: number | null): Date | null {
  return seconds === null ? null : new Date(seconds * 1000);
}

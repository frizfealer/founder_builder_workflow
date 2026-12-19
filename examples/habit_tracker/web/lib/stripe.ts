import Stripe from "stripe";
import { fromEnvironment, productAddress } from "./environment";
import type { PricePeriod } from "./full-version";
import { STAND_IN_PATH } from "./stripe-stand-in";
import { testSwitchesAreOn } from "./test-switches";

// The payment adapter (architecture notes, provider adapters, R4): the one place the product reaches Stripe. In a local
// or test run, where the test switches work, Stripe's library sends its requests to the stand-in instead
// (lib/stripe-stand-in.ts); everything else here is the same for both. The message of an error thrown here can go to the
// log: it holds Stripe's own only as withoutSecrets leaves it.

const STRIPE = "https://api.stripe.com";

/** Stripe waits for the answer to an event while the product asks it for the subscription, so neither can take long. */
const TIMEOUT_MS = 10_000;

/** A key that moves no money (https://docs.stripe.com/keys). */
const TEST_KEY = /^(sk|rk)_test_/;

const PRICE_SETTINGS: Record<PricePeriod, string> = { month: "STRIPE_PRICE_MONTHLY", year: "STRIPE_PRICE_YEARLY" };
const PRICE_ID = /^price_/;

/**
 * Stripe's id of the price of `period`. Throws when either setting holds something else, such as the price's amount, so
 * that the first payment tried at either price shows the mistake. The message names the setting and not what it holds,
 * which may be a key entered in the wrong place.
 */
function priceId(period: PricePeriod): string {
  for (const setting of Object.values(PRICE_SETTINGS)) {
    if (!PRICE_ID.test(fromEnvironment(setting))) {
      throw new Error(`${setting} is not the id of a price at Stripe, which starts with price_`);
    }
  }
  return fromEnvironment(PRICE_SETTINGS[period]);
}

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
    throw new Error(`the request to Stripe failed: ${whyItFailed(error)}`);
  }
}

/** The kind of error and the message Stripe gave, as it may go to the log. */
export function whyItFailed(error: Stripe.errors.StripeError): string {
  const kind = [error.type, error.code].filter(Boolean).join(", ");
  const message = withoutSecrets(error.message);
  return message ? `${kind}: ${message}` : kind;
}

const LEFT_OUT = "[left out]";
const OBJECT_ID = /^[a-z]+_[\w-]+$/;

/**
 * Stripe's message on one line, without what it may quote of a request or of a customer: a key, an email address, a
 * number of four digits or more, as a card's, and anything in quotation marks, as a name, but the id of an object of
 * Stripe's.
 */
function withoutSecrets(message: string): string {
  return message
    .replace(/\s+/g, " ")
    .replace(/\b(?:sk|rk|pk|whsec)_[\w*]+/g, LEFT_OUT)
    .replace(/[^\s'"<>(),;:]+@[^\s'"<>(),;:]+/g, LEFT_OUT)
    // An apostrophe, as in "can't", has a letter on both sides.
    .replace(/(?<!\w)(['"])(.*?)\1(?!\w)/g, (quoted, _mark, text) => (OBJECT_ID.test(text) ? quoted : LEFT_OUT))
    // Not the digits within an id.
    .replace(/(?<![\w-])\d[\d -]{2,}\d(?![\w-])/g, LEFT_OUT);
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
    line_items: [{ price: priceId(period), quantity: 1 }],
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
 * Opens the customer portal, a page of Stripe's on which the customer cancels a subscription or changes their card, and
 * gives its address. What it offers is set at Stripe (DEPLOY.md, step 9). Its link back leads to `backUrl`.
 */
export async function openPortal(customerId: string, backUrl: string): Promise<string> {
  const portal = await answerOf(stripe().billingPortal.sessions.create({ customer: customerId, return_url: backUrl }));
  return portal.url;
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
    cancelAt: cancellationOf(found),
    endedAt: dateOf(found.ended_at),
    endReason: found.cancellation_details?.reason ?? null,
  };
}

/**
 * When a cancellation asked for takes effect. By the subscription's billing mode, Stripe's documentation promises either
 * a cancel_at or only cancel_at_period_end
 * (https://docs.stripe.com/customer-management/integrate-customer-portal, "customer.subscription.deleted").
 */
function cancellationOf(subscription: Stripe.Subscription): Date | null {
  if (subscription.cancel_at !== null || !subscription.cancel_at_period_end) return dateOf(subscription.cancel_at);
  return dateOf(Math.max(...subscription.items.data.map((item) => item.current_period_end)));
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

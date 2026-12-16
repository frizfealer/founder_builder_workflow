import { randomUUID } from "node:crypto";
import Stripe from "stripe";
import { now } from "./clock";
import { fromEnvironment, productAddress } from "./environment";
import { FULL_VERSION_PRICES, type FullVersionPrice } from "./full-version";
import { assertTestSwitchesAreOn } from "./test-switches";

// The stand-in for Stripe in a local or test run, answering under STAND_IN_PATH (app/api/test/stripe/) what Stripe's
// library asks (lib/stripe.ts). It holds what a test has told it and the payment pages opened, and no other logic of
// Stripe's (DECISIONS.md, "What a product's tests run against"): what it answers of a subscription is what the payment,
// or a test, last made it.

export const STAND_IN_PATH = "/api/test/stripe";

/** What becomes of a request to close an open payment page; "refused" and "failed" leave it open. */
export const CLOSINGS = ["works", "refused", "failed"] as const;

/**
 * What a test has set: whether a payment is accepted, whether its event is then sent before the user is back at the
 * product, and whether a payment page can be closed. While events are not sent they are held, as when Stripe's are late.
 */
export type StandInSettings = { accepts: boolean; sendsEvents: boolean; closing: (typeof CLOSINGS)[number] };

/** A payment page opened for one price, as the product asked for it. Only an open one takes a payment. */
export type PaymentPage = {
  id: string;
  /** In Stripe's words. */
  status: "open" | "complete" | "expired";
  price: FullVersionPrice;
  metadata: Record<string, string>;
  paidUrl: string;
  unpaidUrl: string;
};

type StandIn = StandInSettings & {
  pages: Map<string, PaymentPage>;
  subscriptions: Map<string, object>;
  /** The paid invoices whose events are not sent yet. */
  held: object[];
};

// Kept on globalThis because Next.js may load this module once per route, and every route must see one stand-in.
const shared = globalThis as typeof globalThis & { habitTrackerStripe?: StandIn };
const standIn = (shared.habitTrackerStripe ??= {
  accepts: false, sendsEvents: true, closing: "works", pages: new Map(), subscriptions: new Map(), held: [],
});

/** Once events are sent again, those held are sent before this ends. */
export async function setStandIn({ accepts, sendsEvents, closing }: StandInSettings): Promise<void> {
  assertTestSwitchesAreOn();
  standIn.accepts = accepts;
  standIn.sendsEvents = sendsEvents;
  standIn.closing = closing;
  await sendHeld();
}

/** Opens a page from the form Stripe's library sends; null when it names no price of ours. */
export function openPage(asked: URLSearchParams): PaymentPage | null {
  assertTestSwitchesAreOn();
  const price = priceNamed(asked.get("line_items[0][price]"));
  if (!price) return null;
  const id = `cs_test_${randomUUID()}`;
  const metadata: Record<string, string> = {};
  for (const [name, value] of asked) {
    const key = /^subscription_data\[metadata\]\[(\w+)\]$/.exec(name)?.[1];
    if (key) metadata[key] = value;
  }
  const page: PaymentPage = {
    id, status: "open", price, metadata,
    paidUrl: asked.get("success_url") ?? "", unpaidUrl: asked.get("cancel_url") ?? "",
  };
  standIn.pages.set(id, page);
  return page;
}

/** The page as Stripe's library reads one. */
export function inStripesForm({ id, status }: PaymentPage): object {
  const url = status === "open" ? `${productAddress()}${STAND_IN_PATH}/pay/${id}` : null;
  return { id, object: "checkout.session", status, url };
}

/** Closes an open page, unless a test has said that closing is refused or fails. A page not open is refused, as by Stripe. */
export function closePage(page: PaymentPage): StandInSettings["closing"] {
  assertTestSwitchesAreOn();
  if (page.status !== "open") return "refused";
  if (standIn.closing === "works") page.status = "expired";
  return standIn.closing;
}

function priceNamed(stripePriceId: string | null): FullVersionPrice | undefined {
  const ofPeriod = { month: fromEnvironment("STRIPE_PRICE_MONTHLY"), year: fromEnvironment("STRIPE_PRICE_YEARLY") };
  return FULL_VERSION_PRICES.find(({ period }) => ofPeriod[period] === stripePriceId);
}

export function pageOf(id: string): PaymentPage | undefined {
  assertTestSwitchesAreOn();
  return standIn.pages.get(id);
}

/**
 * Pays on the page for one period of its price from now, by the product's clock. False when the payment is refused, as
 * on a page that is not open, which starts no subscription.
 */
export async function pay(page: PaymentPage): Promise<boolean> {
  assertTestSwitchesAreOn();
  if (!standIn.accepts || page.status !== "open") return false;
  page.status = "complete";
  const start = now();
  const end = new Date(start);
  if (page.price.period === "month") end.setUTCMonth(end.getUTCMonth() + 1);
  else end.setUTCFullYear(end.getUTCFullYear() + 1);
  const id = `sub_${randomUUID()}`;
  const invoice = {
    id: `in_${randomUUID()}`, object: "invoice", status: "paid",
    parent: { type: "subscription_details", subscription_details: { subscription: id, metadata: page.metadata } },
    lines: { object: "list", data: [{ object: "line_item", period: { start: seconds(start), end: seconds(end) } }] },
  };
  setSubscription(id, {
    id, object: "subscription", status: "active", customer: `cus_${randomUUID()}`, metadata: page.metadata,
    cancel_at: null, ended_at: null, cancellation_details: null, latest_invoice: invoice,
  });
  standIn.held.push(invoice);
  await sendHeld();
  return true;
}

const seconds = (instant: Date) => Math.floor(instant.getTime() / 1000);

async function sendHeld(): Promise<void> {
  if (!standIn.sendsEvents) return;
  for (const invoice of standIn.held.splice(0)) await sendEvent("invoice.paid", invoice);
}

/** Sends an event to the product's own address for events, signed as Stripe signs. */
async function sendEvent(type: string, object: object): Promise<void> {
  const sent = seconds(now());
  const body = JSON.stringify({ id: `evt_${randomUUID()}`, object: "event", type, created: sent, data: { object } });
  const signature = Stripe.webhooks.generateTestHeaderString({
    payload: body, secret: fromEnvironment("STRIPE_WEBHOOK_SECRET"), timestamp: sent,
  });
  await fetch(`${productAddress()}/api/payment/events`, {
    method: "POST", headers: { "content-type": "application/json", "stripe-signature": signature }, body,
  });
}

/** Sets what the stand-in answers from now on when it is asked for the subscription, in Stripe's own form. */
export function setSubscription(id: string, subscription: object): void {
  assertTestSwitchesAreOn();
  standIn.subscriptions.set(id, subscription);
}

export function subscriptionNow(id: string): object | undefined {
  assertTestSwitchesAreOn();
  return standIn.subscriptions.get(id);
}

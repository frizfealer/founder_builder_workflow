import { randomUUID } from "node:crypto";
import Stripe from "stripe";
import { now } from "./clock";
import { fromEnvironment, productAddress } from "./environment";
import { FULL_VERSION_PRICES, type FullVersionPrice, type PricePeriod } from "./full-version";
import { assertTestSwitchesAreOn } from "./test-switches";

// The stand-in for Stripe in a local or test run, answering under STAND_IN_PATH (app/api/test/stripe/) what Stripe's
// library asks (lib/stripe.ts). It holds what a test has told it and the pages opened, and no other logic of Stripe's
// (DECISIONS.md, "What a product's tests run against"): what it answers of a subscription is what the payment, the
// customer portal's page, or a test last made it. It never ends a subscription by itself when its period is over.

export const STAND_IN_PATH = "/api/test/stripe";

/** What becomes of a request to close an open payment page; "refused" and "failed" leave it open. */
export const CLOSINGS = ["works", "refused", "failed"] as const;

/**
 * What a test has set: whether a payment is accepted; until when a payment accepted pays, or null for one period of its
 * price; whether an event is sent at once, so before the user is back at the product; and whether a payment page can be
 * closed. While events are not sent they are held, as when Stripe's are late.
 */
export type StandInSettings = {
  accepts: boolean;
  paidUntil: Date | null;
  sendsEvents: boolean;
  closing: (typeof CLOSINGS)[number];
};

/** How a test can make Stripe report that a subscription ends, in the words of lib/account-version.ts's Ending. */
export const ENDINGS = ["cancelled", "lapsed"] as const;

/** A payment page opened for one price, as the product asked for it. */
export type PaymentPage = {
  id: string;
  /** In Stripe's words. */
  status: "open" | "complete" | "expired";
  price: FullVersionPrice;
  metadata: Record<string, string>;
  paidUrl: string;
  unpaidUrl: string;
};

/** A subscription in Stripe's form, as far as the stand-in reads one: a test may put any other in its place. */
type Subscription = { id: string; customer: string; latest_invoice: Invoice };
type Invoice = { lines: { data: { period: { end: number } }[] } };

/** A page of the customer portal's, opened for one customer. */
export type PortalPage = { id: string; customerId: string; backUrl: string };

type StandIn = StandInSettings & {
  pages: Map<string, PaymentPage>;
  portalPages: Map<string, PortalPage>;
  subscriptions: Map<string, object>;
  /** Stripe's id of the subscription the last payment accepted started. */
  lastPaid: string | null;
  /** The events not sent yet. */
  held: { type: string; object: object }[];
};

// Kept on globalThis because Next.js may load this module once per route, and every route must see one stand-in.
const shared = globalThis as typeof globalThis & { habitTrackerStripe?: StandIn };
const standIn: StandIn = (shared.habitTrackerStripe ??= {
  accepts: false, paidUntil: null, sendsEvents: true, closing: "works",
  pages: new Map(), portalPages: new Map(), subscriptions: new Map(), lastPaid: null, held: [],
});

/** Once events are sent again, those held are sent before this ends. */
export async function setStandIn({ accepts, paidUntil, sendsEvents, closing }: StandInSettings): Promise<void> {
  assertTestSwitchesAreOn();
  standIn.accepts = accepts;
  standIn.paidUntil = paidUntil;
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

export function inStripesForm({ id, status }: PaymentPage): object {
  const url = status === "open" ? `${productAddress()}${STAND_IN_PATH}/pay/${id}` : null;
  return { id, object: "checkout.session", status, url };
}

/** Closes an open page, unless a test has said that closing is refused or fails. */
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
 * Pays on the page for one period of its price from now, by the product's clock, or until the moment a test has set,
 * whether or not the user has paid before. False when the payment is refused, as
 * on a page that is not open, which starts no subscription.
 */
export async function pay(page: PaymentPage): Promise<boolean> {
  assertTestSwitchesAreOn();
  if (!standIn.accepts || page.status !== "open") return false;
  page.status = "complete";
  const start = now();
  const end = standIn.paidUntil ?? onePeriodAfter(start, page.price.period);
  const id = `sub_${randomUUID()}`;
  const invoice = {
    id: `in_${randomUUID()}`, object: "invoice", status: "paid",
    parent: { type: "subscription_details", subscription_details: { subscription: id, metadata: page.metadata } },
    lines: { object: "list", data: [{ object: "line_item", period: { start: seconds(start), end: seconds(end) } }] },
  };
  setSubscription(id, {
    id, object: "subscription", status: "active", customer: `cus_${randomUUID()}`, metadata: page.metadata,
    cancel_at: null, cancel_at_period_end: false, ended_at: null, cancellation_details: null, latest_invoice: invoice,
  });
  standIn.lastPaid = id;
  await report("invoice.paid", invoice);
  return true;
}

function onePeriodAfter(start: Date, period: PricePeriod): Date {
  const end = new Date(start);
  if (period === "month") end.setUTCMonth(end.getUTCMonth() + 1);
  else end.setUTCFullYear(end.getUTCFullYear() + 1);
  return end;
}

/**
 * Makes Stripe report that the subscription the last payment accepted started ends, and gives until when it is paid, or
 * null when no payment was accepted yet. The report is the one Stripe sent in the owner's sandbox on 2026-12-18:
 * "lapsed", for a card it stopped trying, is customer.subscription.deleted with the reason payment_failed; "cancelled"
 * is customer.subscription.updated, with the cancellation set for the end of the period paid.
 */
export async function endLastPaid(ending: (typeof ENDINGS)[number]): Promise<Date | null> {
  assertTestSwitchesAreOn();
  if (standIn.lastPaid === null) return null;
  return endSubscription(standIn.subscriptions.get(standIn.lastPaid) as Subscription, ending);
}

async function endSubscription(subscription: Subscription, ending: (typeof ENDINGS)[number]): Promise<Date> {
  const { id, latest_invoice: invoice } = subscription;
  const periodEnd = invoice.lines.data[0].period.end;
  if (ending === "cancelled") {
    setSubscription(id, {
      ...subscription, cancel_at: periodEnd, cancel_at_period_end: true,
      cancellation_details: { reason: "cancellation_requested" },
    });
    await report("customer.subscription.updated", subscriptionNow(id)!);
  } else {
    setSubscription(id, {
      ...subscription, status: "canceled", ended_at: seconds(now()),
      cancellation_details: { reason: "payment_failed" }, latest_invoice: { ...invoice, status: "open" },
    });
    await report("customer.subscription.deleted", subscriptionNow(id)!);
  }
  return new Date(periodEnd * 1000);
}

/** Opens a page in the customer portal's place from the form Stripe's library sends; null for a customer it lacks. */
export function openPortalPage(asked: URLSearchParams): PortalPage | null {
  assertTestSwitchesAreOn();
  const customerId = asked.get("customer");
  if (customerId === null || !subscriptionOf(customerId)) return null;
  const page = { id: `bps_${randomUUID()}`, customerId, backUrl: asked.get("return_url") ?? "" };
  standIn.portalPages.set(page.id, page);
  return page;
}

export function portalInStripesForm({ id }: PortalPage): object {
  return { id, object: "billing_portal.session", url: `${productAddress()}${STAND_IN_PATH}/portal/${id}` };
}

export function portalPageOf(id: string): PortalPage | undefined {
  assertTestSwitchesAreOn();
  return standIn.portalPages.get(id);
}

/** Cancels the subscription of the customer the portal's page is open for, for the end of the period paid. */
export async function cancelOn(page: PortalPage): Promise<void> {
  assertTestSwitchesAreOn();
  await endSubscription(subscriptionOf(page.customerId)!, "cancelled");
}

function subscriptionOf(customerId: string): Subscription | undefined {
  return ([...standIn.subscriptions.values()] as Subscription[]).find(({ customer }) => customer === customerId);
}

const seconds = (instant: Date) => Math.floor(instant.getTime() / 1000);

async function report(type: string, object: object): Promise<void> {
  standIn.held.push({ type, object });
  await sendHeld();
}

async function sendHeld(): Promise<void> {
  if (!standIn.sendsEvents) return;
  for (const { type, object } of standIn.held.splice(0)) await sendEvent(type, object);
}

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

export function setSubscription(id: string, subscription: object): void {
  assertTestSwitchesAreOn();
  standIn.subscriptions.set(id, subscription);
}

export function subscriptionNow(id: string): object | undefined {
  assertTestSwitchesAreOn();
  return standIn.subscriptions.get(id);
}

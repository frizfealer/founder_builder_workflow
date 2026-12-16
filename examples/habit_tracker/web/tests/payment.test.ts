// Paying for the full version (use case 7; rule 8a; AD-7), through the HTTP API (AD-2) on this run's fresh database
// (AD-4), with the stand-in in Stripe's place (lib/stripe-stand-in.ts). No request here goes to Stripe. Each test signs
// up users of its own. The database is read for what the API does not show: what is stored of a subscription, for the
// later slices. The pages are in tests/offer-on-pages.test.ts.
import { randomUUID } from "node:crypto";
import { readFileSync } from "node:fs";
import pg from "pg";
import Stripe from "stripe";
import { afterAll, beforeAll, beforeEach, describe, expect, inject, test, vi } from "vitest";
import { STRIPE_STAND_IN_ENV } from "../scripts/local-product.mjs";
import { newLiveLikeUser, newUser } from "./users";
import { Visitor, type Answer } from "./visitor";

const database = new pg.Pool({ connectionString: inject("databaseUrl") });
const liveLikeDatabase = new pg.Pool({ connectionString: inject("liveLikeDatabaseUrl") });
afterAll(() => Promise.all([database.end(), liveLikeDatabase.end()]));

const NOW = "2026-03-05T12:00:00Z";
const IN_A_MONTH = "2026-04-05T12:00:00Z";
const IN_A_YEAR = "2027-03-05T12:00:00Z";
const IN_TWO_MONTHS = "2026-05-05T12:00:00Z";

const THREE = ["Read", "Walk", "Water"];

const seconds = (instant: string) => Date.parse(instant) / 1000;

async function stripeWill(settings: { accepts: boolean; sendsEvents?: boolean; closing?: "refused" | "failed" }) {
  expect((await new Visitor().call("PUT", "/api/test/stripe", settings)).status).toBe(200);
}

beforeEach(() => stripeWill({ accepts: true }));

// So that a visitor without a sign-in is no one.
const actForFixedUser = (on: boolean) => new Visitor().call("PUT", "/api/test/fixed-user", { on });
beforeAll(() => actForFixedUser(false));
afterAll(() => actForFixedUser(true));

const start = (user: Visitor, period: unknown = "month") => user.call("POST", "/api/payment", { period });

async function openPaymentPage(user: Visitor, period?: string): Promise<string> {
  const started = await start(user, period);
  expect(started.status, JSON.stringify(started.body)).toBe(201);
  return started.body.paymentPage;
}

/** Pays on the payment page, and gives the address at the product that the page sends the browser back to. */
async function payOn(user: Visitor, paymentPage: string): Promise<string> {
  const paid = await user.call("POST", paymentPage);
  expect(paid.status).toBe(303);
  return paid.location!;
}

/** A user with three active habits who has paid, and Stripe's id of the subscription. */
async function paidUser(): Promise<{ user: Visitor; subscriptionId: string }> {
  const user = await newUser("payment", NOW, THREE);
  await user.open(await payOn(user, await openPaymentPage(user)));
  expect(await version(user)).toBe("full");
  return { user, subscriptionId: (await stored(user))[0].stripe_subscription_id };
}

/** Tries to pay on each page in turn, and gives which of them took a payment. */
async function payableOf(user: Visitor, paymentPages: string[]): Promise<boolean[]> {
  const payable: boolean[] = [];
  for (const page of paymentPages) payable.push((await user.call("POST", page)).status === 303);
  return payable;
}

async function version(user: Visitor): Promise<string> {
  const answer = await user.call("GET", "/api/payment");
  expect(answer.status).toBe(200);
  return answer.body.version;
}

const addHabit = (user: Visitor, name = "Stretch") =>
  user.call("POST", "/api/habits", { name, colour: "green", icon: "book" });

async function accountId(user: Visitor, from = database): Promise<string> {
  const { rows } = await from.query(
    "SELECT a.id FROM accounts a JOIN auth_users u ON u.id = a.user_id WHERE u.email = $1", [(await user.today()).email]);
  return rows[0].id;
}

async function stored(user: Visitor) {
  return (await database.query("SELECT * FROM subscriptions WHERE account_id = $1", [await accountId(user)])).rows;
}

/** Makes Stripe, asked for the subscription from now on, answer it as it was, if it had one, with `changes`. */
async function atStripe(subscriptionId: string, changes: Record<string, unknown>) {
  const path = `/api/test/stripe/v1/subscriptions/${subscriptionId}`;
  const { status, body } = await new Visitor().call("GET", path);
  const before = status === 200 ? body : {};
  expect((await new Visitor().call("PUT", path, { ...before, ...changes })).status).toBe(200);
}

const invoiceFor = (status: "paid" | "open", periodEnd: string) => ({
  id: `in_${randomUUID()}`, object: "invoice", status, lines: { data: [{ period: { end: seconds(periodEnd) } }] },
});

const subscriptionEvent = (type: string, subscriptionId: string) => JSON.stringify(
  { id: `evt_${randomUUID()}`, object: "event", type, data: { object: { id: subscriptionId, object: "subscription" } } });

const invoiceEvent = (type: string, subscriptionId: string) => JSON.stringify({
  id: `evt_${randomUUID()}`, object: "event", type,
  data: { object: { object: "invoice", parent: { subscription_details: { subscription: subscriptionId } } } },
});

const signed = (event: string, { secret = STRIPE_STAND_IN_ENV.STRIPE_WEBHOOK_SECRET, at = seconds(NOW) } = {}) =>
  Stripe.webhooks.generateTestHeaderString({ payload: event, secret, timestamp: at });

async function send(event: string, signature: string | null = signed(event), product = inject("baseUrl")): Promise<number> {
  const headers: Record<string, string> = signature === null ? {} : { "stripe-signature": signature };
  return (await fetch(`${product}/api/payment/events`, { method: "POST", headers, body: event })).status;
}

const TEST_PRODUCT = { url: inject("baseUrl"), log: inject("serverLog") };
const LIVE_LIKE_PRODUCT = { url: inject("liveLikeUrl"), log: inject("liveLikeServerLog") };

/** The lines the product logs while `act` runs, without their time. */
async function loggedDuring(act: () => Promise<unknown>, product = TEST_PRODUCT): Promise<string[]> {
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

const about = (answer: Answer) => [answer.status, answer.body.error];

describe("starting a payment", () => {
  test.each([
    { period: "month", price: "3 US dollars a month" },
    { period: "year", price: "20 US dollars a year" },
  ])("test_a_free_user_is_sent_to_a_payment_page_for_the_price_of_a_$period", async ({ period, price }) => {
    const user = await newUser("payment", NOW, []);

    const shown = await user.open(await openPaymentPage(user, period));

    expect(shown.status).toBe(200);
    expect(shown.body).toContain(`<strong>${price}</strong>`);
    expect(await version(user)).toBe("free");
  });

  test("test_no_one_signed_in_starts_no_payment", async () => {
    expect((await start(new Visitor())).status).toBe(401);
    expect((await new Visitor().call("GET", "/api/payment")).status).toBe(401);
  });

  test.each(["week", "", null, 3])("test_a_payment_for_the_period_%j_is_refused", async (period) => {
    const user = await newUser("payment", NOW, []);

    expect((await start(user, period)).status).toBe(400);
    expect(await stored(user)).toEqual([]);
  });

  test("test_an_account_with_the_full_version_is_refused_a_second_payment", async () => {
    const { user } = await paidUser();

    expect(about(await start(user, "year"))).toEqual([409, "you have the full version already"]);
    expect(await stored(user)).toHaveLength(1);
  });

  test("test_a_key_that_is_not_a_test_key_starts_no_payment_and_is_not_in_the_log", async () => {
    const user = await newLiveLikeUser(liveLikeDatabase, "payment.refused.key@example.com");
    const id = await accountId(user, liveLikeDatabase);
    let answer: Answer;

    const lines = await loggedDuring(async () => (answer = await start(user)), LIVE_LIKE_PRODUCT);

    expect(about(answer!)).toEqual([503, "the payment page could not be opened"]);
    expect(lines).toEqual([
      "payment not started: STRIPE_SECRET_KEY is not one of Stripe's test keys, which start with sk_test_ or rk_test_"]);
    expect((await liveLikeDatabase.query("SELECT 1 FROM subscriptions WHERE account_id = $1", [id])).rows).toEqual([]);
  });
});

describe("one payment page at a time", () => {
  const CONFIRMING = [409, "your payment is being confirmed, so there is no need to pay again"];

  test("test_of_two_pages_opened_only_the_later_one_can_be_paid", async () => {
    const user = await newUser("payment", NOW, []);
    const monthly = await openPaymentPage(user, "month");
    const yearly = await openPaymentPage(user, "year");

    expect((await user.open(monthly)).body).toContain("This payment page has expired.");
    expect(await payableOf(user, [monthly, yearly, yearly])).toEqual([false, true, false]);

    expect(await version(user)).toBe("full");
    const paid = (await stored(user)).filter((row) => row.stripe_subscription_id !== null);
    expect(paid).toEqual([expect.objectContaining({ paid_until: new Date(IN_A_YEAR) })]);
  });

  test("test_of_starts_sent_at_once_only_one_page_can_be_paid", async () => {
    const user = await newUser("payment", NOW, []);

    const started = await Promise.all([start(user, "month"), start(user, "year"), start(user, "month")]);

    expect(started.map(({ status }) => status)).toEqual([201, 201, 201]);
    const payable = await payableOf(user, started.map(({ body }) => body.paymentPage));
    expect(payable.filter(Boolean)).toHaveLength(1);
  });

  test("test_one_user_s_start_leaves_another_s_page_open", async () => {
    const user = await newUser("payment", NOW, []);
    const other = await newUser("payment", NOW, []);
    const page = await openPaymentPage(user);

    await openPaymentPage(other);

    expect(await payableOf(user, [page])).toEqual([true]);
  });

  test("test_a_page_paid_before_the_user_is_back_is_being_confirmed_and_no_other_opens", async () => {
    await stripeWill({ accepts: true, sendsEvents: false });
    const user = await newUser("payment", NOW, THREE);
    await payOn(user, await openPaymentPage(user));

    expect(about(await start(user, "year"))).toEqual(CONFIRMING);

    expect(await version(user)).toBe("confirming");
    expect((await addHabit(user)).status).toBe(409);
    expect(about(await start(user))).toEqual(CONFIRMING);
    expect(await stored(user)).toEqual([expect.objectContaining({ paid_until: null })]);
    await stripeWill({ accepts: true });
    expect(await version(user)).toBe("full");
  });

  test("test_a_page_that_expired_by_itself_keeps_no_one_from_paying", async () => {
    const user = await newUser("payment", NOW, []);
    const old = await openPaymentPage(user);
    const atStripe = `/api/test/stripe/v1/checkout/sessions/${old.split("/").at(-1)}`;
    expect((await new Visitor().call("POST", `${atStripe}/expire`)).body.status).toBe("expired");

    const page = await openPaymentPage(user);

    expect(await payableOf(user, [old, page])).toEqual([false, true]);
    expect(await version(user)).toBe("full");
  });

  test.each([
    { closing: "failed", cause: "the request to Stripe failed: StripeAPIError" },
    { closing: "refused", cause: "Stripe refused to close the earlier payment page, whose status is open" },
  ] as const)("test_no_second_page_opens_when_closing_the_first_is_$closing", async ({ closing, cause }) => {
    const user = await newUser("payment", NOW, []);
    const first = await openPaymentPage(user);
    const before = await stored(user);
    await stripeWill({ accepts: true, closing });
    let answer: Answer;

    const lines = await loggedDuring(async () => (answer = await start(user, "year")));

    expect(about(answer!)).toEqual([503, "the payment page could not be opened"]);
    expect(lines).toEqual([`payment not started: ${cause}`]);
    expect(await stored(user)).toEqual(before);
    await stripeWill({ accepts: true });
    const second = await openPaymentPage(user, "year");
    expect(await payableOf(user, [first, second])).toEqual([false, true]);
  });

  test("test_a_start_after_a_first_payment_that_came_to_nothing_opens_a_page", async () => {
    await stripeWill({ accepts: true, sendsEvents: false });
    const user = await newUser("payment", NOW, []);
    const id = await subscribeWithoutEvent(user);
    await atStripe(id, { status: "incomplete_expired", latest_invoice: invoiceFor("open", IN_A_MONTH) });
    expect(await send(subscriptionEvent("customer.subscription.updated", id))).toBe(200);

    expect(await payableOf(user, [await openPaymentPage(user)])).toEqual([true]);
  });
});

describe("a payment made", () => {
  test.each([
    { period: "month", paidUntil: IN_A_MONTH },
    { period: "year", paidUntil: IN_A_YEAR },
  ])("test_paying_gives_the_full_version_and_lifts_the_limit_for_a_$period", async ({ period, paidUntil }) => {
    const user = await newUser("payment", NOW, THREE);
    expect((await addHabit(user)).status).toBe(402);
    const paymentPage = await openPaymentPage(user, period);

    const lines = await loggedDuring(async () => user.open(await payOn(user, paymentPage)));

    expect(await version(user)).toBe("full");
    expect((await addHabit(user)).status).toBe(201);
    expect((await addHabit(user, "Swim")).status).toBe(201);
    expect(lines).toEqual([`full version gained, account ${await accountId(user)}`]);
    expect(await stored(user)).toEqual([expect.objectContaining({
      status: "active", paid_until: new Date(paidUntil), cancel_at: null, ended_at: null, end_reason: null,
      stripe_customer_id: expect.stringMatching(/^cus_/),
    })]);
  });

  test("test_an_archived_habit_can_be_restored_past_the_limit", async () => {
    const { user } = await paidUser();
    const [habit] = (await user.today()).habits;
    await user.call("POST", `/api/habits/${habit.id}/archive`);
    await addHabit(user);

    expect((await user.call("POST", `/api/habits/${habit.id}/restore`)).status).toBe(200);
    expect((await user.today()).habits).toHaveLength(4);
  });

  test("test_a_payment_that_is_not_accepted_leaves_the_account_free", async () => {
    await stripeWill({ accepts: false });
    const user = await newUser("payment", NOW, THREE);

    const tried = await user.call("POST", await openPaymentPage(user));

    expect(tried.body).toContain("The payment was refused.");
    expect(await version(user)).toBe("free");
    expect((await addHabit(user)).status).toBe(402);
    expect((await start(user)).status).toBe(201);
  });

  test("test_one_user_s_payment_gives_another_nothing", async () => {
    const { subscriptionId } = await paidUser();
    const other = await newUser("payment", NOW, THREE);
    await openPaymentPage(other);

    expect(await send(invoiceEvent("invoice.paid", subscriptionId))).toBe(200);

    expect(await version(other)).toBe("free");
  });
});

describe("back from the payment page before the event", () => {
  test("test_the_payment_is_being_confirmed_until_the_event_arrives", async () => {
    await stripeWill({ accepts: true, sendsEvents: false });
    const user = await newUser("payment", NOW, THREE);
    const back = await payOn(user, await openPaymentPage(user));
    expect(await version(user)).toBe("free");

    const returned = await user.open(back);

    expect([returned.status, returned.location]).toEqual([303, `${user.product}/settings`]);
    expect(await version(user)).toBe("confirming");
    expect(about(await start(user))).toEqual([409, "your payment is being confirmed, so there is no need to pay again"]);
    expect(about(await addHabit(user))).toEqual([409, "your payment is being confirmed, so try again in a moment"]);
    expect(await stored(user)).toEqual([expect.objectContaining({ paid_until: null, stripe_subscription_id: null })]);
  });

  test("test_coming_back_again_after_the_event_changes_nothing", async () => {
    const { user } = await paidUser();
    const before = await stored(user);

    await user.open(`/api/payment/return?subscription=${before[0].id}`);

    expect(await stored(user)).toEqual(before);
  });

  test("test_another_user_or_no_one_at_the_address_back_changes_nothing_and_goes_to_the_settings", async () => {
    await stripeWill({ accepts: true, sendsEvents: false });
    const user = await newUser("payment", NOW, []);
    const other = await newUser("payment", NOW, []);
    const back = await payOn(user, await openPaymentPage(user));

    const answers = [
      await other.open(back), await new Visitor().open(back), await other.open("/api/payment/return?subscription=x"),
    ];

    expect(answers.map(({ location }) => location)).toEqual(Array(3).fill(`${user.product}/settings`));
    expect([await version(user), await version(other)]).toEqual(["free", "free"]);
  });
});

describe("Stripe's events", () => {
  test("test_an_event_without_a_valid_signature_is_refused_and_changes_nothing", async () => {
    const { user, subscriptionId } = await paidUser();
    const before = await stored(user);
    await atStripe(subscriptionId, { status: "canceled", ended_at: seconds(NOW) });
    const event = subscriptionEvent("customer.subscription.deleted", subscriptionId);
    const answers: number[] = [];

    const lines = await loggedDuring(async () => {
      for (const signature of [
        null, "", "t=1,v1=0",
        signed(event, { secret: "another" }),
        signed(event.replace("deleted", "updated")),
        signed(event, { at: seconds(NOW) - 301 }),
      ]) answers.push(await send(event, signature));
    });

    expect(answers).toEqual(Array(6).fill(400));
    expect(lines).toEqual(Array(6).fill("payment event refused: its signature is not valid"));
    expect(await stored(user)).toEqual(before);
    expect(await send(event)).toBe(200);
    expect((await stored(user))[0].status).toBe("canceled");
  });

  test("test_an_event_sent_twice_even_at_once_gives_the_full_version_once", async () => {
    await stripeWill({ accepts: true, sendsEvents: false });
    const user = await newUser("payment", NOW, []);
    const id = await subscribeWithoutEvent(user);
    const event = invoiceEvent("invoice.paid", id);

    const lines = await loggedDuring(async () => {
      expect(await Promise.all([send(event), send(event)])).toEqual([200, 200]);
    });
    const after = await stored(user);

    expect(await version(user)).toBe("full");
    expect(lines).toEqual([`full version gained, account ${await accountId(user)}`]);
    expect(await loggedDuring(() => send(event))).toEqual([]);
    expect(await stored(user)).toEqual(after);
  });

  test("test_events_out_of_order_leave_the_subscription_as_it_is_at_stripe", async () => {
    await stripeWill({ accepts: true, sendsEvents: false });
    const user = await newUser("payment", NOW, []);
    const id = await subscribeWithoutEvent(user);
    await atStripe(id, {
      status: "canceled", ended_at: seconds(NOW), cancellation_details: { reason: "cancellation_requested" },
    });
    const expected = [expect.objectContaining({
      status: "canceled", ended_at: new Date(NOW), end_reason: "cancellation_requested", paid_until: new Date(IN_A_MONTH),
    })];

    expect(await send(subscriptionEvent("customer.subscription.deleted", id))).toBe(200);
    expect(await stored(user)).toEqual(expected);
    expect(await send(subscriptionEvent("customer.subscription.updated", id))).toBe(200);
    expect(await send(invoiceEvent("invoice.paid", id))).toBe(200);
    expect(await stored(user)).toEqual(expected);
  });

  test("test_an_event_waits_for_one_being_stored_and_then_stores_what_stripe_answers_by_then", async () => {
    const { user, subscriptionId } = await paidUser();
    // Stands for the other event: it holds the lock storeSubscription in lib/payment.ts takes.
    const other = await database.connect();
    try {
      await other.query("BEGIN");
      await other.query("SELECT pg_advisory_xact_lock(hashtextextended($1, 0))", [subscriptionId]);
      const sent = send(subscriptionEvent("customer.subscription.updated", subscriptionId));
      // Long enough for an event that does not wait to be stored.
      await new Promise((resolve) => setTimeout(resolve, 500));
      await atStripe(subscriptionId, { status: "past_due" });
      await other.query("COMMIT");

      expect(await sent).toBe(200);
    } finally {
      other.release();
    }

    expect((await stored(user))[0].status).toBe("past_due");
  });

  test("test_an_event_that_cannot_be_stored_is_logged_and_stored_when_sent_again", async () => {
    const { user, subscriptionId } = await paidUser();
    const unknown = `sub_${randomUUID()}`;
    const event = subscriptionEvent("customer.subscription.updated", unknown);

    const lines = await loggedDuring(async () => expect(await send(event)).toBe(500));

    expect(lines).toEqual([`payment event not stored, customer.subscription.updated ${JSON.parse(event).id}: `
      + "the request to Stripe failed: StripeInvalidRequestError, resource_missing"]);

    const [{ id }] = await stored(user);
    const found = (await new Visitor().call("GET", `/api/test/stripe/v1/subscriptions/${subscriptionId}`)).body;
    await atStripe(unknown, { ...found, id: unknown, metadata: { subscription_id: id }, status: "past_due" });
    expect(await send(event)).toBe(200);
    expect((await stored(user))[0].status).toBe("past_due");
  });

  test("test_an_event_about_nothing_of_ours_is_taken_and_changes_nothing", async () => {
    const { user, subscriptionId } = await paidUser();
    const before = await stored(user);
    const theirs = `sub_${randomUUID()}`;
    await atStripe(theirs, { id: theirs, metadata: {}, status: "active", customer: "cus_1", latest_invoice: null });
    const event = subscriptionEvent("customer.subscription.updated", theirs);

    expect(await loggedDuring(async () => expect(await send(event)).toBe(200))).toEqual([
      `payment event ignored, customer.subscription.updated ${JSON.parse(event).id}: its subscription is no account's`]);
    expect(await send(subscriptionEvent("charge.succeeded", subscriptionId))).toBe(200);

    expect(await stored(user)).toEqual(before);
  });

  test("test_no_key_secret_or_email_is_in_the_log", () => {
    for (const log of [inject("serverLog"), inject("liveLikeServerLog")]) {
      expect(readFileSync(log, "utf8")).not.toMatch(/sk_test_stand|whsec|webhook-secret|@|example\.com/);
    }
  });
});

describe("what becomes of a subscription", () => {
  test("test_a_renewal_paid_moves_the_end_of_the_period_paid_and_one_not_paid_yet_does_not", async () => {
    const { user, subscriptionId } = await paidUser();

    await atStripe(subscriptionId, { latest_invoice: invoiceFor("open", IN_TWO_MONTHS) });
    expect(await send(subscriptionEvent("customer.subscription.updated", subscriptionId))).toBe(200);
    expect((await stored(user))[0].paid_until).toEqual(new Date(IN_A_MONTH));

    await atStripe(subscriptionId, { latest_invoice: invoiceFor("paid", IN_TWO_MONTHS) });
    expect(await send(invoiceEvent("invoice.paid", subscriptionId))).toBe(200);
    expect((await stored(user))[0].paid_until).toEqual(new Date(IN_TWO_MONTHS));
  });

  test.each([
    {
      what: "a failed charge", type: "invoice.payment_failed",
      changes: { status: "past_due", latest_invoice: invoiceFor("open", IN_TWO_MONTHS) },
      columns: { status: "past_due", cancel_at: null, ended_at: null, end_reason: null },
    },
    {
      what: "a cancellation for the end of the period", type: "customer.subscription.updated",
      changes: { cancel_at: seconds(IN_A_MONTH), cancellation_details: { reason: "cancellation_requested" } },
      columns: {
        status: "active", cancel_at: new Date(IN_A_MONTH), ended_at: null, end_reason: "cancellation_requested",
      },
    },
    {
      what: "a cancelled subscription's end", type: "customer.subscription.deleted",
      changes: {
        status: "canceled", cancel_at: seconds(IN_A_MONTH), ended_at: seconds(IN_A_MONTH),
        cancellation_details: { reason: "cancellation_requested" },
      },
      columns: {
        status: "canceled", cancel_at: new Date(IN_A_MONTH), ended_at: new Date(IN_A_MONTH),
        end_reason: "cancellation_requested",
      },
    },
    {
      what: "a lapse after failed charges", type: "customer.subscription.deleted",
      changes: {
        status: "canceled", ended_at: seconds(IN_A_MONTH), latest_invoice: invoiceFor("open", IN_TWO_MONTHS),
        cancellation_details: { reason: "payment_failed" },
      },
      columns: { status: "canceled", cancel_at: null, ended_at: new Date(IN_A_MONTH), end_reason: "payment_failed" },
    },
  ])("test_the_full_version_stays_and_what_is_stored_tells_of: $what", async ({ type, changes, columns }) => {
    const { user, subscriptionId } = await paidUser();
    await atStripe(subscriptionId, changes);

    const event = (type.startsWith("invoice") ? invoiceEvent : subscriptionEvent)(type, subscriptionId);
    expect(await send(event)).toBe(200);

    expect(await stored(user)).toEqual([expect.objectContaining({ ...columns, paid_until: new Date(IN_A_MONTH) })]);
    expect(await version(user)).toBe("full");
    expect((await addHabit(user)).status).toBe(201);
  });

  test("test_a_cancellation_taken_back_is_stored_as_none", async () => {
    const { user, subscriptionId } = await paidUser();
    await atStripe(subscriptionId, { cancel_at: seconds(IN_A_MONTH) });
    await send(subscriptionEvent("customer.subscription.updated", subscriptionId));
    expect((await stored(user))[0].cancel_at).toEqual(new Date(IN_A_MONTH));

    await atStripe(subscriptionId, { cancel_at: null });
    await send(subscriptionEvent("customer.subscription.updated", subscriptionId));

    expect((await stored(user))[0].cancel_at).toBeNull();
  });
});

describe("started as live", () => {
  test("test_an_event_is_checked_against_the_set_secret_and_not_stored_with_a_key_that_is_no_test_key", async () => {
    const product = LIVE_LIKE_PRODUCT.url;
    const event = subscriptionEvent("customer.subscription.updated", `sub_${randomUUID()}`);
    const at = Math.floor(Date.now() / 1000);

    const lines = await loggedDuring(async () => {
      expect(await send(event, signed(event, { at }), product)).toBe(400);
      expect(await send(event, signed(event, { at, secret: inject("liveLikeWebhookSecret") }), product)).toBe(500);
    }, LIVE_LIKE_PRODUCT);

    expect(lines).toEqual([
      "payment event refused: its signature is not valid",
      `payment event not stored, customer.subscription.updated ${JSON.parse(event).id}: `
        + "STRIPE_SECRET_KEY is not one of Stripe's test keys, which start with sk_test_ or rk_test_",
    ]);
  });
});

/**
 * Pays, and gives Stripe's id of a subscription that Stripe answers as the one paid for. The id is made up here, as a
 * test cannot read the one the stand-in gave before its event is sent. Call it only after stripeWill has held the events
 * back: otherwise the payment's own event gives the account the full version first.
 */
async function subscribeWithoutEvent(user: Visitor): Promise<string> {
  const back = await payOn(user, await openPaymentPage(user));
  const ours = new URL(back).searchParams.get("subscription");
  const id = `sub_${randomUUID()}`;
  await atStripe(id, {
    id, status: "active", customer: "cus_1", metadata: { subscription_id: ours }, cancel_at: null, ended_at: null,
    cancellation_details: null, latest_invoice: invoiceFor("paid", IN_A_MONTH),
  });
  return id;
}

// What follows a payment that ended, and which habits keep working on the free version (rules 7 and 8; spec.md, "Build
// step 4", points 3 and 4; AD-7), through the HTTP API (AD-2) on this run's fresh database (AD-4), with the stand-in in
// Stripe's place (lib/stripe-stand-in.ts). Each test signs up users of its own. The database is read for
// what the API does not show, and written to make what no request can. The pages are in tests/offer-on-pages.test.ts.
import { randomUUID } from "node:crypto";
import { readFileSync } from "node:fs";
import pg from "pg";
import { afterAll, beforeAll, beforeEach, describe, expect, inject, test } from "vitest";
import {
  NOW, WHILE_RETRIED, accountIdIn, atStripe, cancelWhileRetried, invoiceEvent, invoiceFor, loggedDuring,
  openPaymentPage, payOn, seconds, send, signed, startPayment, stripeWill, subscriptionEvent, subscriptionIdIn, version,
} from "./stripe";
import { actForFixedUser, newUser, setClock } from "./users";
import { Visitor, type Answer, type TodayView } from "./visitor";

const database = new pg.Pool({ connectionString: inject("databaseUrl") });
afterAll(() => database.end());

const FIVE = ["Read", "Walk", "Water", "Swim", "Stretch"];
const TODAY = "2026-03-05";
const MONDAY = "2026-03-02";
const IN_A_MONTH = "2026-04-05T12:00:00Z";
const IN_TWO_MONTHS = "2026-05-05T12:00:00Z";
const READ_ONLY = [403, "the habit is read-only on the free version"];

const about = (answer: Answer) => [answer.status, answer.body.error];

beforeAll(() => actForFixedUser(false));
afterAll(() => actForFixedUser(true));
beforeEach(() => stripeWill({ accepts: true }));

async function pay(user: Visitor) {
  await user.open(await payOn(user, await openPaymentPage(user)));
  expect(await version(user)).toBe("full");
}

/** Makes Stripe report that of the subscription last paid for. */
async function stripeReports(subscription: "lapsed" | "cancelled"): Promise<{ paidUntil: string }> {
  const answer = await new Visitor().call("POST", "/api/test/stripe/report", { subscription });
  expect(answer.status, JSON.stringify(answer.body)).toBe(200);
  return answer.body;
}

/** Creates the habits in this order, the first named the oldest, and gives their ids by name. */
async function createInOrder(user: Visitor, names: string[]): Promise<Record<string, string>> {
  const ids: Record<string, string> = {};
  for (const name of names) {
    const answer = await user.call("POST", "/api/habits", { name, colour: "green", icon: "book" });
    expect(answer.status, JSON.stringify(answer.body)).toBe(201);
    ids[name] = answer.body.habits[0].id;
  }
  return ids;
}

type Paid = { user: Visitor; ids: Record<string, string>; subscriptionId: string };

/** A user who has paid, until `paidUntil` or for a month, with the habits created in this order. */
async function paidUser({ habits = FIVE, paidUntil, timeZone }: {
  habits?: string[]; paidUntil?: string; timeZone?: string;
} = {}): Promise<Paid> {
  const user = await newUser("ended-payment", NOW, [], timeZone);
  await stripeWill({ accepts: true, paidUntil });
  await pay(user);
  return { user, ids: await createInOrder(user, habits), subscriptionId: await subscriptionIdIn(database, user) };
}

/** The same, whose payment has lapsed. */
async function lapsedUser(habits = FIVE): Promise<Paid> {
  const paid = await paidUser({ habits });
  await stripeReports("lapsed");
  return paid;
}

const checkIn = (user: Visitor, habitId: string, day = TODAY, done = true) =>
  user.call("PUT", `/api/habits/${habitId}/days/${day}`, { done });
const archive = (user: Visitor, habitId: string) => user.call("POST", `/api/habits/${habitId}/archive`);
const restore = (user: Visitor, habitId: string) => user.call("POST", `/api/habits/${habitId}/restore`);
const choose = (user: Visitor, chosen: unknown) => user.call("PUT", "/api/habits/working", { chosen });
const payment = async (user: Visitor) => (await user.call("GET", "/api/payment")).body;

const namesOf = (view: TodayView, readOnly: boolean) =>
  view.habits.filter((habit) => habit.readOnly === readOnly).map((habit) => habit.name).sort();

/** The names of the habits that a check-in today is taken for, and refused for as read-only, as the server answers. */
async function checkedIn(user: Visitor): Promise<{ working: string[]; readOnly: string[] }> {
  const answer: { working: string[]; readOnly: string[] } = { working: [], readOnly: [] };
  const view = await user.today();
  for (const { id, name } of view.habits) {
    const tried = await checkIn(user, id, view.today);
    if (tried.status === 200) answer.working.push(name);
    else {
      expect(about(tried)).toEqual(READ_ONLY);
      answer.readOnly.push(name);
    }
  }
  // What the page is told agrees with what the server does.
  expect(answer.working.sort()).toEqual(namesOf(view, false));
  expect(answer.readOnly.sort()).toEqual(namesOf(view, true));
  return answer;
}

/** Moves the clock to a moment in April, with a visit on the way: a sign-in ends 30 days after the last. */
async function inApril(user: Visitor, now: string) {
  await setClock("2026-04-01T12:00:00Z");
  await user.today();
  await setClock(now);
}

describe("when the full version ends", () => {
  test("test_a_cancelled_subscription_keeps_it_until_the_end_of_the_period_paid_and_then_warns", async () => {
    const { user, ids } = await paidUser({ paidUntil: "2026-03-31T12:00:00Z" });
    for (const id of Object.values(ids)) expect((await checkIn(user, id, MONDAY)).status).toBe(200);
    expect(await payment(user)).toEqual({ version: "full", fullUntil: null, stillCharged: false });

    await stripeReports("cancelled");

    expect(await payment(user)).toEqual({ version: "full", fullUntil: "2026-03-31", stillCharged: false });
    await setClock("2026-03-31T11:59:59Z");
    expect((await checkedIn(user)).working).toHaveLength(5);
    expect((await user.today()).readOnlyWarning).toBe(false);

    await setClock("2026-03-31T12:00:00Z");
    expect(await payment(user)).toEqual({ version: "free", fullUntil: null, stillCharged: false });
    const view = await user.today();
    expect(view.readOnlyWarning).toBe(true);
    expect(namesOf(view, false)).toEqual(["Read", "Walk", "Water"]);
    expect(view.habits).toHaveLength(5);
    const { rows } = await database.query(
      "SELECT 1 FROM day_records WHERE habit_id = ANY($1::uuid[]) AND day = $2", [Object.values(ids), MONDAY]);
    expect(rows).toHaveLength(5);
  });

  test("test_the_day_it_ends_is_the_one_in_the_account_s_time_zone", async () => {
    const { user } = await paidUser({ habits: [], paidUntil: "2026-03-31T20:00:00Z", timeZone: "Asia/Tokyo" });

    await stripeReports("cancelled");

    expect((await payment(user)).fullUntil).toBe("2026-04-01");
  });

  test("test_a_cancellation_taken_back_ends_nothing", async () => {
    const { user, subscriptionId } = await paidUser({ habits: [] });
    await stripeReports("cancelled");

    await atStripe(subscriptionId, { cancel_at: null, cancel_at_period_end: false, cancellation_details: null });
    expect(await send(subscriptionEvent("customer.subscription.updated", subscriptionId))).toBe(200);

    expect(await payment(user)).toEqual({ version: "full", fullUntil: null, stillCharged: false });
    await inApril(user, "2026-04-05T13:00:00Z");
    expect(await version(user)).toBe("full");
  });

  test.each([
    { what: "told by cancel_at_period_end alone", changes: {
      cancel_at_period_end: true, cancel_at: null, items: { data: [{ current_period_end: seconds(IN_A_MONTH) }] },
    } },
    { what: "that took effect at Stripe at once", changes: {
      status: "canceled", ended_at: seconds(NOW), cancellation_details: { reason: "cancellation_requested" },
    } },
  ])("test_the_period_paid_is_kept_by_a_cancellation $what", async ({ changes }) => {
    const { user, subscriptionId } = await paidUser({ habits: [] });
    await atStripe(subscriptionId, changes);

    expect(await send(subscriptionEvent("customer.subscription.updated", subscriptionId))).toBe(200);

    expect(await payment(user)).toEqual({ version: "full", fullUntil: "2026-04-05", stillCharged: false });
    await inApril(user, IN_A_MONTH);
    expect(await version(user)).toBe("free");
  });

  test("test_a_card_that_fails_keeps_it_until_stripe_stops_trying", async () => {
    const { user, ids, subscriptionId } = await paidUser();
    await inApril(user, "2026-04-15T12:00:00Z");
    await atStripe(subscriptionId, { status: "past_due", latest_invoice: invoiceFor("open", IN_TWO_MONTHS) });
    const event = invoiceEvent("invoice.payment_failed", subscriptionId);

    expect(await send(event, signed(event, { at: seconds("2026-04-15T12:00:00Z") }))).toBe(200);

    expect(await payment(user)).toEqual({ version: "full", fullUntil: null, stillCharged: false });
    expect((await checkIn(user, ids.Stretch, "2026-04-15")).status).toBe(200);

    await stripeReports("lapsed");

    expect(await payment(user)).toEqual({ version: "free", fullUntil: null, stillCharged: false });
    expect(about(await checkIn(user, ids.Stretch, "2026-04-15"))).toEqual(READ_ONLY);
    expect(await user.today()).toMatchObject({ readOnlyWarning: true, habits: Array(5).fill({}) });
  });

  test("test_a_cancellation_between_a_renewal_and_its_charge_waits_for_the_charge", async () => {
    const { user, subscriptionId } = await paidUser({ habits: [] });
    const charged = async (changes: Record<string, unknown>) => {
      await atStripe(subscriptionId, changes);
      const event = subscriptionEvent("customer.subscription.updated", subscriptionId);
      expect(await send(event)).toBe(200);
    };
    const renewed = {
      cancel_at: seconds(IN_TWO_MONTHS), cancellation_details: { reason: "cancellation_requested" },
      latest_invoice: invoiceFor("open", IN_TWO_MONTHS),
    };

    await charged({ ...renewed, status: "active" });
    await inApril(user, "2026-04-05T12:30:00Z");
    expect(await payment(user)).toEqual({ version: "full", fullUntil: "2026-05-05", stillCharged: false });

    // The charge failed, so the period paid is the one before.
    await setClock(NOW);
    await charged({ ...renewed, status: "past_due" });
    await setClock("2026-04-05T12:30:00Z");
    expect(await version(user)).toBe("free");
  });

  test.each([
    { what: "lapsed", set: "status = 'canceled', end_reason = 'payment_failed', ended_at = $2", at: NOW, after: "free" },
    { what: "was cancelled for a day to come", set: "cancel_at = $2", at: IN_A_MONTH, after: "full" },
  ])("test_a_subscription_stored_before_this_was_built_ends_with_no_event: $what", async ({ set, at, after }) => {
    const { user } = await paidUser();

    await database.query(`UPDATE subscriptions SET ${set} WHERE account_id = $1`, [await accountIdIn(database, user), at]);

    expect(await version(user)).toBe(after);
    await inApril(user, IN_A_MONTH);
    const view = await user.today();
    expect([view.readOnlyWarning, view.habits.length, await version(user)]).toEqual([true, 5, "free"]);
  });

  test("test_one_user_s_lapse_takes_nothing_from_another", async () => {
    const other = await paidUser();
    await lapsedUser();

    expect((await checkedIn(other.user)).readOnly).toEqual([]);
  });
});

describe("read-only habits", () => {
  test("test_the_three_oldest_by_creation_work_whatever_was_moved_archived_and_restored_since", async () => {
    const { user, ids } = await paidUser();
    await user.call("PUT", "/api/habits/order", { habitIds: ["Swim", "Read", "Stretch", "Water", "Walk"].map((name) => ids[name]) });
    await archive(user, ids.Read);
    expect((await restore(user, ids.Read)).status).toBe(200);

    await stripeReports("lapsed");

    expect(await checkedIn(user)).toEqual({ working: ["Read", "Walk", "Water"], readOnly: ["Stretch", "Swim"] });
  });

  test("test_every_change_but_archiving_is_refused_and_stores_nothing", async () => {
    const { user, ids } = await paidUser();
    await checkIn(user, ids.Stretch, MONDAY);
    await stripeReports("lapsed");
    const before = (await user.today()).habits.find((habit) => habit.name === "Stretch");

    const answers = [
      await checkIn(user, ids.Stretch),
      await user.call("PUT", `/api/habits/${ids.Stretch}/days/${TODAY}`, { done: true, forToday: true }),
      await checkIn(user, ids.Stretch, "2026-03-03"),
      await checkIn(user, ids.Stretch, MONDAY, false),
      await checkIn(user, ids.Stretch.toUpperCase()),
      await user.call("PUT", `/api/habits/${ids.Stretch}`, { name: "Stretch more", colour: "red", icon: "pen" }),
      await user.call("PUT", `/api/habits/${ids.Stretch}/categories`, { categories: ["health"] }),
    ];

    expect(answers.map(about)).toEqual(Array(answers.length).fill(READ_ONLY));
    expect((await user.today()).habits.find((habit) => habit.name === "Stretch")).toEqual(before);
    expect((await archive(user, ids.Stretch)).status).toBe(200);
    expect((await user.call("GET", "/api/habits/archived")).body.habits).toEqual([expect.objectContaining({ name: "Stretch" })]);
  });

  test("test_the_history_of_every_habit_can_be_read_and_says_which_are_read_only", async () => {
    const { user, ids } = await paidUser();
    for (const id of Object.values(ids)) await checkIn(user, id, MONDAY);
    await stripeReports("lapsed");

    const { body } = await user.call("GET", "/api/history");

    expect(body.habits.map((habit: { name: string; readOnly: boolean; days: { date: string; done: boolean }[] }) =>
      [habit.name, habit.readOnly, habit.days.filter((day) => day.done).map((day) => day.date)]))
      .toEqual(["Stretch", "Swim", "Water", "Walk", "Read"].map((name) =>
        [name, ["Stretch", "Swim"].includes(name), [MONDAY]]));
  });

  test("test_when_a_working_habit_is_archived_the_oldest_read_only_one_starts_to_work", async () => {
    const { user, ids } = await lapsedUser();

    await archive(user, ids.Walk);
    expect(await checkedIn(user)).toEqual({ working: ["Read", "Swim", "Water"], readOnly: ["Stretch"] });

    await archive(user, ids.Read);
    expect(await checkedIn(user)).toEqual({ working: ["Stretch", "Swim", "Water"], readOnly: [] });
    expect((await user.today()).readOnlyWarning).toBe(false);
  });

  test("test_adding_or_restoring_a_habit_brings_the_offer_and_changes_nothing", async () => {
    const { user, ids } = await paidUser();
    await archive(user, ids.Read);
    await stripeReports("lapsed");
    const before = await user.today();

    const answers = [
      await restore(user, ids.Read), await user.call("POST", "/api/habits", { name: "Cook", colour: "green", icon: "book" }),
      await user.call("PUT", "/api/habits/active", {
        chosen: [ids.Read, ids.Walk, ids.Water], others: [ids.Swim, ids.Stretch],
      }),
    ];

    expect(answers.map(({ status }) => status)).toEqual([402, 402, 409]);
    expect(await user.today()).toEqual(before);
  });

  test("test_an_account_that_never_paid_and_had_more_than_three_is_treated_the_same", async () => {
    const user = await newUser("ended-payment", NOW, []);
    const ids = await createInOrder(user, ["Read", "Walk", "Water"]);
    await archive(user, ids.Read);
    await createInOrder(user, ["Swim"]);
    expect((await user.today()).readOnlyWarning).toBe(false);
    await database.query("UPDATE habits SET archived = false WHERE id = $1", [ids.Read]);

    expect(await checkedIn(user)).toEqual({ working: ["Read", "Walk", "Water"], readOnly: ["Swim"] });
    expect((await user.today()).readOnlyWarning).toBe(true);
  });
});

describe("choosing which three keep working", () => {
  test("test_the_three_chosen_work_the_others_are_read_only_and_the_warning_does_not_come_back", async () => {
    const { user, ids } = await paidUser();
    for (const id of Object.values(ids)) await checkIn(user, id, MONDAY);
    await stripeReports("lapsed");
    expect((await user.today()).readOnlyWarning).toBe(true);

    const answer = await choose(user, [ids.Read, ids.Swim, ids.Stretch]);

    expect(answer.status, JSON.stringify(answer.body)).toBe(200);
    expect(answer.body).toEqual(await user.today());
    expect(answer.body.readOnlyWarning).toBe(false);
    expect(await checkedIn(user)).toEqual({ working: ["Read", "Stretch", "Swim"], readOnly: ["Walk", "Water"] });
    const history = (await user.call("GET", "/api/history")).body.habits;
    expect(history.map((habit: { days: { date: string; done: boolean }[] }) =>
      habit.days.find((day) => day.date === MONDAY)!.done)).toEqual(Array(5).fill(true));

    // The choice stays made when the habits chosen are gone.
    for (const id of [ids.Read, ids.Swim]) {
      await archive(user, id);
      expect((await user.call("DELETE", `/api/habits/${id}`)).status).toBe(200);
    }
    expect(await checkedIn(user)).toEqual({ working: ["Stretch", "Walk", "Water"], readOnly: [] });
  });

  test("test_when_a_chosen_habit_is_archived_the_oldest_read_only_one_starts_to_work", async () => {
    const { user, ids } = await lapsedUser([...FIVE, "Cook"]);
    await choose(user, [ids.Water, ids.Swim, ids.Cook]);

    await archive(user, ids.Swim);

    expect(await checkedIn(user)).toEqual({ working: ["Cook", "Read", "Water"], readOnly: ["Stretch", "Walk"] });
    expect((await user.today()).readOnlyWarning).toBe(false);
  });

  test("test_once_made_the_choice_is_not_changed_by_another_and_the_same_one_is_taken_again", async () => {
    const { user, ids } = await lapsedUser();
    const chosen = [ids.Read, ids.Walk, ids.Stretch];
    expect((await choose(user, chosen)).status).toBe(200);

    expect(about(await choose(user, [ids.Read, ids.Walk, ids.Swim])))
      .toEqual([409, "you have chosen which habits keep working already"]);
    expect((await choose(user, [...chosen].reverse())).status).toBe(200);

    expect((await checkedIn(user)).working).toEqual(["Read", "Stretch", "Walk"]);
  });

  test("test_a_choice_that_is_not_three_active_habits_of_the_account_s_changes_nothing", async () => {
    const other = await paidUser({ habits: ["Yoga"] });
    const { user, ids } = await paidUser();
    await archive(user, ids.Read);
    await stripeReports("lapsed");
    const before = await user.today();

    const refused = [
      await choose(user, [ids.Walk, ids.Water]), await choose(user, [ids.Walk, ids.Water, ids.Swim, ids.Stretch]),
      await choose(user, [ids.Walk, ids.Walk, ids.Water]), await choose(user, "Walk"), await choose(user, [1, 2, 3]),
    ];
    const changed = [
      await choose(user, [ids.Walk, ids.Water, ids.Read]), await choose(user, [ids.Walk, ids.Water, other.ids.Yoga]),
      await choose(user, [ids.Walk, ids.Water, "not-an-id"]),
    ];

    expect(refused.map(({ status }) => status)).toEqual(Array(5).fill(400));
    expect(changed.map(about)).toEqual(Array(3).fill([409, "the list of habits has changed: reload it"]));
    expect(await user.today()).toEqual(before);
    expect((await choose(new Visitor("UTC"), [])).status).toBe(401);
  });

  test("test_with_no_habit_read_only_there_is_nothing_to_choose", async () => {
    const { user, ids } = await paidUser();

    expect(about(await choose(user, [ids.Water, ids.Swim, ids.Stretch])))
      .toEqual([409, "no habit is read-only, so there is nothing to choose"]);

    await stripeReports("lapsed");
    expect((await checkedIn(user)).working).toEqual(["Read", "Walk", "Water"]);
  });
});

describe("paying again", () => {
  test("test_every_habit_works_the_warning_goes_and_a_later_lapse_warns_anew", async () => {
    const { user, ids } = await lapsedUser();
    await choose(user, [ids.Water, ids.Swim, ids.Stretch]);

    await pay(user);

    expect(await checkedIn(user)).toEqual({ working: [...FIVE].sort(), readOnly: [] });
    expect((await user.today()).readOnlyWarning).toBe(false);

    await stripeReports("lapsed");
    expect((await user.today()).readOnlyWarning).toBe(true);
    expect((await checkedIn(user)).working).toEqual(["Read", "Walk", "Water"]);
  });

  test("test_no_warning_offers_to_pay_while_the_payment_is_being_confirmed", async () => {
    const { user } = await lapsedUser();
    await stripeWill({ accepts: true, sendsEvents: false });
    await user.open(await payOn(user, await openPaymentPage(user)));

    expect(await version(user)).toBe("confirming");
    expect((await user.today()).readOnlyWarning).toBe(false);
    expect((await checkedIn(user)).readOnly).toEqual(["Stretch", "Swim"]);

    await stripeWill({ accepts: true });
    expect((await checkedIn(user)).readOnly).toEqual([]);
  });

  test("test_a_user_whose_cancelled_subscription_is_over_can_pay_again_and_not_before", async () => {
    const { user } = await paidUser();
    await stripeReports("cancelled");
    expect((await startPayment(user)).status).toBe(409);

    await inApril(user, IN_A_MONTH);
    await stripeWill({ accepts: true });
    await pay(user);

    expect(await payment(user)).toEqual({ version: "full", fullUntil: null, stillCharged: false });
  });
});

describe("managing the payment", () => {
  const manage = (user: Visitor) => user.call("POST", "/api/payment/manage");

  test("test_a_paying_user_is_sent_to_stripe_s_page_and_cancels_there_for_the_end_of_the_period", async () => {
    const { user } = await paidUser();

    const started = await manage(user);

    expect(started.status, JSON.stringify(started.body)).toBe(201);
    const page = await user.call("GET", started.body.managePage);
    expect(page.body).toContain("<button>Cancel subscription</button>");
    expect(page.body).toContain(`href="${user.product}/settings"`);
    expect((await user.call("POST", started.body.managePage)).status).toBe(200);
    expect(await payment(user)).toEqual({ version: "full", fullUntil: "2026-04-05", stillCharged: false });
    expect((await checkedIn(user)).readOnly).toEqual([]);
  });

  test("test_after_paying_again_the_page_is_the_new_subscription_s", async () => {
    const { user } = await lapsedUser([]);
    await pay(user);

    await user.call("POST", (await manage(user)).body.managePage);

    expect((await payment(user)).fullUntil).toBe("2026-04-05");
  });

  test("test_without_the_full_version_or_a_sign_in_no_page_opens", async () => {
    const { user } = await lapsedUser([]);

    expect(about(await manage(user)))
      .toEqual([409, "you do not have the full version, so there is no payment to manage"]);
    expect((await manage(new Visitor())).status).toBe(401);
  });

  test("test_a_page_stripe_does_not_open_is_logged_with_its_message", async () => {
    const { user } = await paidUser({ habits: [] });
    await database.query("UPDATE subscriptions SET stripe_customer_id = 'cus_none' WHERE account_id = $1",
      [await accountIdIn(database, user)]);
    let answer: Answer;

    const lines = await loggedDuring(async () => (answer = await manage(user)));

    expect(about(answer!)).toEqual([503, "the page to manage your payment could not be opened"]);
    expect(lines).toEqual(["page to manage the payment not opened: the request to Stripe failed: "
      + "StripeInvalidRequestError, resource_missing: No such customer"]);
  });
});

describe("a user who cancels while stripe still tries the card for a renewal", () => {
  const manage = (user: Visitor) => user.call("POST", "/api/payment/manage");

  test("test_is_on_the_free_version_cannot_pay_twice_and_can_still_change_the_card", async () => {
    const { user, subscriptionId } = await paidUser();

    await cancelWhileRetried(database, user);

    expect(await payment(user)).toEqual({ version: "free", fullUntil: null, stillCharged: true });
    expect(await checkedIn(user)).toEqual({ working: ["Read", "Walk", "Water"], readOnly: ["Stretch", "Swim"] });
    expect(about(await startPayment(user))).toEqual([409, "your card is still being tried for the subscription you "
      + "cancelled, so paying again could charge you twice; you can change the card in Settings"]);
    const managed = await manage(user);
    expect(managed.status, JSON.stringify(managed.body)).toBe(201);

    await atStripe(subscriptionId, { status: "active", latest_invoice: invoiceFor("paid", IN_TWO_MONTHS) });
    const event = invoiceEvent("invoice.paid", subscriptionId);
    expect(await send(event, signed(event, { at: seconds(WHILE_RETRIED) }))).toBe(200);

    expect(await payment(user)).toEqual({ version: "full", fullUntil: "2026-05-05", stillCharged: false });
    expect((await checkedIn(user)).readOnly).toEqual([]);
  });

  test.each([
    { what: "stripe has stopped trying", stop: () => stripeReports("lapsed") },
    { what: "the cancellation has taken effect", stop: () => setClock(IN_TWO_MONTHS) },
  ])("test_can_pay_again_once $what", async ({ stop }) => {
    const { user } = await paidUser({ habits: [] });
    await cancelWhileRetried(database, user);
    await setClock("2026-04-15T12:00:00Z");
    await user.today();

    await stop();

    expect(await payment(user)).toEqual({ version: "free", fullUntil: null, stillCharged: false });
    expect((await manage(user)).status).toBe(409);
    await pay(user);
  });
});

describe("the log", () => {
  test("test_a_lapse_and_a_cancellation_have_one_line_each_however_often_they_are_reported", async () => {
    const cancelled = await paidUser({ habits: [] });
    const cancelledId = await accountIdIn(database, cancelled.user);
    expect(await loggedDuring(() => stripeReports("cancelled"))).toEqual([`subscription cancelled, account ${cancelledId}`]);
    expect(await loggedDuring(() =>
      send(subscriptionEvent("customer.subscription.updated", cancelled.subscriptionId)))).toEqual([]);

    const lapsed = await paidUser({ habits: [] });
    const lapsedId = await accountIdIn(database, lapsed.user);
    expect(await loggedDuring(() => stripeReports("lapsed"))).toEqual([`payment lapsed, account ${lapsedId}`]);
    expect(await loggedDuring(() =>
      send(subscriptionEvent("customer.subscription.deleted", lapsed.subscriptionId)))).toEqual([]);
  });

  test("test_an_ending_that_cannot_be_stored_is_logged_and_stored_when_sent_again", async () => {
    const { user, subscriptionId } = await paidUser({ habits: [] });
    const found = (await new Visitor().call("GET", `/api/test/stripe/v1/subscriptions/${subscriptionId}`)).body;
    const unknown = `sub_${randomUUID()}`;
    const event = subscriptionEvent("customer.subscription.deleted", unknown);

    expect(await loggedDuring(async () => expect(await send(event)).toBe(500))).toEqual([
      `payment event not stored, customer.subscription.deleted ${JSON.parse(event).id}: the request to Stripe failed: `
        + `StripeInvalidRequestError, resource_missing: No such subscription: '${unknown}'`]);

    await atStripe(unknown, { ...found, id: unknown, status: "canceled", cancellation_details: { reason: "payment_failed" } });
    expect(await send(event)).toBe(200);
    expect(await version(user)).toBe("free");
  });

  test("test_no_key_secret_email_or_name_is_in_the_log", () => {
    expect(readFileSync(inject("serverLog"), "utf8")).not.toMatch(/sk_test|stand-in|@|example\.com|Stretch/);
  });
});

import { instantFrom } from "../../../../lib/clock";
import { jsonObject, refuse } from "../../../../lib/http";
import { CLOSINGS, setStandIn } from "../../../../lib/stripe-stand-in";
import { testSwitchesAreOn } from "../../../../lib/test-switches";

// Stripe's stand-in, for local and test runs only (lib/stripe-stand-in.ts): sets what becomes of a payment. Without the
// test switches, as on the live product, it answers 404.
// PUT /api/test/stripe with { "accepts": true } makes every payment from now on accepted, until { "accepts": false }, as
// at the start. With "paidUntil": "2026-03-31T12:00:00Z" beside it, an instant with its offset, a payment accepted pays
// until then, and not for one period of its price, until the next PUT without it. With "sendsEvents": false beside it,
// events are held until the next PUT without it. With "closing": "refused" or "failed" beside it, a request to close an
// open payment page is refused, or fails as when Stripe is in trouble, until the next PUT without it. Answers 200 with
// { "accepts", "paidUntil", "sendsEvents", "closing" }, 400 for any other body.
export async function PUT(request: Request) {
  if (!testSwitchesAreOn()) return refuse(404, "not found");
  const { accepts, paidUntil: askedUntil = null, sendsEvents = true, closing: asked = "works" } =
    (await jsonObject(request)) ?? {};
  const paidUntil = askedUntil === null ? null : instantFrom(askedUntil);
  const closing = CLOSINGS.find((one) => one === asked);
  if (typeof accepts !== "boolean" || typeof sendsEvents !== "boolean" || !closing || paidUntil === undefined) {
    return refuse(400, 'the body must be { "accepts": <true or false> }, with or without "paidUntil": '
      + `<an instant with its offset>, "sendsEvents": <true or false> and "closing": one of ${CLOSINGS.join(", ")}`);
  }
  await setStandIn({ accepts, paidUntil, sendsEvents, closing });
  return Response.json({ accepts, paidUntil, sendsEvents, closing });
}

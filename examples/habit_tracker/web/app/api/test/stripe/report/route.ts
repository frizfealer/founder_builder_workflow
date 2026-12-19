import { jsonObject, refuse } from "../../../../../lib/http";
import { ENDINGS, endLastPaid } from "../../../../../lib/stripe-stand-in";
import { testSwitchesAreOn } from "../../../../../lib/test-switches";

// POST /api/test/stripe/report with { "subscription": "lapsed" } or { "subscription": "cancelled" }, for local and test
// runs only: Stripe's stand-in reports that of the subscription the last payment accepted started (endLastPaid in
// lib/stripe-stand-in.ts). Answers 200, once the product has had the event or, while events are not sent, once it is
// held, with { "subscription", "paidUntil": <the end of the period paid, in UTC> }; 400 for any other body; 409 when no
// payment was accepted yet. 404 without the test switches.
export async function POST(request: Request) {
  if (!testSwitchesAreOn()) return refuse(404, "not found");
  const asked = (await jsonObject(request))?.subscription;
  const ending = ENDINGS.find((one) => one === asked);
  if (!ending) return refuse(400, `the body must be { "subscription": one of ${ENDINGS.join(", ")} }`);
  const paidUntil = await endLastPaid(ending);
  if (!paidUntil) return refuse(409, "no payment was accepted yet");
  return Response.json({ subscription: ending, paidUntil });
}

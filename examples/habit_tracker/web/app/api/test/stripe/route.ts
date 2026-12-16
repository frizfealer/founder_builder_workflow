import { jsonObject, refuse } from "../../../../lib/http";
import { setStandIn } from "../../../../lib/stripe-stand-in";
import { testSwitchesAreOn } from "../../../../lib/test-switches";

// Stripe's stand-in, for local and test runs only (lib/stripe-stand-in.ts): sets what becomes of a payment. Without the
// test switches, as on the live product, it answers 404.
// PUT /api/test/stripe with { "accepts": true } makes every payment from now on accepted, until { "accepts": false }, as
// at the start. With "sendsEvents": false beside it, the events of accepted payments are held until the next PUT without
// it. Answers 200 with { "accepts", "sendsEvents" }, 400 for any other body.
export async function PUT(request: Request) {
  if (!testSwitchesAreOn()) return refuse(404, "not found");
  const { accepts, sendsEvents = true } = (await jsonObject(request)) ?? {};
  if (typeof accepts !== "boolean" || typeof sendsEvents !== "boolean") {
    return refuse(400, 'the body must be { "accepts": <true or false> }, with or without "sendsEvents": <true or false>');
  }
  await setStandIn({ accepts, sendsEvents });
  return Response.json({ accepts, sendsEvents });
}

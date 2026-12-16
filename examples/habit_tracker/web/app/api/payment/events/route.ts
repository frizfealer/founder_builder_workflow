import { refuse } from "../../../../lib/http";
import { takePaymentEvent } from "../../../../lib/payment";

// POST /api/payment/events: the address Stripe sends its events to (DEPLOY.md, step 9). No one is signed in here: the
// Stripe-Signature header shows who sent it. Answers 200 once there is nothing more to do with the event, 400 for a
// signature that is not valid, and 500 when the event could not be stored, which makes Stripe send it again later
// (https://docs.stripe.com/webhooks, "Automatic retries").
export async function POST(request: Request) {
  // The signature covers the body byte for byte, so it is read as text, not as JSON.
  switch (await takePaymentEvent(await request.text(), request.headers.get("stripe-signature"))) {
    case "taken":
      return Response.json({ received: true });
    case "refused":
      return refuse(400, "the signature is not valid");
    case "not stored":
      return refuse(500, "the event could not be stored");
  }
}

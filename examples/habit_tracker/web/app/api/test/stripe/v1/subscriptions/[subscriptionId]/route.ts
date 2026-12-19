import { jsonObject, refuse } from "../../../../../../../lib/http";
import { setSubscription, subscriptionNow } from "../../../../../../../lib/stripe-stand-in";
import { testSwitchesAreOn } from "../../../../../../../lib/test-switches";

// The stand-in for Stripe's GET /v1/subscriptions/{id}, and PUT, which Stripe does not have: a test's way to say what
// GET answers from then on, with a body in Stripe's form. 404 without the test switches.

type SubscriptionParams = { params: Promise<{ subscriptionId: string }> };

export async function GET(_request: Request, { params }: SubscriptionParams) {
  if (!testSwitchesAreOn()) return refuse(404, "not found");
  const { subscriptionId } = await params;
  const subscription = subscriptionNow(subscriptionId);
  if (!subscription) {
    const message = `No such subscription: '${subscriptionId}'`;
    return Response.json({ error: { type: "invalid_request_error", code: "resource_missing", message } }, { status: 404 });
  }
  return Response.json(subscription);
}

export async function PUT(request: Request, { params }: SubscriptionParams) {
  if (!testSwitchesAreOn()) return refuse(404, "not found");
  const subscription = await jsonObject(request);
  if (!subscription) return refuse(400, "the body must be a subscription in Stripe's form");
  setSubscription((await params).subscriptionId, subscription);
  return Response.json(subscription);
}

import { refuse } from "../../../../../../../../lib/http";
import { inStripesForm, pageOf } from "../../../../../../../../lib/stripe-stand-in";
import { testSwitchesAreOn } from "../../../../../../../../lib/test-switches";

// The stand-in for Stripe's GET /v1/checkout/sessions/{id}, which tells whether a payment page is open, complete or
// expired. 404 without the test switches.
export async function GET(_request: Request, { params }: { params: Promise<{ pageId: string }> }) {
  if (!testSwitchesAreOn()) return refuse(404, "not found");
  const page = pageOf((await params).pageId);
  if (!page) {
    return Response.json({ error: { type: "invalid_request_error", code: "resource_missing", message: "No such checkout.session" } }, { status: 404 });
  }
  return Response.json(inStripesForm(page));
}

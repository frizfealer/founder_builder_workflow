import { refuse } from "../../../../../../../lib/http";
import { openPortalPage, portalInStripesForm } from "../../../../../../../lib/stripe-stand-in";
import { testSwitchesAreOn } from "../../../../../../../lib/test-switches";

// The stand-in for Stripe's POST /v1/billing_portal/sessions, which opens the customer portal for one customer. 404
// without the test switches.
export async function POST(request: Request) {
  if (!testSwitchesAreOn()) return refuse(404, "not found");
  const page = openPortalPage(new URLSearchParams(await request.text()));
  if (!page) {
    return Response.json(
      { error: { type: "invalid_request_error", code: "resource_missing", message: "No such customer" } }, { status: 400 });
  }
  return Response.json(portalInStripesForm(page));
}

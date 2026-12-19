import { refuse } from "../../../../../../../lib/http";
import { inStripesForm, openPage } from "../../../../../../../lib/stripe-stand-in";
import { testSwitchesAreOn } from "../../../../../../../lib/test-switches";

// The stand-in for Stripe's POST /v1/checkout/sessions, which opens a payment page. 404 without the test switches.
export async function POST(request: Request) {
  if (!testSwitchesAreOn()) return refuse(404, "not found");
  const page = openPage(new URLSearchParams(await request.text()));
  if (!page) {
    return Response.json({ error: { type: "invalid_request_error", code: "resource_missing", message: "No such price" } }, { status: 400 });
  }
  return Response.json(inStripesForm(page));
}

import { refuse } from "../../../../../../../../../lib/http";
import { closePage, inStripesForm, pageOf } from "../../../../../../../../../lib/stripe-stand-in";
import { testSwitchesAreOn } from "../../../../../../../../../lib/test-switches";

// The stand-in for Stripe's POST /v1/checkout/sessions/{id}/expire, as closePaymentPage in lib/stripe.ts uses it. 404
// without the test switches.
export async function POST(_request: Request, { params }: { params: Promise<{ pageId: string }> }) {
  if (!testSwitchesAreOn()) return refuse(404, "not found");
  const page = pageOf((await params).pageId);
  if (!page) {
    return Response.json({ error: { type: "invalid_request_error", code: "resource_missing", message: "No such checkout.session" } }, { status: 404 });
  }
  switch (closePage(page)) {
    case "works":
      return Response.json(inStripesForm(page));
    case "refused":
      return Response.json({ error: { type: "invalid_request_error", message: "The session cannot be expired" } }, { status: 400 });
    case "failed":
      return Response.json({ error: { type: "api_error", message: "Something went wrong at Stripe" } }, { status: 500 });
  }
}

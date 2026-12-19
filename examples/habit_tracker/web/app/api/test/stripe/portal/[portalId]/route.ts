import { refuse } from "../../../../../../lib/http";
import { cancelOn, portalPageOf, type PortalPage } from "../../../../../../lib/stripe-stand-in";
import { testSwitchesAreOn } from "../../../../../../lib/test-switches";

// The stand-in for Stripe's customer portal, where the button "Manage payment" sends the browser (lib/stripe-stand-in.ts).
// GET shows a button "Cancel subscription", which POSTs to the same address: the subscription is then cancelled for the
// end of the period paid, and the page says so. 404 without the test switches.

type PortalParams = { params: Promise<{ portalId: string }> };

export async function GET(_request: Request, { params }: PortalParams) {
  return withPage(params, (page) => shown(page, '<form method="post"><button>Cancel subscription</button></form>'));
}

export async function POST(_request: Request, { params }: PortalParams) {
  return withPage(params, async (page) => {
    await cancelOn(page);
    return shown(page, "<p>Your subscription is cancelled.</p>");
  });
}

async function withPage(
  params: PortalParams["params"], act: (page: PortalPage) => Response | Promise<Response>,
): Promise<Response> {
  if (!testSwitchesAreOn()) return refuse(404, "not found");
  const page = portalPageOf((await params).portalId);
  return page ? act(page) : refuse(404, "no such page");
}

function shown({ backUrl }: PortalPage, content: string): Response {
  const html = `<!doctype html>
<html lang="en">
<meta name="viewport" content="width=device-width">
<title>Manage payment (stand-in for Stripe)</title>
<main>
  <h1>Manage payment</h1>
  <p>This page stands in for Stripe&#39;s customer portal.</p>
  ${content}
  <p><a href="${backUrl}">Back to the habit tracker</a></p>
</main>
</html>`;
  return new Response(html, { headers: { "content-type": "text/html; charset=utf-8" } });
}

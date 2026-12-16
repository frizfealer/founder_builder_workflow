import { refuse } from "../../../../../../lib/http";
import { pageOf, pay, type PaymentPage } from "../../../../../../lib/stripe-stand-in";
import { testSwitchesAreOn } from "../../../../../../lib/test-switches";

// The stand-in for Stripe's payment page, where the product sends the browser (lib/stripe-stand-in.ts). GET shows the
// price and a button "Pay", which POSTs to the same address: an accepted payment sends the browser back to the product,
// and a refused one shows the page again, saying so. A page that is paid or has expired has no button, and refuses a
// payment. 404 without the test switches.

type PageParams = { params: Promise<{ pageId: string }> };

export async function GET(_request: Request, { params }: PageParams) {
  return withPage(params, (page) => shown(page));
}

export async function POST(_request: Request, { params }: PageParams) {
  return withPage(params, async (page) => {
    if (!(await pay(page))) return shown(page, "The payment was refused.");
    return new Response(null, { status: 303, headers: { location: page.paidUrl } });
  });
}

async function withPage(
  params: PageParams["params"], act: (page: PaymentPage) => Response | Promise<Response>,
): Promise<Response> {
  if (!testSwitchesAreOn()) return refuse(404, "not found");
  const page = pageOf((await params).pageId);
  return page ? act(page) : refuse(404, "no such payment page");
}

const ACTION: Record<PaymentPage["status"], string> = {
  open: '<form method="post"><button>Pay</button></form>',
  complete: "<p>This payment page has been paid.</p>",
  expired: "<p>This payment page has expired.</p>",
};

function shown({ price, status, unpaidUrl }: PaymentPage, problem = ""): Response {
  const html = `<!doctype html>
<html lang="en">
<meta name="viewport" content="width=device-width">
<title>Payment page (stand-in for Stripe)</title>
<main>
  <h1>Payment page</h1>
  <p>This page stands in for Stripe&#39;s. No card is asked for and no money moves.</p>
  <p>Full version: <strong>${price.dollars} US dollars a ${price.period}</strong></p>
  <p role="alert">${problem}</p>
  ${ACTION[status]}
  <p><a href="${unpaidUrl}">Back to the habit tracker</a></p>
</main>
</html>`;
  return new Response(html, { headers: { "content-type": "text/html; charset=utf-8" } });
}

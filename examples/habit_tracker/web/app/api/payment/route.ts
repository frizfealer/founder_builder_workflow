import { withAccount } from "../../../lib/account";
import { accountStanding } from "../../../lib/account-version";
import { dayAt } from "../../../lib/days";
import { FULL_VERSION_PRICES } from "../../../lib/full-version";
import { jsonObject, refuse } from "../../../lib/http";
import { startPayment } from "../../../lib/payment";

// GET /api/payment answers { "version": "free" | "confirming" | "full", "fullUntil": "2026-03-31" or null, "stillCharged":
// true | false }: the version the account is on (lib/full-version.ts); the day, in its time zone, on which the full version
// ends once its subscription is cancelled; and AccountStanding's stillCharged (lib/account-version.ts). 401 with no one
// signed in.
export async function GET(request: Request) {
  return withAccount(request, "/api/payment", async (account) => {
    const { version, fullUntil, stillCharged } = await accountStanding(account.id);
    return Response.json({ version, fullUntil: fullUntil && dayAt(fullUntil, account.timeZone), stillCharged });
  });
}

// POST /api/payment with { "period": "month" } or { "period": "year" } opens a payment page for that price. Answers 201
// with { "paymentPage": <its address>, for the browser to go to }, and the page opened before it can no longer be paid;
// 400 for any other body; 409 when the account has the full version, its payment is being confirmed, or Stripe still tries
// the card for a subscription the user cancelled; 503 when no page could be opened, or the one before it not closed; 401
// with no one signed in.
export async function POST(request: Request) {
  return withAccount(request, "/api/payment", async (account) => {
    const asked = (await jsonObject(request))?.period;
    const price = FULL_VERSION_PRICES.find(({ period }) => period === asked);
    if (!price) return refuse(400, 'the body must be { "period": "month" } or { "period": "year" }');
    const started = await startPayment(account, price.period);
    if (started.ok) return Response.json({ paymentPage: started.paymentPage }, { status: 201 });
    switch (started.reason) {
      case "full":
        return refuse(409, "you have the full version already");
      case "confirming":
        return refuse(409, "your payment is being confirmed, so there is no need to pay again");
      case "still-charged":
        return refuse(409, "your card is still being tried for the subscription you cancelled, so paying again could "
          + "charge you twice; you can change the card in Settings");
      case "failed":
        return refuse(503, "the payment page could not be opened");
    }
  });
}

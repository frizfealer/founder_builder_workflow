import { withAccount } from "../../../../lib/account";
import { productAddress } from "../../../../lib/environment";
import { returnedFromPayment } from "../../../../lib/payment";

// GET /api/payment/return?subscription=<our id>: where the payment page sends the browser once the payment is made
// (startPayment in lib/payment.ts). It sends the browser on to the settings, whoever is signed in. It gives no full
// version: only Stripe's event does.
export async function GET(request: Request) {
  const toSettings = new Response(null, { status: 303, headers: { location: `${productAddress()}/settings` } });
  const answer = await withAccount(request, "/api/payment/return", async (account) => {
    await returnedFromPayment(account, new URL(request.url).searchParams.get("subscription") ?? "");
    return toSettings;
  });
  // With no one signed in, the settings show the sign-in screen.
  return answer.status === 401 ? toSettings : answer;
}

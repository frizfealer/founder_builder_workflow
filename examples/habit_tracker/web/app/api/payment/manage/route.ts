import { withAccount } from "../../../../lib/account";
import { refuse } from "../../../../lib/http";
import { startManaging } from "../../../../lib/payment";

// POST /api/payment/manage, with no body, opens Stripe's page on which the user cancels the subscription or changes their
// card (spec.md, "Build step 4", point 4). Answers 201 with { "managePage": <its address>, for the browser to go to }; 409
// when the account does not have the full version; 503 when the page could not be opened; 401 with no one signed in.
export async function POST(request: Request) {
  return withAccount(request, "/api/payment/manage", async (account) => {
    const started = await startManaging(account);
    if (started.ok) return Response.json({ managePage: started.managePage }, { status: 201 });
    switch (started.reason) {
      case "not-full":
        return refuse(409, "you do not have the full version, so there is no payment to manage");
      case "failed":
        return refuse(503, "the page to manage your payment could not be opened");
    }
  });
}

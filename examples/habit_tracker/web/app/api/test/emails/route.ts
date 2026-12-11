import { sentEmails } from "../../../../lib/email";
import { refuse } from "../../../../lib/http";
import { testSwitchesAreOn } from "../../../../lib/test-switches";

// The email service's stand-in, for local and test runs only (lib/email.ts). Without the test switches, as on the live
// product, it answers 404.
// GET /api/test/emails answers { "emails": [{ "to", "subject", "text" }, ...] }: every email the product sent since it
// started, oldest first.
export async function GET() {
  if (!testSwitchesAreOn()) return refuse(404, "not found");
  return Response.json({ emails: sentEmails() });
}

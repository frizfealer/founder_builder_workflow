import { accountGoogleConfirms } from "../../../../../lib/google";
import { refuse } from "../../../../../lib/http";
import { testSwitchesAreOn } from "../../../../../lib/test-switches";

// The stand-in for Google's sign-in page, where Better Auth sends the visitor's browser (lib/google.ts). It shows
// nothing: it sends the browser straight back to the product, with a code when a test has set an account for Google
// to confirm (app/api/test/google), and with Google's answer for a visitor who did not sign in otherwise. 404 without
// the test switches.
export async function GET(request: Request) {
  if (!testSwitchesAreOn()) return refuse(404, "not found");
  const asked = new URL(request.url).searchParams;
  const redirectUri = asked.get("redirect_uri");
  if (!redirectUri) return refuse(400, "redirect_uri is missing");
  const back = new URL(redirectUri);
  back.searchParams.set("state", asked.get("state") ?? "");
  if (accountGoogleConfirms()) back.searchParams.set("code", "stand-in-code");
  else back.searchParams.set("error", "access_denied");
  return Response.redirect(back, 302);
}

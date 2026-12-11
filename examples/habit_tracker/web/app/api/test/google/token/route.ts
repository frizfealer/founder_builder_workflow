import { accountGoogleConfirms } from "../../../../../lib/google";
import { refuse } from "../../../../../lib/http";
import { testSwitchesAreOn } from "../../../../../lib/test-switches";

// The stand-in for Google's token endpoint, which Better Auth's server calls after the sign-in page (lib/google.ts).
// It answers as Google does, with an ID token naming the account a test has set Google to confirm, its email address
// verified; the token is not signed, as Better Auth reads it from this direct answer without checking a signature.
// With no account set it refuses the code. 404 without the test switches.
export async function POST() {
  if (!testSwitchesAreOn()) return refuse(404, "not found");
  const account = accountGoogleConfirms();
  if (!account) return Response.json({ error: "invalid_grant" }, { status: 400 });
  const claims = {
    iss: "https://accounts.google.com",
    sub: `stand-in-${account.email.toLowerCase()}`,
    email: account.email,
    email_verified: true,
    name: account.name,
  };
  const part = (value: object) => Buffer.from(JSON.stringify(value)).toString("base64url");
  return Response.json({
    access_token: "stand-in-access-token",
    token_type: "Bearer",
    expires_in: 3600,
    scope: "openid email profile",
    id_token: `${part({ alg: "none", typ: "JWT" })}.${part(claims)}.`,
  });
}

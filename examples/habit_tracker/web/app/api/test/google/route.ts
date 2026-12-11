import { makeGoogleConfirm } from "../../../../lib/google";
import { jsonObject, refuse } from "../../../../lib/http";
import { testSwitchesAreOn } from "../../../../lib/test-switches";

// Google sign-in's stand-in, for local and test runs only (lib/google.ts): sets what Google answers. Without the test
// switches, as on the live product, it answers 404.
// PUT /api/test/google with { "account": { "email": "ana@example.com", "name": "Ana" } } makes Google confirm that
// account at each sign-in with Google from now on; { "account": null }, as at the start, makes it answer that the
// visitor did not sign in. Answers 200 with { "account" }, 400 for any other body.
export async function PUT(request: Request) {
  if (!testSwitchesAreOn()) return refuse(404, "not found");
  const account = (await jsonObject(request))?.account;
  if (account === null) {
    makeGoogleConfirm(null);
    return Response.json({ account: null });
  }
  const { email, name } = (typeof account === "object" && account !== undefined ? account : {}) as Record<string, unknown>;
  if (typeof email !== "string" || !email.includes("@") || typeof name !== "string") {
    return refuse(400, 'the body must be { "account": { "email": <an email address>, "name": <a name> } } or { "account": null }');
  }
  makeGoogleConfirm({ email, name });
  return Response.json({ account: { email, name } });
}

import { jsonObject, refuse } from "../../../../lib/http";
import { actForFixedUser, testSwitchesAreOn } from "../../../../lib/test-switches";

// Whether a request with no signed-in account acts for the tracer's fixed user, for local and test runs only; on from
// the start. Without the test switches, as on the live product, it answers 404, and no request acts for the fixed user.
// PUT /api/test/fixed-user with { "on": false } makes such a request answer 401, as live, until { "on": true }.
// Answers 200 with { "on" }, 400 for any other body.
export async function PUT(request: Request) {
  if (!testSwitchesAreOn()) return refuse(404, "not found");
  const body = await jsonObject(request);
  if (typeof body?.on !== "boolean") return refuse(400, 'the body must be { "on": true } or { "on": false }');
  actForFixedUser(body.on);
  return Response.json({ on: body.on });
}

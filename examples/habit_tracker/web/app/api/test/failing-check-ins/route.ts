import { jsonObject, refuse } from "../../../../lib/http";
import { failCheckIns, testSwitchesAreOn } from "../../../../lib/test-switches";

// The switch that makes check-ins fail to save, for local and test runs only (rule 12's "a check-in cannot be saved
// just now"). Without the test switches, as on the live product, it answers 404.
// PUT /api/test/failing-check-ins with { "on": true } makes every check-in answer 503 and store nothing until
// { "on": false }. Answers 200 with { "on" }, 400 for any other body.
export async function PUT(request: Request) {
  if (!testSwitchesAreOn()) return refuse(404, "not found");
  const body = await jsonObject(request);
  if (typeof body?.on !== "boolean") return refuse(400, 'the body must be { "on": true } or { "on": false }');
  failCheckIns(body.on);
  return Response.json({ on: body.on });
}

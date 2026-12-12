import { jsonObject, refuse } from "../../../../lib/http";
import { giveNewAccountsRead, testSwitchesAreOn } from "../../../../lib/test-switches";

// Whether a new account starts with the habit "Read", for local and test runs only; on from the start, until the step
// code of the earlier scenarios creates the habits it needs (task 237 removes this switch). Without the test switches,
// as on the live product, it answers 404, and a new account starts with no habit.
// PUT /api/test/read-for-new-accounts with { "on": false } makes every account made from then on start with no habit,
// until { "on": true }. Answers 200 with { "on" }, 400 for any other body.
export async function PUT(request: Request) {
  if (!testSwitchesAreOn()) return refuse(404, "not found");
  const body = await jsonObject(request);
  if (typeof body?.on !== "boolean") return refuse(400, 'the body must be { "on": true } or { "on": false }');
  giveNewAccountsRead(body.on);
  return Response.json({ on: body.on });
}

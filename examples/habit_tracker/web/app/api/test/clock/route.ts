import { instantFrom, moveClockTo, now } from "../../../../lib/clock";
import { jsonObject, refuse } from "../../../../lib/http";
import { testSwitchesAreOn } from "../../../../lib/test-switches";

// The movable clock, for local and test runs only (AD-5). Without the test switches, as on the live product, both
// answer 404.
// GET /api/test/clock answers { "now": <ISO 8601 instant> }.
// PUT /api/test/clock with { "now": "2026-03-02T23:30:00+09:00" } moves the clock to that instant, where it stays;
// the instant must name its offset or Z. Answers 200 with { "now" }, 400 for any other body.

export async function GET() {
  if (!testSwitchesAreOn()) return refuse(404, "not found");
  return Response.json({ now: now().toISOString() });
}

export async function PUT(request: Request) {
  if (!testSwitchesAreOn()) return refuse(404, "not found");
  const instant = instantFrom((await jsonObject(request))?.now);
  if (instant === undefined) {
    return refuse(400, 'the body must be { "now": <an ISO 8601 instant with its offset, such as "2026-03-02T23:30:00+09:00"> }');
  }
  moveClockTo(instant);
  return Response.json({ now: now().toISOString() });
}

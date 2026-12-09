import { resolveAccount } from "../../../../../../lib/account";
import { isDay } from "../../../../../../lib/days";
import { setDone, todayView } from "../../../../../../lib/habits";
import { jsonObject, refuse } from "../../../../../../lib/http";

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

// PUT /api/habits/{habitId}/days/{YYYY-MM-DD} with { "done": true | false }: marks the habit done or not done on that
// day, the day the page showed as today. Answers 200 with the TodayView after the change, 400 for a body without a
// boolean "done", 404 for a habit the account does not have, 422 for a day other than today.
export async function PUT(request: Request, { params }: { params: Promise<{ habitId: string; date: string }> }) {
  const { habitId, date } = await params;
  const body = await jsonObject(request);
  if (typeof body?.done !== "boolean") return refuse(400, 'the body must be { "done": true } or { "done": false }');
  if (!UUID.test(habitId)) return refuse(404, "no such habit");
  if (!isDay(date)) return refuse(404, "a day is written YYYY-MM-DD");
  const account = await resolveAccount(request);
  const change = await setDone(account, habitId, date, body.done);
  if (!change.ok) {
    return change.reason === "no-such-habit"
      ? refuse(404, "no such habit")
      : refuse(422, "only today can be changed");
  }
  return Response.json(await todayView(account));
}

import { withAccount } from "../../../../../../lib/account";
import { isDay } from "../../../../../../lib/days";
import { isHabitId, setDone, todayView } from "../../../../../../lib/habits";
import { jsonObject, refuse } from "../../../../../../lib/http";
import { checkInsFail } from "../../../../../../lib/test-switches";
import { refuseChange } from "../../../one-habit";

// PUT /api/habits/{habitId}/days/{YYYY-MM-DD} with { "done": true | false }: marks the habit done or not done on that
// day, any day from one year before today to today (spec.md, rule 4). With "forToday": true, as the list of today's
// habits sends a tap, the day must still be today. Answers 200 with the TodayView after the change, 400 for a body
// without a boolean "done" or with a "forToday" that is not a boolean, 401 with no one signed in, 404 for a habit the
// account does not have, 403 for a read-only habit (rule 7), 409 for an archived habit and, with "forToday", for a day that is no longer today, 422 for a
// day before one year before today or after today, and 503, storing nothing, while a test has made check-ins fail
// (app/api/test/failing-check-ins).
export async function PUT(request: Request, { params }: { params: Promise<{ habitId: string; date: string }> }) {
  return withAccount(request, "/api/habits/{habitId}/days/{date}", async (account) => {
    const { habitId, date } = await params;
    const body = await jsonObject(request);
    if (typeof body?.done !== "boolean" || !["boolean", "undefined"].includes(typeof body.forToday)) {
      return refuse(
        400, 'the body must be { "done": true } or { "done": false }, and "forToday", if given, true or false');
    }
    if (!isHabitId(habitId)) return refuseChange("no-such-habit");
    if (!isDay(date)) return refuse(404, "a day is written YYYY-MM-DD");
    if (checkInsFail()) return refuse(503, "the check-in cannot be saved just now");
    const change = await setDone(account, habitId, date, body.done, { forToday: body.forToday === true });
    if (!change.ok) {
      switch (change.reason) {
        case "no-such-habit":
        case "archived":
        case "read-only":
          return refuseChange(change.reason);
        case "no-longer-today":
          return refuse(409, "that day is no longer today");
        case "out-of-reach":
          return refuse(422, "only a day from one year before today to today can be changed");
      }
    }
    return Response.json(await todayView(account));
  });
}

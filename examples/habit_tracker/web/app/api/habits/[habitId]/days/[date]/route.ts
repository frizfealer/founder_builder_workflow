import { withAccount } from "../../../../../../lib/account";
import { isDay } from "../../../../../../lib/days";
import { askedDayFrom, changeDay, isHabitId, todayView } from "../../../../../../lib/habits";
import { jsonObject, refuse } from "../../../../../../lib/http";
import { checkInsFail } from "../../../../../../lib/test-switches";
import { refuseChange } from "../../../one-habit";

// PUT /api/habits/{habitId}/days/{YYYY-MM-DD} changes the habit's day, any day from one year before today to today
// (spec.md, rule 4), as changeDay says. A yes-or-no habit takes { "done": true | false }. A count takes { "addOne": true },
// which adds one to the total the server holds. A count and a measure take { "amount": 5.25, "was": 3 }: the day's new
// amount, 0 to clear the day, and the amount the user was shown for it, 0 for none; each is a number, or the text of one,
// so that the page sends what was typed. With "forToday": true, as the list of today's habits sends a tap, the day must
// still be today. Answers 200 with the TodayView after the change; 412, storing nothing, when the day holds another
// amount than "was", as when another tab has changed it since; 400 with why for a body that is none of these, one the
// habit's mode does not take, an amount not accepted, or a "forToday" that is not a boolean; 401 with no one signed in, 404 for a habit the
// account does not have, 403 for a read-only habit (rule 7), 409 for an archived habit and, with "forToday", for a day that is no longer today, 422 for a
// day before one year before today or after today, and 503, storing nothing, while a test has made check-ins fail
// (app/api/test/failing-check-ins).
export async function PUT(request: Request, { params }: { params: Promise<{ habitId: string; date: string }> }) {
  return withAccount(request, "/api/habits/{habitId}/days/{date}", async (account) => {
    const { habitId, date } = await params;
    const body = await jsonObject(request);
    const asked = askedDayFrom(body);
    if ("refused" in asked) return refuse(400, asked.refused);
    if (!["boolean", "undefined"].includes(typeof body?.forToday)) {
      return refuse(400, '"forToday", if given, is true or false');
    }
    if (!isHabitId(habitId)) return refuseChange("no-such-habit");
    if (!isDay(date)) return refuse(404, "a day is written YYYY-MM-DD");
    if (checkInsFail()) return refuse(503, "the check-in cannot be saved just now");
    const change = await changeDay(account, habitId, date, asked, { forToday: body?.forToday === true });
    if (!change.ok) {
      switch (change.reason) {
        case "no-such-habit":
        case "archived":
        case "read-only":
          return refuseChange(change.reason);
        case "not-accepted":
          return refuse(400, change.refused);
        case "amount-changed":
          return refuse(412, "the day's amount has changed since it was shown");
        case "no-longer-today":
          return refuse(409, "that day is no longer today");
        case "out-of-reach":
          return refuse(422, "only a day from one year before today to today can be changed");
      }
    }
    return Response.json(await todayView(account));
  });
}

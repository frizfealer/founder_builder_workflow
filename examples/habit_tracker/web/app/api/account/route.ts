import { isTimeZone, setTimeZone, withAccount } from "../../../lib/account";
import { todayView } from "../../../lib/habits";
import { jsonObject, refuse } from "../../../lib/http";

// PUT /api/account with { "timeZone": "Asia/Tokyo" }: changes the account's time zone (decisions.md, rule 1).
// Answers 200 with the TodayView in the new time zone, 400 for a name that is not a time zone, 401 with no one signed in.
export async function PUT(request: Request) {
  return withAccount(request, "/api/account", async (account) => {
    const body = await jsonObject(request);
    const timeZone = body?.timeZone;
    if (typeof timeZone !== "string" || !isTimeZone(timeZone)) {
      return refuse(400, 'the body must be { "timeZone": <an IANA time zone, such as "America/New_York"> }');
    }
    return Response.json(await todayView(await setTimeZone(account, timeZone)));
  });
}

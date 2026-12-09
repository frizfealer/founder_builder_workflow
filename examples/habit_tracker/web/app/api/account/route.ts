import { isTimeZone, resolveAccount, setTimeZone } from "../../../lib/account";
import { todayView } from "../../../lib/habits";
import { jsonObject, refuse } from "../../../lib/http";

// PUT /api/account with { "timeZone": "Asia/Tokyo" }: changes the account's time zone (decisions.md, rule 1).
// Answers 200 with the TodayView in the new time zone, 400 for a name that is not a time zone.
export async function PUT(request: Request) {
  const body = await jsonObject(request);
  const timeZone = body?.timeZone;
  if (typeof timeZone !== "string" || !isTimeZone(timeZone)) {
    return refuse(400, 'the body must be { "timeZone": <an IANA time zone, such as "America/New_York"> }');
  }
  const account = await setTimeZone(await resolveAccount(request), timeZone);
  return Response.json(await todayView(account));
}

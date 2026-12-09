import { resolveAccount } from "../../../lib/account";
import { todayView } from "../../../lib/habits";

// GET /api/today: the account's today and its habits with their last days (TodayView).
export async function GET(request: Request) {
  return Response.json(await todayView(await resolveAccount(request)));
}

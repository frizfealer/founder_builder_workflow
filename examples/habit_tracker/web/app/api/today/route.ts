import { withAccount } from "../../../lib/account";
import { todayView } from "../../../lib/habits";

// GET /api/today: the account's TodayView. 401 with no one signed in.
export async function GET(request: Request) {
  return withAccount(request, "/api/today", async (account) => Response.json(await todayView(account)));
}

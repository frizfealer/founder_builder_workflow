import { withAccount } from "../../../lib/account";
import { todayView, todayViewIn } from "../../../lib/habits";
import { refuse } from "../../../lib/http";

// GET /api/today: the account's TodayView. GET /api/today?category=study: the same, with only the habits in that
// category, named in any case (use case 13); 404 for a category the account does not have. 401 with no one signed in.
export async function GET(request: Request) {
  return withAccount(request, "/api/today", async (account) => {
    const category = new URL(request.url).searchParams.get("category");
    if (category === null) return Response.json(await todayView(account));
    const view = await todayViewIn(account, category);
    return view ? Response.json(view) : refuse(404, "no such category");
  });
}

import { withAccount } from "../../../lib/account";
import { isDay } from "../../../lib/days";
import { historyView } from "../../../lib/habits";
import { refuse } from "../../../lib/http";

// GET /api/history, or GET /api/history?end=YYYY-MM-DD: the page of the history view ending today, or ending on `end`
// (HistoryView; spec.md, rule 4). Answers 400 for an `end` that is not a day written YYYY-MM-DD, and 401 with no one
// signed in.
export async function GET(request: Request) {
  return withAccount(request, "/api/history", async (account) => {
    const end = new URL(request.url).searchParams.get("end");
    if (end !== null && !isDay(end)) return refuse(400, "end is a day written YYYY-MM-DD");
    return Response.json(await historyView(account, end ?? undefined));
  });
}

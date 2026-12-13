import { withAccount } from "../../../../lib/account";
import { reorderHabits, todayView } from "../../../../lib/habits";
import { jsonObject, refuse } from "../../../../lib/http";

// PUT /api/habits/order with { "habitIds": ["<id>", ...] }: puts the list of today's habits in that order, kept on the
// server (use case 6). The ids are those of every habit in the list, archived habits not included, each once. Answers
// 200 with the TodayView after the change; 400 for a body without a list of strings; 409, changing nothing, when the ids
// are not each habit of the list once, as from a page that is behind; 401 with no one signed in.
export async function PUT(request: Request) {
  return withAccount(request, "/api/habits/order", async (account) => {
    const habitIds = (await jsonObject(request))?.habitIds;
    if (!Array.isArray(habitIds) || !habitIds.every((id) => typeof id === "string")) {
      return refuse(400, 'the body must be { "habitIds": ["<id>", ...] }');
    }
    const change = await reorderHabits(account, habitIds);
    if (!change.ok) return refuse(409, "the list of habits has changed: reload it");
    return Response.json(await todayView(account));
  });
}

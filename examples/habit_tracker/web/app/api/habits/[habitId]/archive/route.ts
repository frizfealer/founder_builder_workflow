import { setArchived, todayView } from "../../../../../lib/habits";
import { refuseChange, withHabit, type HabitParams } from "../../one-habit";

// POST /api/habits/{habitId}/archive: archives a habit, as setArchived says (use case 6). Archiving an archived habit
// changes nothing. Answers 200 with the TodayView after the change, 404 for a habit the account does not have, 401 with
// no one signed in.
export async function POST(request: Request, context: HabitParams) {
  return withHabit(request, "/api/habits/{habitId}/archive", context, async (account, habitId) => {
    const change = await setArchived(account, habitId, true);
    if (!change.ok) return refuseChange(change.reason);
    return Response.json(await todayView(account));
  });
}

import { archivedView, restoreHabit } from "../../../../../lib/habits";
import { refuseChange, withHabit, type HabitParams } from "../../one-habit";

// POST /api/habits/{habitId}/restore: restores an archived habit, as restoreHabit says (use case 6; spec.md, "Build step
// 3, slice 4", point 3). Answers 200 with the ArchivedView after the change; 402, restoring nothing, when the free limit
// is reached (rule 8), and 409 instead of 402 while the user's payment is being confirmed; 404 for a habit the account
// does not have, or no longer has; 401 with no one signed in.
export async function POST(request: Request, context: HabitParams) {
  return withHabit(request, "/api/habits/{habitId}/restore", context, async (account, habitId) => {
    const change = await restoreHabit(account, habitId);
    if (!change.ok) return refuseChange(change.reason);
    return Response.json(await archivedView(account));
  });
}

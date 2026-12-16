import { archivedView, restoreHabit } from "../../../../../lib/habits";
import { refuseChange, withHabit, type HabitParams } from "../../one-habit";

// POST /api/habits/{habitId}/restore: restores an archived habit, as restoreHabit says (use case 6; spec.md, "Build step
// 3, slice 4", point 3). Restoring a habit that is not archived changes nothing. Answers 200 with the ArchivedView after
// the change; 402, restoring nothing, when the account has as many active habits as the free version allows (rule 8);
// 404 for a habit the account does not have, or no longer has; 401 with no one signed in.
export async function POST(request: Request, context: HabitParams) {
  return withHabit(request, "/api/habits/{habitId}/restore", context, async (account, habitId) => {
    const change = await restoreHabit(account, habitId);
    if (!change.ok) return refuseChange(change.reason);
    return Response.json(await archivedView(account));
  });
}

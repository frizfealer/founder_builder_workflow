import { archivedView, setArchived } from "../../../../../lib/habits";
import { refuseChange, withHabit, type HabitParams } from "../../one-habit";

// POST /api/habits/{habitId}/restore: restores an archived habit to the list of today's habits and the history view,
// with every day it had, in the place it had in the list (use case 6; spec.md, "Build step 3, slice 4", point 3).
// Restoring a habit that is not archived changes nothing. Answers 200 with the ArchivedView after the change, 404 for a
// habit the account does not have, or no longer has, 401 with no one signed in.
export async function POST(request: Request, context: HabitParams) {
  return withHabit(request, "/api/habits/{habitId}/restore", context, async (account, habitId) => {
    const change = await setArchived(account, habitId, false);
    if (!change.ok) return refuseChange(change.reason);
    return Response.json(await archivedView(account));
  });
}

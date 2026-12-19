import { archivedView, deleteHabit, editFrom, editHabit, todayView } from "../../../../lib/habits";
import { jsonObject, refuse } from "../../../../lib/http";
import { refuseChange, withHabit, type HabitParams } from "../one-habit";

// PUT /api/habits/{habitId} with { "name": "Read a book", "colour": "blue", "icon": "book" }: edits a habit's name,
// colour and icon, by the rules of POST /api/habits (use case 6); and, with "tracking", its daily goal, its unit and its
// "on tap" setting, given whole with the mode the habit has, which cannot change (rule 5c). Left out, how the habit is
// tracked stays as it is. Answers 200 with the TodayView after the change; 400 with why, changing nothing, for a name, a
// colour, an icon or a tracking refused, another mode, or a body naming anything else (editFrom); 404 for a habit the
// account does not have; 403 for a read-only habit (rule 7); 409 for an archived habit; 401 with no one signed in.
export async function PUT(request: Request, context: HabitParams) {
  return withHabit(request, "/api/habits/{habitId}", context, async (account, habitId) => {
    const choices = editFrom(await jsonObject(request));
    if ("refused" in choices) return refuse(400, choices.refused);
    const change = await editHabit(account, habitId, choices);
    if (!change.ok) {
      return change.reason === "not-accepted" ? refuse(400, change.refused) : refuseChange(change.reason);
    }
    return Response.json(await todayView(account));
  });
}

// DELETE /api/habits/{habitId}: deletes an archived habit with all its days, with no undo (rule 14). The page asks the
// user to confirm first. Answers 200 with the ArchivedView after the change; 409 for a habit that is not archived,
// whatever the request holds; 404 for a habit the account does not have, or no longer has; 401 with no one signed in.
export async function DELETE(request: Request, context: HabitParams) {
  return withHabit(request, "/api/habits/{habitId}", context, async (account, habitId) => {
    const change = await deleteHabit(account, habitId);
    if (!change.ok) return refuseChange(change.reason);
    return Response.json(await archivedView(account));
  });
}

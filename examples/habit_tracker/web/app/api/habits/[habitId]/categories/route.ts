import { categoryNamesFrom, setCategories, todayView } from "../../../../../lib/habits";
import { jsonObject, refuse } from "../../../../../lib/http";
import { refuseChange, withHabit, type HabitParams } from "../../one-habit";

// PUT /api/habits/{habitId}/categories with { "categories": ["study", "Languages"] }: puts the habit in exactly those
// categories, by their names in any case, and takes it out of any other; [] takes it out of all (use case 13). Kept
// apart from PUT /api/habits/{habitId}, which changes a habit's name, colour and icon only. Answers 200 with the
// TodayView after the change; 400 with why for a body without a list of names or for a category the account does not
// have; 404 for a habit the account does not have; 403 for a read-only habit (rule 7); 409 for an
// archived habit; 401 with no one signed in.
export async function PUT(request: Request, context: HabitParams) {
  return withHabit(request, "/api/habits/{habitId}/categories", context, async (account, habitId) => {
    const names = categoryNamesFrom((await jsonObject(request))?.categories);
    if ("refused" in names) return refuse(400, names.refused);
    const change = await setCategories(account, habitId, names);
    if (!change.ok) return change.reason === "no-such-category" ? refuse(400, change.refused) : refuseChange(change.reason);
    return Response.json(await todayView(account));
  });
}

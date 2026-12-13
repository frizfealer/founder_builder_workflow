import { withAccount } from "../../../lib/account";
import { createHabit, habitChoicesFrom, todayView } from "../../../lib/habits";
import { jsonObject, refuse } from "../../../lib/http";

// POST /api/habits with { "name": "Read", "colour": "green", "icon": "book" }: creates a habit, first in the list of
// today's habits (use case 1). The colour is one of lib/habit-looks.ts's COLOURS; the icon is the name of one of its
// DRAWN_ICONS, or one emoji. Answers 201 with the TodayView after the change, 400 with why for a missing name, a name
// longer than lib/habits.ts allows, or a colour or an icon not offered, and 401 with no one signed in.
export async function POST(request: Request) {
  return withAccount(request, "/api/habits", async (account) => {
    const habit = habitChoicesFrom(await jsonObject(request));
    if ("refused" in habit) return refuse(400, habit.refused);
    await createHabit(account, habit);
    return Response.json(await todayView(account), { status: 201 });
  });
}

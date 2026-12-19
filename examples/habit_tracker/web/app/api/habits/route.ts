import { withAccount } from "../../../lib/account";
import { createHabit, newHabitFrom, todayView } from "../../../lib/habits";
import { jsonObject, refuse } from "../../../lib/http";
import { refuseChange } from "./one-habit";

// POST /api/habits with { "name": "Read", "colour": "green", "icon": "book", "categories": ["study", "Languages"] }:
// creates a habit, first in the list of today's habits (use case 1), in the categories named, by their names in any
// case; "categories" may be left out. "tracking" says how it is tracked (rules 5b to 5d), as trackingFrom in
// lib/tracking.ts takes it: { "mode": "yes-or-no" }, as when it is left out, { "mode": "count", "goal": 8, "onTap":
// "add-one" }, or { "mode": "measure", "goal": 10, "unit": "km" }. The colour is one of lib/habit-looks.ts's COLOURS; the icon is the name of one of
// its DRAWN_ICONS, or one emoji. Answers 201 with the TodayView after the change, 400 with why, creating nothing, for a
// missing name, a name longer than lib/habits.ts allows, a colour or an icon not offered, a tracking not taken, a "categories" that is not a
// list of names, or a category the account does not have, 402, creating nothing, when the free limit is reached (rule 8),
// 409 instead of 402 while the user's payment is being confirmed, and 401 with no one signed in.
export async function POST(request: Request) {
  return withAccount(request, "/api/habits", async (account) => {
    const habit = newHabitFrom(await jsonObject(request));
    if ("refused" in habit) return refuse(400, habit.refused);
    const created = await createHabit(account, habit);
    if (!created.ok) return created.reason === "no-such-category" ? refuse(400, created.refused) : refuseChange(created.reason);
    return Response.json(await todayView(account), { status: 201 });
  });
}

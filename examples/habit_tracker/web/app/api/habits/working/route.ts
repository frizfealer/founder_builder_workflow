import { withAccount } from "../../../../lib/account";
import { chooseWorkingHabits, todayView, workingChoiceFrom } from "../../../../lib/habits";
import { jsonObject, refuse } from "../../../../lib/http";

const REFUSALS = {
  "list-changed": "the list of habits has changed: reload it",
  "all-work": "no habit is read-only, so there is nothing to choose",
  "already-chosen": "you have chosen which habits keep working already",
};

// PUT /api/habits/working with { "chosen": ["<id>", "<id>", "<id>"] }: of an account that has read-only habits, the active
// habits chosen keep working and the others are read-only, by the rule of chooseWorkingHabits (rule 7). Nothing is
// archived. Answers 200 with the TodayView after the change; 400 with why for a body workingChoiceFrom refuses; 409,
// changing nothing, with why when chooseWorkingHabits refuses the choice; 401 with no one signed in.
export async function PUT(request: Request) {
  return withAccount(request, "/api/habits/working", async (account) => {
    const chosen = workingChoiceFrom(await jsonObject(request));
    if ("refused" in chosen) return refuse(400, chosen.refused);
    const change = await chooseWorkingHabits(account, chosen);
    if (!change.ok) return refuse(409, REFUSALS[change.reason]);
    return Response.json(await todayView(account));
  });
}

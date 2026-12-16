import { withAccount } from "../../../../lib/account";
import { activeChoiceFrom, archivedView, chooseActiveHabits } from "../../../../lib/habits";
import { jsonObject, refuse } from "../../../../lib/http";

// PUT /api/habits/active with { "chosen": ["<id>", "<id>", "<id>"], "others": ["<id>", ...] }: makes the habits chosen
// active and archives the others, all or nothing, by the rule of chooseActiveHabits (rule 8). Answers 200 with the
// ArchivedView after the change; 400 with why for a body activeChoiceFrom refuses; 409, changing nothing, when the two
// lists do not name every active habit, or name one the account does not have; 401 with no one signed in.
export async function PUT(request: Request) {
  return withAccount(request, "/api/habits/active", async (account) => {
    const choice = activeChoiceFrom(await jsonObject(request));
    if ("refused" in choice) return refuse(400, choice.refused);
    const change = await chooseActiveHabits(account, choice);
    if (!change.ok) return refuse(409, "the list of habits has changed: reload it");
    return Response.json(await archivedView(account));
  });
}

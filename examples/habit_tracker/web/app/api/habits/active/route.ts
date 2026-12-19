import { withAccount } from "../../../../lib/account";
import { FREE_ACTIVE_HABITS } from "../../../../lib/full-version";
import { activeChoiceFrom, archivedView, chooseActiveHabits } from "../../../../lib/habits";
import { jsonObject, refuse } from "../../../../lib/http";

// PUT /api/habits/active with { "chosen": ["<id>", "<id>", "<id>"], "others": ["<id>", ...] }: makes the habits chosen
// active and archives the others, all or nothing, by the rule of chooseActiveHabits (rule 8). Answers 200 with the
// ArchivedView after the change; 400 with why for a body activeChoiceFrom refuses; 409, changing nothing, when
// chooseActiveHabits refuses them; 401 with no one signed in.
export async function PUT(request: Request) {
  return withAccount(request, "/api/habits/active", async (account) => {
    const choice = activeChoiceFrom(await jsonObject(request));
    if ("refused" in choice) return refuse(400, choice.refused);
    const change = await chooseActiveHabits(account, choice);
    if (!change.ok) {
      return refuse(409, change.reason === "list-changed"
        ? "the list of habits has changed: reload it"
        : `more than ${FREE_ACTIVE_HABITS} habits are active: choose which of them keep working`);
    }
    return Response.json(await archivedView(account));
  });
}

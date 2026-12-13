import { withAccount } from "../../../../lib/account";
import { archivedView } from "../../../../lib/habits";

// GET /api/habits/archived: the account's ArchivedView, its archived habits in the order they had in the list of
// today's habits (use case 6). 401 with no one signed in.
export async function GET(request: Request) {
  return withAccount(request, "/api/habits/archived", async (account) => Response.json(await archivedView(account)));
}

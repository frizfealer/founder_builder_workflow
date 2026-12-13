import { withAccount } from "../../../../lib/account";
import { archivedView } from "../../../../lib/habits";

// GET /api/habits/archived: the account's ArchivedView (use case 6). 401 with no one signed in.
export async function GET(request: Request) {
  return withAccount(request, "/api/habits/archived", async (account) => Response.json(await archivedView(account)));
}

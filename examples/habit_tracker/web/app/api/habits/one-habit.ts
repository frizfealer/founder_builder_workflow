import { withAccount, type Account } from "../../../lib/account";
import { FREE_ACTIVE_HABITS } from "../../../lib/full-version";
import { isHabitId, type HabitRefusal } from "../../../lib/habits";
import { refuse } from "../../../lib/http";

// What the endpoints under /api/habits/{habitId} share: the account and the habit a request names, and how a change the
// Habit rules refused is answered, the creation of a habit included.

export type HabitParams = { params: Promise<{ habitId: string }> };

/**
 * Runs `act` for the request's account and the habit its path names, as withAccount does; a path whose id cannot be a
 * habit's answers 404.
 */
export function withHabit(
  request: Request,
  route: string,
  { params }: HabitParams,
  act: (account: Account, habitId: string) => Promise<Response>,
): Promise<Response> {
  return withAccount(request, route, async (account) => {
    const { habitId } = await params;
    if (!isHabitId(habitId)) return refuseChange("no-such-habit");
    return act(account, habitId);
  });
}

export function refuseChange(reason: HabitRefusal): Response {
  switch (reason) {
    case "no-such-habit":
      return refuse(404, "no such habit");
    case "archived":
      return refuse(409, "the habit is archived: restore it first");
    case "not-archived":
      return refuse(409, "only an archived habit can be deleted");
    case "read-only":
      return refuse(403, "the habit is read-only on the free version");
    case "free-limit":
      return refuse(402, `the free version allows ${FREE_ACTIVE_HABITS} active habits`);
    case "payment-confirming":
      return refuse(409, "your payment is being confirmed, so try again in a moment");
  }
}

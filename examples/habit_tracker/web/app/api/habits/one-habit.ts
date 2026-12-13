import { withAccount, type Account } from "../../../lib/account";
import { isHabitId, type HabitRefusal } from "../../../lib/habits";
import { refuse } from "../../../lib/http";

// What the endpoints under /api/habits/{habitId} share: the account and the habit a request names, and how a change the
// Habit rules refused is answered.

export type HabitParams = { params: Promise<{ habitId: string }> };

/**
 * Runs `act` for the request's account and the habit its path names, as withAccount does; a path whose id cannot be a
 * habit's answers 404. `route` is the endpoint's path pattern, as withAccount logs it.
 */
export function withHabit(
  request: Request,
  route: string,
  { params }: HabitParams,
  act: (account: Account, habitId: string) => Promise<Response>,
): Promise<Response> {
  return withAccount(request, route, async (account) => {
    const { habitId } = await params;
    if (!isHabitId(habitId)) return refuse(404, "no such habit");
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
  }
}

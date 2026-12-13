/**
 * The request header in which the page sends the browser's IANA time zone. A new account takes its time zone from the
 * first request after sign-up (spec.md, rule 1; lib/account.ts).
 */
export const BROWSER_TIME_ZONE = "Time-Zone";

export function refuse(status: number, error: string): Response {
  return Response.json({ error }, { status });
}

export async function jsonObject(request: Request): Promise<Record<string, unknown> | undefined> {
  try {
    const body: unknown = await request.json();
    return typeof body === "object" && body !== null && !Array.isArray(body)
      ? (body as Record<string, unknown>)
      : undefined;
  } catch {
    return undefined;
  }
}

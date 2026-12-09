// What every endpoint of the HTTP API (AD-2) answers when a request is refused: a status and { error }.

export function refuse(status: number, error: string): Response {
  return Response.json({ error }, { status });
}

/** The request's JSON body as an object, or undefined when it is not a JSON object. */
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

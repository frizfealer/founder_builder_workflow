import { db } from "../../../lib/db";

// 200 once the server answers and reaches its database; 503 while it cannot reach it.
export async function GET() {
  try {
    await db().query("SELECT 1");
  } catch (error) {
    console.error("health check: the database cannot be reached", error);
    return Response.json({ ok: false, error: "the database cannot be reached" }, { status: 503 });
  }
  return Response.json({ ok: true });
}

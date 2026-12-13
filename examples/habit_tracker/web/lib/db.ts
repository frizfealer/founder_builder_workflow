import { Pool, type PoolClient } from "pg";

// The Store (architecture notes, AD-4): one pool for the server process, made at the first query, so that a build,
// which loads this module with no DATABASE_URL, needs no database. Kept on globalThis because Next.js may load this
// module once per route.
const shared = globalThis as typeof globalThis & { habitTrackerPool?: Pool };

export function db(): Pool {
  if (!shared.habitTrackerPool) {
    const connectionString = process.env.DATABASE_URL;
    if (!connectionString) throw new Error("DATABASE_URL is not set: the server cannot reach its database");
    shared.habitTrackerPool = new Pool({ connectionString });
  }
  return shared.habitTrackerPool;
}

/** Runs `work` in one transaction on a connection of its own: committed once it returns, rolled back if it throws. */
export async function transaction<T>(work: (client: PoolClient) => Promise<T>): Promise<T> {
  const client = await db().connect();
  try {
    await client.query("BEGIN");
    const result = await work(client);
    await client.query("COMMIT");
    return result;
  } catch (error) {
    await client.query("ROLLBACK");
    throw error;
  } finally {
    client.release();
  }
}

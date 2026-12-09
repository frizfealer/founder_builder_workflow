import { Pool } from "pg";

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

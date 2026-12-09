// A fresh, empty Postgres database on a server of its own, thrown away when stopped (architecture notes, AD-4).
//
//     const database = await startFreshDatabase();   // { url, stop }
//     ...                                             // connect by database.url
//     await database.stop();                          // stops the server and deletes its folder
//
// The server is made in a new folder under /tmp from the Postgres binaries on PATH (initdb, pg_ctl), as the café's
// throwaway_store.py makes its own. It listens on no TCP port, only on a Unix socket in that folder, so it shares
// nothing with another Postgres on the machine, such as one on port 5432. /tmp, not the system's temp folder: a Unix
// socket's path must fit in 103 bytes on macOS. Starting takes about 2 seconds. It throws, naming the binary, when
// initdb or pg_ctl is not on PATH; it does not run as root, which both refuse.
//
// AD-4 names Postgres in Docker. This uses the installed binaries instead, the café's way, since task 210's builder
// found no Docker daemon running and may not start one; the database is the same engine either way, but its major
// version is whichever is on PATH. It must be 13 or later, for gen_random_uuid() in the migration. The live database
// is 18 (render.yaml); the tests last passed on 14.18.
import { spawnSync } from "node:child_process";
import { appendFileSync, mkdtempSync, rmSync } from "node:fs";
import { join } from "node:path";
import pg from "pg";

const DATABASE = "habit_tracker";
const USER = "postgres";

function run(binary, args) {
  const result = spawnSync(binary, args, { encoding: "utf8" });
  if (result.error?.code === "ENOENT") {
    throw new Error(`${binary} is not on PATH: install Postgres (for example \`brew install postgresql@18\`)`);
  }
  if (result.status !== 0) {
    throw new Error(`${binary} ${args.join(" ")} exited ${result.status}:\n${result.stdout}${result.stderr}`);
  }
}

export async function startFreshDatabase() {
  const folder = mkdtempSync("/tmp/habit-pg-");
  const data = join(folder, "data");
  const pgCtl = (...args) => run("pg_ctl", ["--pgdata", data, "--log", join(folder, "server.log"), "--wait", ...args]);
  try {
    run("initdb", ["--pgdata", data, "--username", USER, "--auth", "trust", "--encoding", "UTF8", "--no-sync"]);
    // fsync off: the server holds nothing that must survive a crash of the machine
    appendFileSync(join(data, "postgresql.conf"),
      `\nlisten_addresses = ''\nunix_socket_directories = '${folder}'\nfsync = off\n`);
    pgCtl("start");
  } catch (error) {
    rmSync(folder, { recursive: true, force: true });
    throw error;
  }
  const stop = async () => {
    try {
      pgCtl("--mode", "immediate", "stop");
    } finally {
      rmSync(folder, { recursive: true, force: true });
    }
  };
  try {
    const admin = new pg.Client({ host: folder, user: USER, database: "postgres" });
    await admin.connect();
    try {
      await admin.query(`CREATE DATABASE ${DATABASE}`);
    } finally {
      await admin.end();
    }
  } catch (error) {
    await stop();
    throw error;
  }
  return { url: `postgresql://${USER}@/${DATABASE}?host=${folder}`, stop };
}

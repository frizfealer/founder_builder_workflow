// The product started locally, as `npm run start:local` and the tests start it: a fresh database (AD-4), the tables
// made by the same migration command Render runs before each deploy, a production build, and the server on the given
// port with the movable clock on (AD-5), which a local or test run has and the live product never has.
//
//     const product = await startProduct({ port: 3000 });   // { baseUrl, databaseUrl, stop }
//     await product.stop();                                  // stops the server and throws the database away
//
// It resolves once GET /api/health answers 200, and rejects with the server's output if the server exits first or
// does not answer within STARTUP_SECONDS. It builds into .next, so one local start or test run at a time per folder.
import { spawn, spawnSync } from "node:child_process";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { startFreshDatabase } from "./fresh-database.mjs";

const WEB = join(dirname(fileURLToPath(import.meta.url)), "..");
const BIN = join(WEB, "node_modules", ".bin");
const STARTUP_SECONDS = 60;

function npmRun(script, env) {
  const result = spawnSync("npm", ["run", script], { cwd: WEB, env, encoding: "utf8" });
  if (result.status !== 0) {
    throw new Error(`npm run ${script} exited ${result.status}:\n${result.stdout}${result.stderr}`);
  }
}

async function waitForHealth(baseUrl, server, output) {
  const deadline = Date.now() + STARTUP_SECONDS * 1000;
  while (Date.now() < deadline) {
    if (server.exitCode !== null) throw new Error(`the server exited ${server.exitCode}:\n${output()}`);
    try {
      if ((await fetch(`${baseUrl}/api/health`)).ok) return;
    } catch {
      // not listening yet
    }
    await new Promise((resolve) => setTimeout(resolve, 250));
  }
  throw new Error(`the server did not answer ${baseUrl}/api/health within ${STARTUP_SECONDS} s:\n${output()}`);
}

export async function startProduct({ port }) {
  const database = await startFreshDatabase();
  const env = { ...process.env, DATABASE_URL: database.url, HABIT_TRACKER_TEST_SWITCHES: "on" };
  let server;
  const stop = async () => {
    if (server && server.exitCode === null) {
      const exited = new Promise((resolve) => server.once("exit", resolve));
      server.kill("SIGTERM");
      await exited;
    }
    await database.stop();
  };
  try {
    npmRun("migrate", env);
    npmRun("build", env);
    server = spawn(join(BIN, "next"), ["start", "--port", String(port)], { cwd: WEB, env });
    let said = "";
    server.stdout.on("data", (chunk) => { said += chunk; });
    server.stderr.on("data", (chunk) => { said += chunk; });
    const baseUrl = `http://localhost:${port}`;
    await waitForHealth(baseUrl, server, () => said);
    return { baseUrl, databaseUrl: database.url, stop };
  } catch (error) {
    await stop();
    throw error;
  }
}

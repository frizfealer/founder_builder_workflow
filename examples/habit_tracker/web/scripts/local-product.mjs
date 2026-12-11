// The product started locally, as `npm run start:local` and the tests start it: a fresh database (AD-4), the tables
// made by the same migration command Render runs before each deploy, a production build, and the server on the given
// port with every test switch on (lib/test-switches.ts): the movable clock (AD-5), check-ins forced to fail, acting for
// the tracer's fixed user while no one is signed in, and the stand-ins for Google and the email service in place of
// the real ones. A local or test run has them; the live product never has. Each start signs sessions with a new
// random secret, so no secret is kept anywhere.
//
//     const product = await startProduct({ port: 3000 });   // { baseUrl, databaseUrl, stop }
//     await product.stop();                                  // stops the server and throws the database away
//
// Options for the product's own tests: `testSwitches: false` starts it as it runs live, with the real adapters, whose
// settings `env` then gives; `build: false` reuses the build an earlier start made; `logFile` also writes the server's
// output to that file.
//
// It resolves once GET /api/health answers 200, and rejects with the server's output if the server exits first or
// does not answer within STARTUP_SECONDS. It builds into .next, so one local start or test run at a time per folder.
import { spawn, spawnSync } from "node:child_process";
import { randomBytes } from "node:crypto";
import { appendFileSync } from "node:fs";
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

/**
 * @param {{ port: number, testSwitches?: boolean, build?: boolean, env?: Record<string, string>, logFile?: string }} options
 */
export async function startProduct({ port, testSwitches = true, build = true, env: extraEnv = {}, logFile }) {
  const database = await startFreshDatabase();
  const baseUrl = `http://localhost:${port}`;
  const env = {
    ...process.env,
    ...extraEnv,
    DATABASE_URL: database.url,
    BETTER_AUTH_URL: baseUrl,
    BETTER_AUTH_SECRET: randomBytes(32).toString("base64url"),
  };
  if (testSwitches) env.HABIT_TRACKER_TEST_SWITCHES = "on";
  else delete env.HABIT_TRACKER_TEST_SWITCHES;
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
    if (build) npmRun("build", env);
    server = spawn(join(BIN, "next"), ["start", "--port", String(port)], { cwd: WEB, env });
    let said = "";
    const hear = (chunk) => {
      said += chunk;
      if (logFile) appendFileSync(logFile, chunk);
    };
    server.stdout.on("data", hear);
    server.stderr.on("data", hear);
    await waitForHealth(baseUrl, server, () => said);
    return { baseUrl, databaseUrl: database.url, stop };
  } catch (error) {
    await stop();
    throw error;
  }
}

// The product started locally, as `npm run start:local` and the tests start it: a production build, a fresh database
// (AD-4), the tables made by the same migration command Render runs before each deploy, and the server on the given
// port with every test switch on and the stand-ins for Google, the email service and Stripe in place of the real ones
// (lib/test-switches.ts). Each start signs sessions with a new random secret, so no secret is kept anywhere.
//
//     const product = await startProduct({ port: 3000 });   // { baseUrl, databaseUrl, stop }
//     await product.stop();                                  // stops the server and throws the database away
//
// Options: `build: false` starts the build already in .next, which `npm run build` or an earlier start made, and
// throws, naming `npm run build`, when there is none; `testSwitches: false` starts it as it runs live, with the real
// adapters, whose settings `env` then gives; `logFile` also writes the server's output to that file.
//
// When one build can serve many starts, and when building is safe: test-handover.md, "Starting the product and
// checking it is up".
//
// It resolves once GET /api/health answers 200, and rejects with the server's output if the server exits first or
// does not answer within STARTUP_SECONDS.
import { spawn, spawnSync } from "node:child_process";
import { randomBytes } from "node:crypto";
import { appendFileSync, existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { startFreshDatabase } from "./fresh-database.mjs";

const WEB = join(dirname(fileURLToPath(import.meta.url)), "..");
const BIN = join(WEB, "node_modules", ".bin");
const STARTUP_SECONDS = 60;

/** What the product takes from its environment to reach Stripe, as the stand-in for Stripe has it. None is a key. */
export const STRIPE_STAND_IN_ENV = {
  STRIPE_SECRET_KEY: "sk_test_stand_in",
  STRIPE_WEBHOOK_SECRET: "stand-in",
  STRIPE_PRICE_MONTHLY: "price_stand_in_monthly",
  STRIPE_PRICE_YEARLY: "price_stand_in_yearly",
};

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
  if (build) npmRun("build", process.env);
  // next start reads the build's id from this file, and fails without it.
  else if (!existsSync(join(WEB, ".next", "BUILD_ID"))) {
    throw new Error(`there is no build of the product in ${join(WEB, ".next")}: run \`npm run build\` there first`);
  }
  const database = await startFreshDatabase();
  const baseUrl = `http://localhost:${port}`;
  const env = {
    ...process.env,
    ...(testSwitches ? STRIPE_STAND_IN_ENV : {}),
    ...extraEnv,
    DATABASE_URL: database.url,
    BETTER_AUTH_URL: baseUrl,
    BETTER_AUTH_SECRET: randomBytes(32).toString("base64url"),
  };
  if (testSwitches) env.HABIT_TRACKER_TEST_SWITCHES = "on";
  else delete env.HABIT_TRACKER_TEST_SWITCHES;
  // Under either, Stripe's library writes a line for Claude Code to the server's output (stripe 23.3.0).
  delete env.CLAUDECODE;
  delete env.CLAUDE_CODE_CHILD_SESSION;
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

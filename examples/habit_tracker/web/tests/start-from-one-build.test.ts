// Building the product once and starting it many times (test-handover.md, "Starting the product and checking it is
// up"): `npm run build` makes the build in .next, and each `npm run start:local:built` starts that build on a fresh
// database of its own (AD-4), with every test switch on. The run's global setup has already built the product, so
// these starts reuse that build.
import { spawn, type ChildProcess } from "node:child_process";
import { cpSync, mkdtempSync, readdirSync, rmSync, symlinkSync } from "node:fs";
import { createServer } from "node:net";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, test } from "vitest";
import { Visitor } from "./visitor";

const WEB = join(dirname(fileURLToPath(import.meta.url)), "..");
const UP_LINE = "The habit tracker is up at";
const START_LIMIT_MS = 30_000;

function freePort(): Promise<number> {
  return new Promise((resolve, reject) => {
    const probe = createServer();
    probe.once("error", reject);
    probe.listen(0, () => {
      const address = probe.address();
      if (address === null || typeof address === "string") throw new Error("no TCP port given");
      probe.close(() => resolve(address.port));
    });
  });
}

type Command = { process: ChildProcess; output: () => string; exited: Promise<number | null> };

function run(script: string, cwd: string, port: number): Command {
  const command = spawn("npm", ["run", script], { cwd, env: { ...process.env, PORT: String(port) } });
  let said = "";
  command.stdout!.on("data", (chunk) => (said += chunk));
  command.stderr!.on("data", (chunk) => (said += chunk));
  const exited = new Promise<number | null>((resolve) => command.once("exit", (code) => resolve(code)));
  return { process: command, output: () => said, exited };
}

/** `npm run start:local:built` on a free port, once it has said it is up; `stop` stops it as Ctrl-C does. */
async function startBuilt(): Promise<{ visitor: Visitor; stop: () => Promise<void> }> {
  const port = await freePort();
  const command = run("start:local:built", WEB, port);
  const stop = async () => {
    if (command.process.exitCode === null) {
      command.process.kill("SIGTERM");
      expect(await command.exited).toBe(0);
    }
  };
  const deadline = Date.now() + START_LIMIT_MS;
  while (!command.output().includes(UP_LINE)) {
    if (command.process.exitCode !== null || Date.now() > deadline) {
      await stop();
      throw new Error(`npm run start:local:built did not say it was up:\n${command.output()}`);
    }
    await new Promise((resolve) => setTimeout(resolve, 100));
  }
  // Acting for the fixed user, as every request from someone not signed in does after a start.
  return { visitor: new Visitor("UTC", `http://localhost:${port}`), stop };
}

const throwawayDatabases = () => readdirSync("/tmp").filter((name) => name.startsWith("habit-pg-"));

describe("starting the product from one build", () => {
  test("test_two_starts_of_one_build_keep_their_own_databases", async () => {
    // Should show a habit created through the first start, and not through the second, both running from one build
    const first = await startBuilt();
    try {
      const second = await startBuilt();
      try {
        const created = await first.visitor.call("POST", "/api/habits",
          { name: "Only in the first", colour: "green", icon: "book" });
        expect(created.status).toBe(201);

        expect((await first.visitor.today()).habits.map((habit) => habit.name)).toContain("Only in the first");
        expect((await second.visitor.today()).habits.map((habit) => habit.name)).toEqual(["Read"]);
      } finally {
        await second.stop();
      }
    } finally {
      await first.stop();
    }
  }, 120_000);

  test("test_start_without_a_build_names_the_build_command", async () => {
    // Should exit with a message naming `npm run build`, before it makes a database, when no build is present
    const folder = mkdtempSync(join(tmpdir(), "habit-tracker-unbuilt-"));
    try {
      // The product's scripts in a folder of their own, which has never been built.
      cpSync(join(WEB, "package.json"), join(folder, "package.json"));
      cpSync(join(WEB, "scripts"), join(folder, "scripts"), { recursive: true });
      symlinkSync(join(WEB, "node_modules"), join(folder, "node_modules"));
      const databasesBefore = throwawayDatabases();

      const command = run("start:local:built", folder, await freePort());

      expect(await command.exited).not.toBe(0);
      expect(command.output()).toContain("npm run build");
      expect(command.output()).not.toContain(UP_LINE);
      expect(throwawayDatabases()).toEqual(databasesBefore);
    } finally {
      rmSync(folder, { recursive: true, force: true });
    }
  }, 60_000);
});

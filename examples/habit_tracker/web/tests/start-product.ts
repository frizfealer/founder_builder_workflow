// Vitest's global setup: the product started for the test run, each on a fresh database thrown away when the run ends
// (AD-4). The first is started as `npm run start:local` starts it, with every test switch on. The second is started as
// it runs live, with the test switches setting off and so with the real adapters for Google and the email service,
// whose settings here are made up: no test asks it to reach either, so nothing leaves this machine.
import { mkdtempSync, rmSync } from "node:fs";
import { createServer } from "node:net";
import { tmpdir } from "node:os";
import { join } from "node:path";
import type { TestProject } from "vitest/node";
import { startProduct } from "../scripts/local-product.mjs";

/** The Google client id the live-like product is given; a test finds it in the address Google sign-in starts at. */
const LIVE_LIKE_GOOGLE_CLIENT_ID = "client-id-made-up-for-this-test";

declare module "vitest" {
  export interface ProvidedContext {
    baseUrl: string;
    databaseUrl: string;
    serverLog: string;
    liveLikeUrl: string;
    liveLikeDatabaseUrl: string;
    liveLikeServerLog: string;
    liveLikeGoogleClientId: string;
  }
}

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

export default async function setup(project: TestProject) {
  const logs = mkdtempSync(join(tmpdir(), "habit-tracker-logs-"));
  const serverLog = join(logs, "product.log");
  const liveLikeServerLog = join(logs, "live-like-product.log");
  const product = await startProduct({ port: await freePort(), logFile: serverLog });
  let liveLike;
  try {
    liveLike = await startProduct({
      port: await freePort(),
      testSwitches: false,
      build: false,
      logFile: liveLikeServerLog,
      env: {
        GOOGLE_CLIENT_ID: LIVE_LIKE_GOOGLE_CLIENT_ID,
        GOOGLE_CLIENT_SECRET: "made-up",
        RESEND_API_KEY: "made-up",
        EMAIL_FROM: "made-up",
      },
    });
  } catch (error) {
    await product.stop();
    throw error;
  }
  project.provide("baseUrl", product.baseUrl);
  project.provide("databaseUrl", product.databaseUrl);
  project.provide("serverLog", serverLog);
  project.provide("liveLikeUrl", liveLike.baseUrl);
  project.provide("liveLikeDatabaseUrl", liveLike.databaseUrl);
  project.provide("liveLikeServerLog", liveLikeServerLog);
  project.provide("liveLikeGoogleClientId", LIVE_LIKE_GOOGLE_CLIENT_ID);
  return async () => {
    try {
      await liveLike.stop();
      await product.stop();
    } finally {
      rmSync(logs, { recursive: true, force: true });
    }
  };
}

// Vitest's global setup: the product started for the test run, each on a fresh database thrown away when the run ends
// (AD-4). The first is started as `npm run start:local` starts it, with every test switch on. The second is started as
// it runs live, with the test switches setting off and so with no stand-in (lib/test-switches.ts); the settings of the
// real adapters are made up here. Nothing leaves this machine: no test asks it to reach Google or the email service, and
// where a test makes it turn to Stripe, it refuses its key, which is no test key, before it sends anything.
import { mkdtempSync, rmSync } from "node:fs";
import { createServer } from "node:net";
import { tmpdir } from "node:os";
import { join } from "node:path";
import type { TestProject } from "vitest/node";
import { startProduct } from "../scripts/local-product.mjs";

/** The Google client id the live-like product is given; a test finds it in the address Google sign-in starts at. */
const LIVE_LIKE_GOOGLE_CLIENT_ID = "client-id-made-up-for-this-test";

/** The secret the live-like product checks Stripe's signature with; a test signs an event with it. */
const LIVE_LIKE_WEBHOOK_SECRET = "webhook-secret-made-up-for-this-test";

declare module "vitest" {
  export interface ProvidedContext {
    baseUrl: string;
    databaseUrl: string;
    serverLog: string;
    liveLikeUrl: string;
    liveLikeDatabaseUrl: string;
    liveLikeServerLog: string;
    liveLikeGoogleClientId: string;
    liveLikeWebhookSecret: string;
  }
}

/**
 * A port the product can listen on and be reached at. Asked for any port, macOS may give one that another program's
 * connection uses, which is then refused by number, or one a program, such as an editor, holds on 127.0.0.1 alone,
 * where a request to localhost would reach that program. So each port is tried again by number both ways, and passed
 * over when refused.
 */
export async function freePort(): Promise<number> {
  for (;;) {
    const port = await listenOnce(0);
    try {
      await listenOnce(port);
      return await listenOnce(port, "127.0.0.1");
    } catch (error) {
      if ((error as NodeJS.ErrnoException).code !== "EADDRINUSE") throw error;
    }
  }
}

/** Listens on the port for a moment, any free one for 0, on `host` or else on all addresses, and gives its number. */
function listenOnce(port: number, host?: string): Promise<number> {
  return new Promise((resolve, reject) => {
    const probe = createServer();
    probe.once("error", reject);
    probe.listen(port, host, () => {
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
        STRIPE_SECRET_KEY: "made-up",
        STRIPE_WEBHOOK_SECRET: LIVE_LIKE_WEBHOOK_SECRET,
        STRIPE_PRICE_MONTHLY: "made-up",
        STRIPE_PRICE_YEARLY: "made-up",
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
  project.provide("liveLikeWebhookSecret", LIVE_LIKE_WEBHOOK_SECRET);
  return async () => {
    try {
      await liveLike.stop();
      await product.stop();
    } finally {
      rmSync(logs, { recursive: true, force: true });
    }
  };
}

// Vitest's global setup: the product started once for the test run, as `npm run start:local` starts it, on a fresh
// database that is thrown away when the run ends (AD-4).
import { createServer } from "node:net";
import type { TestProject } from "vitest/node";
import { startProduct } from "../scripts/local-product.mjs";

declare module "vitest" {
  export interface ProvidedContext {
    baseUrl: string;
    databaseUrl: string;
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
  const product = await startProduct({ port: await freePort() });
  project.provide("baseUrl", product.baseUrl);
  project.provide("databaseUrl", product.databaseUrl);
  return product.stop;
}

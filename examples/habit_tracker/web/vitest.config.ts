import { defineConfig } from "vitest/config";

export default defineConfig({
  test: {
    include: ["tests/**/*.test.ts"],
    // starts the product once for the run, on a fresh database: a build takes most of a minute
    globalSetup: ["tests/start-product.ts"],
    hookTimeout: 180_000,
  },
});

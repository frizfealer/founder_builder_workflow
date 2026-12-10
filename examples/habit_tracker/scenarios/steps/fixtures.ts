import { fileURLToPath } from 'node:url';
import { createBdd, test as base } from 'playwright-bdd';
import { keepLiveState, liveProduct, startLocalProduct, type Product } from './product';
import { HabitTracker } from './tracker';

/** The product's own folder, beside this one; PRODUCT_DIR puts another copy in its place (before-slice.mjs). */
const PRODUCT_DIR = process.env.PRODUCT_DIR ?? fileURLToPath(new URL('../../web', import.meta.url));

export const test = base.extend<{ product: Product; tracker: HabitTracker }>({
  /**
   * Each scenario gets a product of its own: with LIVE_URL, the deployed product, left with the time zone and the
   * check-ins of today it had; otherwise a local one on a fresh database, thrown away after the scenario, because a
   * scenario's Givens assume a fresh habit and only today's check-in can be written through the product.
   */
  product: [
    async ({}, use) => {
      if (process.env.LIVE_URL) {
        const product = await liveProduct(process.env.LIVE_URL);
        const restore = await keepLiveState(product);
        try {
          await use(product);
        } finally {
          await restore();
        }
        return;
      }
      const { product, stop } = await startLocalProduct(PRODUCT_DIR);
      try {
        await use(product);
      } finally {
        await stop();
      }
    },
    // The product's start may take minutes on a cold machine (test-handover.md); it is not the scenario's time.
    { timeout: 6 * 60_000 },
  ],
  baseURL: async ({ product }, use) => use(product.url),
  tracker: async ({ context, page }, use) => use(new HabitTracker(context, page)),
});

export const { Given, When, Then } = createBdd(test);

import { buildLocalProduct, PRODUCT_DIR } from './steps/product';

/** Calls `buildLocalProduct` once for the run (DECISIONS.md: only the store is new for each test). */
export default function globalSetup(): void {
  if (process.env.LIVE_URL) return;
  buildLocalProduct(PRODUCT_DIR);
}

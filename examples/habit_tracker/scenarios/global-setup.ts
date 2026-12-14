import { buildLocalProduct, PRODUCT_DIR } from './steps/product';

/**
 * Builds the local product once, before the first scenario, so that each scenario's start runs without building
 * (DECISIONS.md: only the store is new for each test). The live product is not built here.
 */
export default function globalSetup(): void {
  if (process.env.LIVE_URL) return;
  buildLocalProduct(PRODUCT_DIR);
}

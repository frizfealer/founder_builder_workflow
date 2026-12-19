import { createBdd, test as base } from 'playwright-bdd';
import type { Day } from './parameters';
import { liveProduct, PRODUCT_DIR, startLocalProduct, type Product } from './product';
import { TodayChecks } from './thens/tracer-checks';
import { HabitTracker } from './tracker';

/** What a scenario's visitor remembers from one step to the next. */
export type Visitor = {
  /** The sign-in link the visitor last opened or was sent, as "the same link" and "that email" name it. */
  link?: string;
  /** The name the user last typed to create a habit, as "that habit" and "that name" name it. */
  habitName?: string;
  /** How many habits the user had just before the last try to create one, which "no habit ... is created" reads. */
  habitCountBefore?: number;
  /**
   * The habit and the day of the user's last try to mark a day done, which "the user cannot mark <day>" reads, as that
   * sentence names no habit.
   */
  markTry?: { habit: string; day: Day };
  /** The habit whose deletion the user last asked for, which "the user (does not) confirm(s)" answers. */
  deleteAsked?: string;
  /** The categories the user last put a habit in, by their names, which "<habit> is in both categories" reads. */
  categoriesPut?: string[];
  /**
   * The categories the scenario's steps created, by the names they gave, which "the ready-made list offers ..." reads
   * as all the user's own.
   */
  categoriesCreated?: string[];
  /** The habits a Given made active, by their names. A Then that reads them fails, saying so, when no Given set them. */
  activeHabits?: string[];
  /** Whether a Given had the user pay and that payment lapse; a free user who never paid has the same version. */
  paymentLapsed?: boolean;
  /**
   * The days the scenario's steps marked each habit done on, by the habit's name, which "<habits> keep their check-ins"
   * and "nothing is deleted" read.
   */
  checkIns?: Map<string, Day[]>;
  /**
   * The user's last save in the amount editor for today: the habit, what was typed when something was, and the amount
   * the habit held before, which "the total ... is not accepted" reads.
   */
  amountSave?: { habit: string; typed?: string; before: number };
};

export const test = base.extend<{ product: Product; tracker: HabitTracker<TodayChecks>; visitor: Visitor }>({
  /**
   * Each scenario gets a product of its own: with LIVE_URL, the deployed product, which a scenario can only open as
   * a visitor who is not signed in, so it changes nothing there; otherwise a local one on a fresh database, thrown
   * away after the scenario, because a scenario's Givens assume a fresh account. Whether that start builds is
   * `startLocalProduct`'s to say.
   */
  product: [
    async ({}, use) => {
      if (process.env.LIVE_URL) {
        await use(await liveProduct(process.env.LIVE_URL));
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
  /** The tracer's Then steps call their checks on the tracker's tabs, so its tabs are shown with those checks. */
  tracker: async ({ context, page, product }, use) => {
    const tracker = new HabitTracker(context, page, product.url, TodayChecks);
    await use(tracker);
    await tracker.close();
  },
  visitor: async ({}, use) => use({}),
});

export const { Given, When, Then } = createBdd(test);

/**
 * Ends the scenario as skipped on the live product (`Product.live`, product.ts): a step that needs the movable clock,
 * a test switch or a stand-in, or a sign-in, which needs the stand-ins, calls this first.
 */
export function needsTestSwitches(product: Product, what: string): void {
  test.skip(product.live, `Left out on the live product: ${what} (AD-5, test-handover.md).`);
}

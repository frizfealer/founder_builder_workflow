import { defineConfig } from '@playwright/test';
import { defineBddConfig } from 'playwright-bdd';

const testDir = defineBddConfig({
  features: '../features/*.feature',
  featuresRoot: '../features',
  // The Then steps and their checks are in steps/thens/, which only grows (README.md).
  steps: ['steps/*.ts', 'steps/thens/*.ts'],
  // Only the scenarios a slice has built run; the @planned ones are left out (features/coverage.md, "Tags").
  tags: '@active',
  // "Read" is done today is a Given that sets it and a Then that checks it: the keyword tells them apart.
  matchKeywords: true,
});

export default defineConfig({
  projects: [
    { name: 'scenarios', testDir },
    // Every page at a phone's width and a desktop's, beside the scenarios and on the same build (README.md).
    { name: 'pages', testDir: './pages' },
    // What the step code relies on to start a product, checked by itself (README.md).
    { name: 'step-code', testDir: './tests' },
  ],
  // Builds the local product once for the run: `buildLocalProduct` in steps/product.ts.
  globalSetup: './global-setup.ts',
  // One scenario at a time. Several products may run from one build at once (test-handover.md), but several workers
  // have not been tried here.
  workers: 1,
  timeout: 60_000,
  reporter: [['list'], ['json', { outputFile: 'test-results/results.json' }]],
  use: {
    // A new account takes its time zone from the browser (rule 1): New York's, the fixed user's before sign-in, on any
    // machine, so a user's day does not hang on where the tests run. A scenario that names a browser's time zone
    // starts a browser of its own.
    timezoneId: 'America/New_York',
    // A failed scenario keeps its screenshot and its trace in test-results/ (test-handover.md, rule 2).
    screenshot: 'only-on-failure',
    trace: 'retain-on-failure',
  },
});

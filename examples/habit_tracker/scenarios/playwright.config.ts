import { defineConfig } from '@playwright/test';
import { defineBddConfig } from 'playwright-bdd';

const testDir = defineBddConfig({
  features: '../features/*.feature',
  featuresRoot: '../features',
  steps: 'steps/*.ts',
  // Only the scenarios a slice has built run; the @planned ones are left out (features/coverage.md, "Tags").
  tags: '@active',
  // "Read" is done today is a Given that sets it and a Then that checks it: the keyword tells them apart.
  matchKeywords: true,
});

export default defineConfig({
  testDir,
  // Every scenario acts for the product's one fixed user, and one product runs at a time on a checkout.
  workers: 1,
  timeout: 60_000,
  reporter: [['list'], ['json', { outputFile: 'test-results/results.json' }]],
  use: {
    // A failed scenario keeps its screenshot and its trace in test-results/ (test-handover.md, rule 2).
    screenshot: 'only-on-failure',
    trace: 'retain-on-failure',
  },
});

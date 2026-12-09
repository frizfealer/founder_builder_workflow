// Runs today's @active scenarios against the product as it was at a commit before a slice, and names each scenario
// that passes there. A scenario a slice built must fail on the product before that slice; one that passes there
// checks something the slice did not build. Exits 1 when any passes, 0 when none does.
//
// Usage, from this folder: npm run before-slice -- <the commit before the slice>
import { execFileSync, spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const PRODUCT = 'examples/habit_tracker/web';

const commit = process.argv[2];
if (!commit) {
  console.error('Usage: npm run before-slice -- <the commit before the slice>');
  process.exit(2);
}
const root = execFileSync('git', ['rev-parse', '--show-toplevel'], { encoding: 'utf8' }).trim();
const git = (...args) => execFileSync('git', args, { cwd: root, encoding: 'utf8' }).trim();
const sha = git('rev-parse', '--verify', `${commit}^{commit}`);

const copy = mkdtempSync(join(tmpdir(), 'habit-before-slice-'));
try {
  const productDir = join(copy, PRODUCT);
  if (git('ls-tree', '-d', sha, PRODUCT)) {
    execFileSync('sh', ['-c', `git archive ${sha} ${PRODUCT} | tar -x -C "${copy}"`], { cwd: root, stdio: 'inherit' });
    execFileSync('npm', ['ci', '--no-audit', '--no-fund'], { cwd: productDir, stdio: 'inherit' });
  } else {
    console.log(`${commit} has no ${PRODUCT}: every scenario runs against no product.`);
  }

  const results = join(copy, 'results.json');
  execFileSync('npx', ['bddgen'], { stdio: 'inherit' });
  spawnSync('npx', ['playwright', 'test', '--reporter=list,json', `--output=${join(copy, 'test-results')}`], {
    stdio: 'inherit',
    env: { ...process.env, PRODUCT_DIR: productDir, LIVE_URL: '', PLAYWRIGHT_JSON_OUTPUT_FILE: results },
  });

  const passed = [];
  const ran = [];
  const walk = (suite) => {
    for (const spec of suite.specs ?? []) {
      ran.push(spec.title);
      if (spec.tests.every((t) => t.results.at(-1)?.status === 'passed')) passed.push(spec.title);
    }
    for (const child of suite.suites ?? []) walk(child);
  };
  for (const suite of JSON.parse(readFileSync(results, 'utf8')).suites) walk(suite);
  if (ran.length === 0) throw new Error('No scenario ran.');

  console.log(`\nScenarios run against ${commit} (${sha.slice(0, 7)}): ${ran.length}.`);
  console.log(`Scenarios that pass there: ${passed.length === 0 ? 'none' : ''}`);
  for (const title of passed) console.log(`  - ${title}`);
  process.exitCode = passed.length === 0 ? 0 : 1;
} finally {
  rmSync(copy, { recursive: true, force: true });
}

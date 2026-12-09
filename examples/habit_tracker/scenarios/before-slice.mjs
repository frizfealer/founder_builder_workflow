// Runs a slice's scenarios against the product as it was at the commit before that slice, and names each scenario
// that passes there. A slice's scenarios are the ones @active in this checkout and not @active at that commit: a
// slice turns @planned into @active for each scenario it builds (features/coverage.md, "Tags"), so the scenarios of
// earlier slices, @active at that commit too, are left out. A scenario a slice built must fail on the product before
// that slice; one that passes there checks something the slice did not build. Exits 1 when any passes, 0 when none
// does, 2 when the slice has no scenario.
//
// Usage, from this folder: npm run before-slice -- <the commit before the slice>
import { execFileSync, spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, readdirSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const PRODUCT = 'examples/habit_tracker/web';
const FEATURES = 'examples/habit_tracker/features';

const commit = process.argv[2];
if (!commit) {
  console.error('Usage: npm run before-slice -- <the commit before the slice>');
  process.exit(2);
}
const root = execFileSync('git', ['rev-parse', '--show-toplevel'], { encoding: 'utf8' }).trim();
const git = (...args) => execFileSync('git', args, { cwd: root, encoding: 'utf8' }).trim();
const sha = git('rev-parse', '--verify', `${commit}^{commit}`);

// The scenarios of one .feature file's text, each with its feature's name and its tags. The feature files put tags
// only on the lines just above a scenario, never on a Feature or a Rule.
function scenariosOf(text) {
  const found = [];
  let feature = '';
  let tags = [];
  for (const line of text.split('\n').map((l) => l.trim())) {
    if (line.startsWith('@')) {
      tags.push(...line.split(/\s+/));
      continue;
    }
    const m = line.match(/^(Feature|Scenario|Example|Scenario Outline|Scenario Template):\s*(.*)$/);
    if (m?.[1] === 'Feature') feature = m[2];
    else if (m) found.push({ feature, title: m[2], outline: ['Scenario Outline', 'Scenario Template'].includes(m[1]), tags });
    if (line && !line.startsWith('#')) tags = [];
  }
  return found;
}
const key = (s) => `${s.feature}\n${s.title}`;

const activeThen = new Set();
for (const path of git('ls-tree', '-r', '--name-only', sha, '--', FEATURES).split('\n')) {
  if (!path.endsWith('.feature')) continue;
  for (const s of scenariosOf(git('show', `${sha}:${path}`))) if (s.tags.includes('@active')) activeThen.add(key(s));
}
const slice = readdirSync(join(root, FEATURES))
  .filter((name) => name.endsWith('.feature'))
  .flatMap((name) => scenariosOf(readFileSync(join(root, FEATURES, name), 'utf8')))
  .filter((s) => s.tags.includes('@active') && !activeThen.has(key(s)));
if (slice.length === 0) {
  console.error(`No scenario is @active here and not at ${commit}: the slice has none to run.`);
  process.exit(2);
}
console.log(`The slice's scenarios, @active here and not at ${commit}: ${slice.length}.`);
for (const s of slice) console.log(`  - ${s.title}`);

// Playwright matches --grep against "<feature> <scenario> <its tags>"; a Scenario Outline's examples are tests under
// the outline's name.
const escape = (text) => text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
const grep = slice
  .map((s) => `(^| )${escape(s.feature)} ${escape(s.title)}${s.outline ? ' ' : '(?= @|$)'}`)
  .join('|');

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
  spawnSync('npx', ['playwright', 'test', `--grep=${grep}`, '--reporter=list,json', `--output=${join(copy, 'test-results')}`], {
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
  if (ran.length < slice.length) throw new Error(`${slice.length} scenarios of the slice, but ${ran.length} ran.`);

  console.log(`\nScenarios run against ${commit} (${sha.slice(0, 7)}): ${ran.length}.`);
  console.log(`Scenarios that pass there: ${passed.length === 0 ? 'none' : ''}`);
  for (const title of passed) console.log(`  - ${title}`);
  process.exitCode = passed.length === 0 ? 0 : 1;
} finally {
  rmSync(copy, { recursive: true, force: true });
}

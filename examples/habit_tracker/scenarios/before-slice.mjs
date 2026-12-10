// Runs a slice's scenarios against the product as it was at the commit before that slice, and names each scenario
// that passes there. A slice's scenarios are the ones @active in this checkout and not @active at that commit: a
// slice turns @planned into @active for each scenario it builds (features/coverage.md, "Tags"), so the scenarios of
// earlier slices, @active at that commit too, are left out. A scenario a slice built must fail on the product before
// that slice; one that passes there checks something the slice did not build. Exits 0 when none passes, 1 when any
// does, and 2 when the run cannot tell: a bad commit, a slice with no scenario, a failed install, or a scenario of the
// slice that did not run. Screenshots and traces of the run stay in test-results/ until the next run.
//
// Usage, from this folder: npm run before-slice -- <the commit before the slice>
import { AstBuilder, GherkinClassicTokenMatcher, Parser, compile } from '@cucumber/gherkin';
import { execFileSync, spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, readdirSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const PRODUCT = 'examples/habit_tracker/web';
const FEATURES = 'examples/habit_tracker/features';
const HERE = dirname(fileURLToPath(import.meta.url));
// Where playwright.config.ts has the JSON reporter write the run's results.
const RESULTS = join(HERE, 'test-results', 'results.json');

/**
 * The tests of one .feature file's text: one per scenario and one per example of a Scenario Outline, as playwright-bdd
 * makes them. Each has the titles Playwright puts before its own (its feature's, its rule's if any, its scenario's),
 * its example's values, and its tags, those of its feature, rule and Examples block included.
 */
function testsOf(text, uri) {
  let ids = 0;
  const newId = () => String(ids++);
  const document = new Parser(new AstBuilder(newId), new GherkinClassicTokenMatcher()).parse(text);
  const scenarios = new Map();
  const rows = new Map();
  const add = (scenario, titles) => {
    scenarios.set(scenario.id, { titles: [...titles, scenario.name], outline: scenario.examples.length > 0 });
    for (const examples of scenario.examples) for (const row of examples.tableBody) rows.set(row.id, row.cells.map((c) => c.value));
  };
  const feature = document.feature;
  for (const child of feature?.children ?? []) {
    if (child.scenario) add(child.scenario, [feature.name]);
    for (const inRule of child.rule?.children ?? []) if (inRule.scenario) add(inRule.scenario, [feature.name, child.rule.name]);
  }
  return compile(document, uri, newId).map((pickle) => {
    const [scenarioId, rowId] = pickle.astNodeIds;
    return { ...scenarios.get(scenarioId), example: rowId ? rows.get(rowId) : [], tags: pickle.tags.map((t) => t.name) };
  });
}
const key = (test) => JSON.stringify([test.titles, test.example]);

/** Runs the guard against `commit` and gives back the exit code: 0 when no scenario passes there, 1 when one does. */
function run(commit) {
  if (!commit) throw new Error('Usage: npm run before-slice -- <the commit before the slice>');
  const root = execFileSync('git', ['rev-parse', '--show-toplevel'], { encoding: 'utf8' }).trim();
  const git = (...args) => execFileSync('git', args, { cwd: root, encoding: 'utf8' }).trim();
  const sha = git('rev-parse', '--verify', `${commit}^{commit}`);

  const activeThen = new Set();
  for (const path of git('ls-tree', '-r', '--name-only', sha, '--', FEATURES).split('\n')) {
    if (!path.endsWith('.feature')) continue;
    for (const test of testsOf(git('show', `${sha}:${path}`), path)) if (test.tags.includes('@active')) activeThen.add(key(test));
  }
  const slice = readdirSync(join(root, FEATURES))
    .filter((name) => name.endsWith('.feature'))
    .flatMap((name) => testsOf(readFileSync(join(root, FEATURES, name), 'utf8'), name))
    .filter((test) => test.tags.includes('@active') && !activeThen.has(key(test)));
  if (slice.length === 0) throw new Error(`No scenario is @active here and not at ${commit}: the slice has none to run.`);
  console.log(`The slice's scenarios, @active here and not at ${commit}: ${slice.length}.`);
  for (const test of slice) console.log(`  - ${test.titles.at(-1)}${test.example.length ? ` (${test.example.join(', ')})` : ''}`);

  // Playwright matches --grep against "<feature> [<rule>] <scenario> <its tags>"; a Scenario Outline's examples are
  // tests under the outline's name.
  const escape = (text) => text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const grep = [...new Set(slice.map((t) => `(^| )${t.titles.map(escape).join(' ')}${t.outline ? ' ' : '(?= @|$)'}`))].join('|');

  const copy = mkdtempSync(join(tmpdir(), 'habit-before-slice-'));
  try {
    const productDir = join(copy, PRODUCT);
    if (git('ls-tree', '-d', sha, PRODUCT)) {
      execFileSync('sh', ['-c', `git archive ${sha} ${PRODUCT} | tar -x -C "${copy}"`], { cwd: root, stdio: 'inherit' });
      execFileSync('npm', ['ci', '--no-audit', '--no-fund'], { cwd: productDir, stdio: 'inherit' });
    } else {
      console.log(`${commit} has no ${PRODUCT}: every scenario runs against no product.`);
    }

    rmSync(RESULTS, { force: true });
    execFileSync('npx', ['bddgen'], { cwd: HERE, stdio: 'inherit' });
    spawnSync('npx', ['playwright', 'test', `--grep=${grep}`], {
      cwd: HERE,
      stdio: 'inherit',
      env: { ...process.env, PRODUCT_DIR: productDir, LIVE_URL: '' },
    });
  } finally {
    rmSync(copy, { recursive: true, force: true });
  }

  const passed = [];
  const ran = [];
  const walk = (suite, titles) => {
    for (const spec of suite.specs ?? []) {
      const title = [...titles, spec.title].join(' › ');
      ran.push(title);
      if (spec.tests.every((t) => t.results.at(-1)?.status === 'passed')) passed.push(title);
    }
    for (const child of suite.suites ?? []) walk(child, [...titles, child.title]);
  };
  for (const file of JSON.parse(readFileSync(RESULTS, 'utf8')).suites) walk(file, []);
  if (ran.length !== slice.length) {
    throw new Error(`The slice has ${slice.length} scenarios and examples, but ${ran.length} ran.`);
  }

  console.log(`\nScenarios run against ${commit} (${sha.slice(0, 7)}): ${ran.length}.`);
  console.log(`Scenarios that pass there: ${passed.length === 0 ? 'none' : ''}`);
  for (const title of passed) console.log(`  - ${title}`);
  console.log('Screenshots and traces of this run: test-results/.');
  return passed.length === 0 ? 0 : 1;
}

try {
  process.exitCode = run(process.argv[2]);
} catch (error) {
  console.error(error);
  console.error('\nThe run could not tell whether a scenario of the slice passes before it (exit 2).');
  process.exitCode = 2;
}

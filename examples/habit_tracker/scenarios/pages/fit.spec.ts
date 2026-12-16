// Every page of the habit tracker at a small phone's width and at a desktop's (spec.md, section (b), row "Platform";
// task 253). The spec names no width, so the numbers are this check's: 360px is the narrowest common phone and so the
// hardest case, 1280px is a desktop, and 44px is big enough to tap.
import { execFileSync } from 'node:child_process';
import { mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { expect, type Page } from '@playwright/test';
import { test } from '../steps/fixtures';
import { daysAfter, dayOf } from '../steps/parameters';
import { PRODUCT_DIR, UserApi, type Product } from '../steps/product';
import { ArchivedScreen, HistoryScreen, SignInScreen, TodayScreen } from '../steps/screens';

const PHONE = { width: 360, height: 800 };
const DESKTOP = { width: 1280, height: 800 };
const TAP_MIN = 44;

/** Where a run puts its pictures and its list. */
const OUT = join(
  execFileSync('git', ['rev-parse', '--show-toplevel'], { cwd: import.meta.dirname, encoding: 'utf8' }).trim(),
  'build',
  'pages',
  'habit_tracker',
);

type ProductPage = {
  /** The page's name in the names of its pictures and in the list. */
  name: string;
  path: string;
  signedIn: boolean;
  /** Opens the page at `path` and waits until it is shown. */
  open: (page: Page) => Promise<void>;
};

/** Every page of the product, once. "The list names every page of the build" compares it with the build both ways. */
const PAGES: ProductPage[] = [
  { name: 'sign-in', path: TodayScreen.path, signedIn: false, open: async (page) => void (await new SignInScreen(page).open()) },
  { name: 'today', path: TodayScreen.path, signedIn: true, open: async (page) => void (await new TodayScreen(page).open()) },
  {
    name: 'history',
    path: HistoryScreen.path,
    signedIn: true,
    open: async (page) => {
      await page.goto(HistoryScreen.path);
      await new HistoryScreen(page).expectShown();
    },
  },
  {
    name: 'archived',
    path: ArchivedScreen.path,
    signedIn: true,
    open: async (page) => {
      await page.goto(ArchivedScreen.path);
      const screen = new ArchivedScreen(page);
      await expect(screen.heading).toBeVisible();
      await expect(screen.list).toBeVisible();
    },
  },
  {
    name: 'settings',
    path: '/settings',
    signedIn: true,
    open: async (page) => {
      await page.goto('/settings');
      await expect(page.getByRole('heading', { level: 1, name: 'Settings', exact: true })).toBeVisible();
    },
  },
];

/**
 * The paths of the pages the product's build serves, read from the build `npm test` made (global-setup.ts): Next.js's
 * `app-path-routes-manifest.json` names each page file of the product's `app/` folder, ending `/page`, with its path.
 * Next.js's own pages, whose paths start with `/_`, are left out.
 */
function pathsOfBuild(webDir: string): string[] {
  const routes = JSON.parse(readFileSync(join(webDir, '.next', 'app-path-routes-manifest.json'), 'utf8')) as Record<
    string,
    string
  >;
  return Object.entries(routes)
    .filter(([file, path]) => file.endsWith('/page') && !path.startsWith('/_'))
    .map(([, path]) => path);
}

type TapTarget = { kind: string; name: string; width: number; height: number };

/**
 * Every button, link and form control the page shows whose box is under `min` px wide or high. A control with a label
 * is measured by the bigger of its own box and its label's, since a tap on the label works it too.
 */
function smallTapTargets(page: Page, min: number): Promise<TapTarget[]> {
  return page.evaluate((min) => {
    const box = (el: Element) => el.getBoundingClientRect();
    const shown = (el: Element) => {
      const rect = box(el);
      return rect.width > 0 && rect.height > 0 && getComputedStyle(el).visibility !== 'hidden' && !el.closest('[inert]');
    };
    const nameOf = (el: Element): string => {
      const labelledBy = el.getAttribute('aria-labelledby');
      const labels = 'labels' in el ? [...((el as HTMLInputElement).labels ?? [])] : [];
      const name =
        el.getAttribute('aria-label') ||
        (labelledBy ? labelledBy.split(/\s+/).map((id) => document.getElementById(id)?.textContent ?? '').join(' ') : '') ||
        labels.map((l) => l.textContent ?? '').join(' ') ||
        (el as HTMLElement).innerText ||
        el.getAttribute('title') ||
        el.getAttribute('placeholder') ||
        '';
      return name.replace(/\s+/g, ' ').trim();
    };
    const kindOf = (el: Element): string => {
      const role = el.getAttribute('role');
      if (role) return role;
      if (el instanceof HTMLAnchorElement) return 'link';
      if (el instanceof HTMLInputElement) return el.type === 'text' ? 'text field' : el.type;
      return el.tagName.toLowerCase();
    };
    const controls = document.querySelectorAll(
      'a[href], button, input:not([type="hidden"]), select, textarea, [role="button"], [role="link"]',
    );
    return [...controls].filter(shown).flatMap((el) => {
      const labels = 'labels' in el ? [...((el as HTMLInputElement).labels ?? [])].filter(shown) : [];
      const [biggest] = [el, ...labels].map(box).sort((a, b) => b.width * b.height - a.width * a.height);
      const width = Math.round(biggest.width);
      const height = Math.round(biggest.height);
      return width < min || height < min ? [{ kind: kindOf(el), name: nameOf(el), width, height }] : [];
    });
  }, min);
}

/**
 * The page's targets as lines, those of one kind and one size together, with their count and the names of the first
 * three. A group's later names are left out on purpose: the history view's 180 day marks would fill one line, and every
 * control is still counted with its size.
 */
function linesOf(targets: TapTarget[]): string[] {
  const groups = new Map<string, TapTarget[]>();
  for (const t of targets) {
    const key = `${t.kind} ${t.width}x${t.height}`;
    groups.set(key, [...(groups.get(key) ?? []), t]);
  }
  return [...groups].map(([key, group]) => {
    const names = group.slice(0, 3).map((t) => `"${t.name}"`).join(', ');
    const more = group.length > 3 ? ` and ${group.length - 3} more` : '';
    return `  ${key} px, ${group.length}: ${names}${more}`;
  });
}

/** Signs the browser in with Google and gives the account two habits with some days done, and one archived habit. */
async function signInWithSomeHabits(page: Page, product: Product): Promise<void> {
  await product.confirmGoogleAccount({ email: 'ana@example.com', name: 'Ana' });
  await (await new SignInScreen(page).open()).signInWithGoogle();
  const api = new UserApi(page.context().request, product.url);
  await api.createHabit('Old habit', 'red');
  await api.archive('Old habit');
  await api.createHabit('Walk 20 minutes', 'blue');
  await api.createHabit('Read 10 pages');
  await api.createCategory('health');
  await api.setCategories(await api.habitId('Walk 20 minutes'), ['health']);
  const today = dayOf((await api.today()).today);
  for (const back of [0, 1, 2, 4, 5, 9, 30, 31]) await api.setDoneOn('Read 10 pages', daysAfter(today, -back).iso, true);
  for (const back of [1, 2, 3, 12]) await api.setDoneOn('Walk 20 minutes', daysAfter(today, -back).iso, true);
}

test.skip(!!process.env.LIVE_URL, 'Left out on the live product: it reads the local build and signs in through the stand-in for Google.');

test('The list names every page of the build', () => {
  const built = pathsOfBuild(PRODUCT_DIR);
  const listed = PAGES.map((p) => p.path);
  expect(built.filter((path) => !listed.includes(path)), 'pages of the build that PAGES lacks').toEqual([]);
  expect([...new Set(listed)].filter((path) => !built.includes(path)), 'pages in PAGES that the build lacks').toEqual([]);
});

test('Every page fits 360px wide, and is pictured at 360px and 1280px', async ({ page, product }) => {
  rmSync(OUT, { recursive: true, force: true });
  mkdirSync(OUT, { recursive: true });
  await product.actForFixedUser(false);
  const report = [`Tap targets under ${TAP_MIN}px wide or high at ${PHONE.width}px wide, per page (scenarios/pages/fit.spec.ts).`];

  // The browser starts as a visitor; the first page of a signed-in user signs it in, so a visitor's pages come first.
  for (const productPage of [...PAGES].sort((a, b) => Number(a.signedIn) - Number(b.signedIn))) {
    if (productPage.signedIn && !(await isSignedIn(page, product))) await signInWithSomeHabits(page, product);

    await page.setViewportSize(PHONE);
    await productPage.open(page);
    const width = await page.evaluate(() => document.documentElement.scrollWidth);
    expect.soft(width, `${productPage.name} (${productPage.path}) scrolls sideways at ${PHONE.width}px wide`).toBeLessThanOrEqual(
      PHONE.width,
    );
    const targets = await smallTapTargets(page, TAP_MIN);
    report.push(`${productPage.name} (${productPage.path}): ${targets.length === 0 ? 'none' : `${targets.length}`}`, ...linesOf(targets));
    await page.screenshot({ path: join(OUT, `${productPage.name}-${PHONE.width}.png`), fullPage: true });

    await page.setViewportSize(DESKTOP);
    await productPage.open(page);
    await page.screenshot({ path: join(OUT, `${productPage.name}-${DESKTOP.width}.png`), fullPage: true });
  }

  writeFileSync(join(OUT, 'small-tap-targets.txt'), `${report.join('\n')}\n`);
  console.log(`Pictures and the list of small tap targets of this run: ${OUT}`);
});

async function isSignedIn(page: Page, product: Product): Promise<boolean> {
  return (await new UserApi(page.context().request, product.url).todayStatus()) === 200;
}

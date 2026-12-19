import { spawn, execFileSync } from 'node:child_process';
import { existsSync, readFileSync, readdirSync, rmSync } from 'node:fs';
import { createServer } from 'node:net';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import type { APIRequestContext } from '@playwright/test';
import type { HabitColour, OnTap } from './screens';

/** A category the user can choose, as the HTTP API gives it (test-handover.md, "Categories"). */
export type Category = { name: string; readyMade: boolean };

/** How a habit is tracked, as the HTTP API writes it (test-handover.md, "Tracking by count and by measure"). */
export type Tracking =
  | { mode: 'yes-or-no' }
  | { mode: 'count'; goal: number; onTap: OnTap }
  | { mode: 'measure'; goal: number; unit: string };

/**
 * What `GET /api/today` answers (test-handover.md): the signed-in user's address, today in the account's time zone,
 * each habit's last 7 days and the names of the categories it is in, and every category the user can choose, in the
 * order of the form's group "Categories".
 */
export type Today = {
  email: string | null;
  today: string;
  timeZone: string;
  habits: {
    id: string;
    name: string;
    colour: string;
    icon: string;
    tracking: Tracking;
    days: DayState[];
    categories: string[];
  }[];
  categories: Category[];
};

/** A habit's day as the HTTP API gives it; a yes-or-no habit's has no `amount`. */
export type DayState = { date: string; done: boolean; amount?: number };

/**
 * The most days the product's clock may move on between two visits of a signed-in user with the sign-in still alive:
 * a sign-in ends 30 days after the last visit by the product's clock (test-handover.md, "Sign-in"), and two days are
 * kept as margin.
 */
export const CLOCK_MAY_MOVE_ON_DAYS = 28;

/** The most active habits an account on the free version can have (spec.md, rule 8). */
const FREE_ACTIVE_HABITS = 3;

/**
 * What a user has, as `GET /api/payment` answers it. A user who has just paid can still be `free`: test-handover.md,
 * "The payment being confirmed", says from when they are `confirming`.
 */
export type Version = 'free' | 'confirming' | 'full';

/** `GET /api/payment`; `fullUntil` is the last day, `YYYY-MM-DD`, of a cancelled subscription, and null otherwise. */
export type Payment = { version: Version; fullUntil: string | null };

/** A Google account the stand-in for Google confirms (test-handover.md, "Signing in with Google"). */
export type GoogleAccount = { email: string; name: string };

/** An email the stand-in for the email service delivered (test-handover.md, "Reading the emails sent"). */
export type Email = { to: string; subject: string; text: string };

/**
 * The product under test, with its test switches and its stand-ins for Google, the email service and Stripe, reached
 * over the HTTP API test-handover.md gives. They act for no one, so they need no sign-in. `live` is true for the
 * deployed product, whose clock cannot move and which has no test switch and no stand-in (test-handover.md, "The live
 * product"): those requests answer 404 there, so step code leaves them out on the live product. What a user reads and
 * changes goes through `UserApi`.
 */
export class Product {
  constructor(
    readonly url: string,
    readonly live: boolean,
  ) {}

  async health(): Promise<number> {
    try {
      return (await fetch(new URL('/api/health', this.url))).status;
    } catch {
      return 0;
    }
  }

  async clock(): Promise<Date> {
    return new Date((await this.call<{ now: string }>('GET', '/api/test/clock')).now);
  }

  /** Puts the clock at an instant, where it stays until moved again. Local runs only. */
  async moveClock(to: Date): Promise<void> {
    await this.call('PUT', '/api/test/clock', { now: to.toISOString() });
  }

  /** While on, every check-in answers 503 and stores nothing. Local runs only. */
  async makeCheckInsFail(on: boolean): Promise<void> {
    await this.call('PUT', '/api/test/failing-check-ins', { on });
  }

  /** While off, a request from someone who is not signed in acts for no one, as on the live product. Local runs only. */
  async actForFixedUser(on: boolean): Promise<void> {
    await this.call('PUT', '/api/test/fixed-user', { on });
  }

  /** Makes every sign-in with Google from now on confirm `account`, or, with null, confirm none. Local runs only. */
  async confirmGoogleAccount(account: GoogleAccount | null): Promise<void> {
    await this.call('PUT', '/api/test/google', { account });
  }

  /**
   * Makes the stand-in for Stripe accept every payment from now on; on a fresh start it refuses them. Each pays for the
   * time until `paidUntil`, or for one whole month or year when it is not given. Local runs only.
   */
  async acceptPayments(paidUntil?: Date): Promise<void> {
    await this.call('PUT', '/api/test/stripe', { accepts: true, paidUntil: paidUntil?.toISOString() });
  }

  /** Makes the stand-in for Stripe refuse every payment from now on. Local runs only. */
  async refusePayments(): Promise<void> {
    await this.call('PUT', '/api/test/stripe', { accepts: false });
  }

  /**
   * Makes the stand-in for Stripe report what became of the subscription of the last payment it accepted, whoever paid
   * it; the product has taken the report once this returns. Local runs only.
   */
  async reportSubscription(subscription: 'lapsed' | 'cancelled'): Promise<void> {
    await this.call('POST', '/api/test/stripe/report', { subscription });
  }

  /** Every email sent since the product started, oldest first. Local runs only. */
  async emails(): Promise<Email[]> {
    return (await this.call<{ emails: Email[] }>('GET', '/api/test/emails')).emails;
  }

  private async call<T>(method: string, path: string, body?: unknown): Promise<T> {
    const response = await this.send(method, path, body);
    const text = await response.text();
    if (!response.ok) throw new Error(`${method} ${path} answered ${response.status}: ${text}`);
    return JSON.parse(text) as T;
  }

  private send(method: string, path: string, body?: unknown): Promise<Response> {
    return fetch(new URL(path, this.url), {
      method,
      headers: body === undefined ? undefined : { 'content-type': 'application/json' },
      body: body === undefined ? undefined : JSON.stringify(body),
    });
  }
}

/**
 * The HTTP API a user's Givens and the checks of Then steps go through, for what need not go through the page. It acts
 * for whoever the browser `request` belongs to is signed in as: the browser's cookies are the sign-in (test-handover.md,
 * "Through the HTTP API").
 */
export class UserApi {
  constructor(
    private readonly request: APIRequestContext,
    private readonly url: string,
  ) {}

  today(): Promise<Today> {
    return this.call('GET', '/api/today');
  }

  /** What `GET /api/today` answers this browser: 200 when it is signed in, 401 when it is not. */
  async todayStatus(): Promise<number> {
    return (await this.request.get(new URL('/api/today', this.url).href)).status();
  }

  async habitId(name: string): Promise<string> {
    const habit = (await this.today()).habits.find((h) => h.name === name);
    if (!habit) throw new Error(`The user has no habit named "${name}"`);
    return habit.id;
  }

  /** Marks a habit done or not done today, today being the server's. */
  async setDoneToday(name: string, done: boolean): Promise<void> {
    await this.setDoneTodayById(await this.habitId(name), done);
  }

  async setDoneTodayById(habitId: string, done: boolean): Promise<void> {
    const { today } = await this.today();
    await this.call('PUT', `/api/habits/${habitId}/days/${today}`, { done });
  }

  /** Marks a habit done or not done on `date`, `YYYY-MM-DD`, with the clock left at today. */
  async setDoneOn(name: string, date: string, done: boolean): Promise<void> {
    await this.call('PUT', `/api/habits/${await this.habitId(name)}/days/${date}`, { done });
  }

  /**
   * Tries to mark a habit done on `date` and gives back the answer's status: 200 once stored, 422 for a day older than
   * one year before today or after today, which stores nothing (test-handover.md, "The history view and past days").
   */
  async tryToMarkDone(name: string, date: string): Promise<number> {
    const path = `/api/habits/${await this.habitId(name)}/days/${date}`;
    return (await this.request.put(new URL(path, this.url).href, { data: { done: true } })).status();
  }

  /**
   * Creates a habit, which comes first in the list of today's habits. What a Given does not name is what the dialog
   * "New habit" holds before the user chooses: green, with the book, tracked as yes or no.
   */
  async createHabit(name: string, colour: HabitColour = 'green', tracking?: Tracking): Promise<void> {
    await this.call('POST', '/api/habits', { name, colour, icon: 'book', tracking });
  }

  /** How the count or the measure is tracked, and the amount it holds today and whether that makes today done. */
  async trackedHabit(name: string): Promise<{ tracking: Tracking; amountToday: number; doneToday: boolean }> {
    const habit = (await this.today()).habits.find((h) => h.name === name);
    if (!habit) throw new Error(`The user has no habit named "${name}"`);
    const today = habit.days.at(-1);
    return { tracking: habit.tracking, amountToday: amountOf(name, today), doneToday: today!.done };
  }

  /** Gives a count's or a measure's day, `YYYY-MM-DD`, an amount, 0 to clear it, with the clock left at today. */
  async setAmountOn(name: string, date: string, amount: number): Promise<void> {
    // The request must name the amount the day holds now, which the history ending on that day gives (test-handover.md,
    // "Tracking by count and by measure").
    const { habits } = await this.call<{ habits: Today['habits'] }>('GET', `/api/history?end=${date}`);
    const habit = habits.find((h) => h.name === name);
    if (!habit) throw new Error(`The user has no habit named "${name}"`);
    const was = amountOf(name, habit.days.find((day) => day.date === date));
    await this.call('PUT', `/api/habits/${habit.id}/days/${date}`, { amount, was });
  }

  async setAmountToday(name: string, amount: number): Promise<void> {
    await this.setAmountOn(name, (await this.today()).today, amount);
  }

  /** Archives the habit of the list of today's habits named `name`. */
  async archive(name: string): Promise<void> {
    await this.call('POST', `/api/habits/${await this.habitId(name)}/archive`);
  }

  async archivedHabits(): Promise<{ id: string; name: string }[]> {
    return (await this.call<{ habits: { id: string; name: string }[] }>('GET', '/api/habits/archived')).habits;
  }

  /** Restores the archived habit `name`; fails when the user has as many active habits as the free version allows. */
  async restore(name: string): Promise<void> {
    const habit = (await this.archivedHabits()).find((h) => h.name === name);
    if (!habit) throw new Error(`The user has no archived habit named "${name}"`);
    await this.call('POST', `/api/habits/${habit.id}/restore`);
  }

  /**
   * Creates a habit, marks it done on the dates `doneOn`, `YYYY-MM-DD`, and archives it. A habit is created active, so
   * when the user has as many active habits as the free version allows, one of them is archived meanwhile and then
   * restored, which puts it back in its place in the list (test-handover.md, "Editing, archiving, deleting and ordering
   * habits").
   */
  async createArchivedHabit(name: string, doneOn: string[] = []): Promise<void> {
    const active = (await this.today()).habits;
    const aside = active.length >= FREE_ACTIVE_HABITS ? active[0].name : undefined;
    if (aside !== undefined) await this.archive(aside);
    await this.createHabit(name);
    for (const date of doneOn) await this.setDoneOn(name, date, true);
    await this.archive(name);
    if (aside !== undefined) await this.restore(aside);
  }

  /**
   * Tries to delete the habit of the list of today's habits named `name`, and gives back the answer's status: 409 for a
   * habit that is not archived, which deletes nothing (test-handover.md, "Editing, archiving, deleting and ordering
   * habits").
   */
  async tryToDelete(name: string): Promise<number> {
    return this.status('DELETE', `/api/habits/${await this.habitId(name)}`);
  }

  /**
   * Sends `body` as an edit of the habit `habitId`, `PUT /api/habits/<id>` (test-handover.md, "Editing, archiving,
   * deleting and ordering habits"), and gives back the answer whatever it is: its status, and its body read as JSON, or
   * as text when it is not JSON.
   */
  async tryToEdit(habitId: string, body: unknown): Promise<{ status: number; body: unknown }> {
    const response = await this.request.put(new URL(`/api/habits/${habitId}`, this.url).href, { data: body });
    const text = await response.text();
    try {
      return { status: response.status(), body: JSON.parse(text) };
    } catch {
      return { status: response.status(), body: text };
    }
  }

  /** Creates the habits so that the list of today's habits shows them in the order given. */
  async createHabitsInOrder(names: string[]): Promise<void> {
    // A habit just created comes first (test-handover.md), so the last name is created first.
    for (const name of [...names].reverse()) await this.createHabit(name);
  }

  /** Creates the category, or picks the one its name already means (test-handover.md, "Categories"). */
  async createCategory(name: string): Promise<void> {
    await this.call('POST', '/api/categories', { name });
  }

  /** Puts the habit in exactly these categories, by their names, and takes it out of any other. */
  async setCategories(habitId: string, categories: string[]): Promise<void> {
    await this.call('PUT', `/api/habits/${habitId}/categories`, { categories });
  }

  payment(): Promise<Payment> {
    return this.call('GET', '/api/payment');
  }

  async version(): Promise<Version> {
    return (await this.payment()).version;
  }

  /** Pays by the month; fails when the stand-in for Stripe, which must accept payments, left the user without the full version. */
  async payForFullVersion(): Promise<void> {
    const { paymentPage } = await this.call<{ paymentPage: string }>('POST', '/api/payment', { period: 'month' });
    await this.request.post(new URL(paymentPage, this.url).href);
    const version = await this.version();
    if (version !== 'full') throw new Error(`The user paid for the full version, and the product says "${version}"`);
  }

  async setTimeZone(timeZone: string): Promise<void> {
    await this.call('PUT', '/api/account', { timeZone });
  }

  private async call<T>(method: string, path: string, body?: unknown): Promise<T> {
    const response = await this.request.fetch(new URL(path, this.url).href, { method, data: body });
    const text = await response.text();
    if (!response.ok()) throw new Error(`${method} ${path} answered ${response.status()}: ${text}`);
    return JSON.parse(text) as T;
  }

  private async status(method: string, path: string, body?: unknown): Promise<number> {
    return (await this.request.fetch(new URL(path, this.url).href, { method, data: body })).status();
  }
}

function amountOf(habit: string, day: DayState | undefined): number {
  if (day?.amount === undefined) throw new Error(`The HTTP API gives no amount for "${habit}" on that day`);
  return day.amount;
}

/**
 * The deployed product at `url`. Fails as "down", not as failing scenarios, when its health check does not answer
 * 200 (test-handover.md, rules for a test run, rule 1).
 */
export async function liveProduct(url: string): Promise<Product> {
  const product = new Product(url, true);
  const status = await product.health();
  if (status !== 200) throw new Error(`The live product at ${url} is down: GET /api/health answered ${status || 'nothing'}`);
  return product;
}

/** The product's own folder, beside this one; PRODUCT_DIR puts another copy in its place (before-slice.mjs). */
export const PRODUCT_DIR = process.env.PRODUCT_DIR ?? fileURLToPath(new URL('../../web', import.meta.url));

const UP_LINE = 'The habit tracker is up at';
const START_LIMIT_MS = 5 * 60_000;
const STOP_LIMIT_MS = 30_000;
/** Starts the build `npm run build` made, without building (test-handover.md, "Starting the product"). */
const START_BUILT = 'start:local:built';

/**
 * Builds the product in `webDir` once for a run, so that each `startLocalProduct` after it starts without building
 * (test-handover.md: "A test run builds once and starts many times"). Call it before the first start and never while a
 * product from `webDir` runs, since a build replaces the folder every running start reads. Does nothing when there is
 * no product at `webDir`, so each start fails as having none, nor for a copy of the product from before
 * `npm run start:local:built` existed, which builds at each start instead (before-slice.mjs on an older commit).
 */
export function buildLocalProduct(webDir: string): void {
  if (!existsSync(join(webDir, 'package.json'))) return;
  if (!startsBuilt(webDir)) {
    console.log(`The product at ${webDir} has no \`npm run ${START_BUILT}\`: each scenario's start builds it.`);
    return;
  }
  const began = Date.now();
  console.log(`Building the product once for this run: npm run build in ${webDir}`);
  execFileSync('npm', ['run', 'build'], { cwd: webDir, stdio: 'inherit' });
  console.log(`Built the product once for this run in ${((Date.now() - began) / 1000).toFixed(1)}s.`);
}

function startsBuilt(webDir: string): boolean {
  const { scripts } = JSON.parse(readFileSync(join(webDir, 'package.json'), 'utf8')) as { scripts?: object };
  return Object.hasOwn(scripts ?? {}, START_BUILT);
}

/**
 * Starts the product in `webDir`, built by `buildLocalProduct`, with `npm run start:local:built`, which makes a fresh
 * database on a Postgres server of its own (test-handover.md, "A fresh database"), and gives it back with a `stop`
 * that throws that database away. A copy of the product without that command starts with `npm run start:local`, which
 * builds first.
 */
export async function startLocalProduct(webDir: string): Promise<{ product: Product; stop: () => Promise<void> }> {
  if (!existsSync(join(webDir, 'package.json'))) throw new Error(`There is no product at ${webDir}`);
  const port = await freePort();
  const databasesBefore = new Set(throwawayDatabases());
  const command = spawn('npm', ['run', startsBuilt(webDir) ? START_BUILT : 'start:local'], {
    cwd: webDir,
    env: { ...process.env, PORT: String(port) },
    stdio: ['ignore', 'pipe', 'pipe'],
  });
  let output = '';
  const exited = new Promise<void>((resolve) => command.once('exit', () => resolve()));
  // This product's database folder, once its start has ended. Its server runs apart from the command, so the folder is
  // known only as the one that appeared while the product started; when several did, another habit tracker started at
  // the same time, and none is taken as this product's, so that run keeps its live database.
  let database: string | undefined;

  const stop = async () => {
    if (command.exitCode === null && command.signalCode === null) {
      command.kill('SIGTERM');
      const killed = setTimeout(() => command.kill('SIGKILL'), STOP_LIMIT_MS);
      await exited;
      clearTimeout(killed);
    }
    // Rule 3 of a test run (test-handover.md): no database of this run may remain once the product has stopped.
    if (!database || !existsSync(database)) return;
    console.warn(`The product left its database ${database} behind after it stopped; stopping it and deleting it.`);
    try {
      execFileSync('pg_ctl', ['--pgdata', join(database, 'data'), '--mode', 'immediate', 'stop'], { stdio: 'ignore' });
    } catch {
      // Its server had already stopped; the folder alone remains.
    }
    rmSync(database, { recursive: true, force: true });
  };

  const up = await new Promise<boolean>((resolve) => {
    const timer = setTimeout(() => resolve(false), START_LIMIT_MS);
    const read = (chunk: Buffer) => {
      output += chunk.toString();
      if (output.includes(UP_LINE)) {
        clearTimeout(timer);
        resolve(true);
      }
    };
    command.stdout.on('data', read);
    command.stderr.on('data', read);
    exited.then(() => {
      clearTimeout(timer);
      resolve(output.includes(UP_LINE));
    });
  });
  const appeared = throwawayDatabases().filter((f) => !databasesBefore.has(f));
  if (appeared.length === 1) database = appeared[0];
  else if (appeared.length > 1) {
    console.warn(`Databases ${appeared.join(', ')} appeared while the product started; none is deleted if left behind.`);
  }
  const product = new Product(`http://localhost:${port}`, false);
  const status = up ? await product.health() : 0;
  if (status !== 200) {
    await stop();
    throw new Error(
      `The product is down: ${up ? `GET /api/health answered ${status || 'nothing'}` : 'it never said it was up'}.\n` +
        output.slice(-3000),
    );
  }
  return { product, stop };
}

function throwawayDatabases(): string[] {
  // The product keeps each fresh database in /tmp/habit-pg-<random> (test-handover.md, rule 3).
  return readdirSync('/tmp')
    .filter((name) => name.startsWith('habit-pg-'))
    .map((name) => join('/tmp', name));
}

/**
 * A port the product can listen on and be reached at: free on all addresses and on 127.0.0.1. The one macOS picks for
 * port 0 may not be: another program's connection may use it, and it is then refused when asked for by number, or a
 * program, such as an editor, may hold it on 127.0.0.1 alone, where a request to localhost would reach that program.
 * The product's own tests, a package that shares no code with this one, keep a copy (../../web/tests/start-product.ts).
 */
export async function freePort(): Promise<number> {
  for (;;) {
    const port = await listenOnce(0);
    try {
      await listenOnce(port);
      return await listenOnce(port, '127.0.0.1');
    } catch (error) {
      if ((error as NodeJS.ErrnoException).code !== 'EADDRINUSE') throw error;
    }
  }
}

/** Listens for a moment on the port, one the system picks for 0, on `host` or else all addresses; gives its number. */
function listenOnce(port: number, host?: string): Promise<number> {
  return new Promise((resolve, reject) => {
    const probe = createServer();
    probe.once('error', reject);
    probe.listen(port, host, () => {
      const address = probe.address();
      probe.close(() => (typeof address === 'object' && address ? resolve(address.port) : reject(new Error('no port'))));
    });
  });
}

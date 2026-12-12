import { spawn, execFileSync } from 'node:child_process';
import { existsSync, readdirSync, rmSync } from 'node:fs';
import { createServer } from 'node:net';
import { join } from 'node:path';
import type { APIRequestContext } from '@playwright/test';

/**
 * What `GET /api/today` answers (test-handover.md): the signed-in user's address, today in the account's time zone and
 * each habit's last 7 days.
 */
export type Today = {
  email: string | null;
  today: string;
  timeZone: string;
  habits: { id: string; name: string; days: { date: string; done: boolean }[] }[];
};

/** A Google account the stand-in for Google confirms (test-handover.md, "Signing in with Google"). */
export type GoogleAccount = { email: string; name: string };

/** An email the stand-in for the email service delivered (test-handover.md, "Reading the emails sent"). */
export type Email = { to: string; subject: string; text: string };

/**
 * The product under test, with its test switches and its stand-ins for Google and the email service, reached over
 * the HTTP API test-handover.md gives. They act for no one, so they need no sign-in. `live` is true for the deployed
 * product, whose clock cannot move and which has no test switch and no stand-in (AD-5): those requests answer 404
 * there, so step code leaves them out on the live product. What a user reads and changes goes through `UserApi`.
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

  /**
   * Makes every account made from now on start with no habit, as on the live product, instead of with "Read"
   * (test-handover.md, "What a new account starts with"). Local runs only. A product that answers 404 has no such
   * switch: once the switch is gone (task 237) its new accounts start with no habit already; before slice 1 it had
   * none either, and a scenario that needs an empty account fails at its own step there. A 404 is warned of, because
   * on a product whose switch went missing new accounts keep "Read", and a later step fails on a duplicate or a count.
   */
  async startNewAccountsWithNoHabit(): Promise<void> {
    const response = await this.send('PUT', '/api/test/read-for-new-accounts', { on: false });
    if (response.status === 404) {
      console.warn(
        'PUT /api/test/read-for-new-accounts answered 404: this product has no switch for what a new account starts ' +
          'with. If its new accounts start with "Read", a step that expects an empty account, one "Read" or a count of ' +
          'habits fails because of this missing switch.',
      );
      return;
    }
    if (!response.ok) throw new Error(`PUT /api/test/read-for-new-accounts answered ${response.status}: ${await response.text()}`);
  }

  /** While off, a request from someone who is not signed in acts for no one, as on the live product. Local runs only. */
  async actForFixedUser(on: boolean): Promise<void> {
    await this.call('PUT', '/api/test/fixed-user', { on });
  }

  /** Makes every sign-in with Google from now on confirm `account`, or, with null, confirm none. Local runs only. */
  async confirmGoogleAccount(account: GoogleAccount | null): Promise<void> {
    await this.call('PUT', '/api/test/google', { account });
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
 * The HTTP API a user's Given goes through, for what need not go through the page. It acts for whoever the browser
 * `request` belongs to is signed in as: the browser's cookies are the sign-in (test-handover.md, "Through the HTTP API").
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

  /**
   * Creates a habit, which comes first in the list of today's habits. No Given names a look, so it is green with the
   * book: what the dialog "New habit" holds before the user chooses, and what a new account's "Read" had.
   */
  async createHabit(name: string): Promise<void> {
    await this.call('POST', '/api/habits', { name, colour: 'green', icon: 'book' });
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

const UP_LINE = 'The habit tracker is up at';
const START_LIMIT_MS = 5 * 60_000;
const STOP_LIMIT_MS = 30_000;

/**
 * Starts the product in `webDir` with `npm run start:local`, which makes a fresh database on a Postgres server of its
 * own (test-handover.md, "A fresh database"), and gives it back with a `stop` that throws that database away. One
 * product runs at a time on a checkout, since it builds into its own folder.
 */
export async function startLocalProduct(webDir: string): Promise<{ product: Product; stop: () => Promise<void> }> {
  if (!existsSync(join(webDir, 'package.json'))) throw new Error(`There is no product at ${webDir}`);
  const port = await freePort();
  const databasesBefore = new Set(throwawayDatabases());
  const command = spawn('npm', ['run', 'start:local'], {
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

function freePort(): Promise<number> {
  return new Promise((resolve, reject) => {
    const server = createServer();
    server.once('error', reject);
    server.listen(0, () => {
      const address = server.address();
      server.close(() => (typeof address === 'object' && address ? resolve(address.port) : reject(new Error('no port'))));
    });
  });
}

import { spawn, execFileSync } from 'node:child_process';
import { existsSync, readdirSync, rmSync } from 'node:fs';
import { createServer } from 'node:net';
import { join } from 'node:path';

/** What `GET /api/today` answers (test-handover.md): today in the account's time zone and each habit's last 7 days. */
export type Today = {
  today: string;
  timeZone: string;
  habits: { id: string; name: string; days: { date: string; done: boolean }[] }[];
};

/**
 * The product under test, reached over the HTTP API that test-handover.md gives for a Given that need not go through
 * the page. `live` is true for the deployed product, whose clock cannot move and which has no test switches (AD-5):
 * those requests answer 404 there, so step code leaves them out on the live product.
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

  today(): Promise<Today> {
    return this.call('GET', '/api/today');
  }

  async habitId(name: string): Promise<string> {
    const habit = (await this.today()).habits.find((h) => h.name === name);
    if (!habit) throw new Error(`The fixed user has no habit named "${name}"`);
    return habit.id;
  }

  /** Marks a habit done or not done today, today being the server's. */
  async setDoneToday(name: string, done: boolean): Promise<void> {
    const { today } = await this.today();
    await this.call('PUT', `/api/habits/${await this.habitId(name)}/days/${today}`, { done });
  }

  async setTimeZone(timeZone: string): Promise<void> {
    await this.call('PUT', '/api/account', { timeZone });
  }

  /** The instant the clock reads. Local runs only. */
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

  private async call<T>(method: string, path: string, body?: unknown): Promise<T> {
    const response = await fetch(new URL(path, this.url), {
      method,
      headers: body === undefined ? undefined : { 'content-type': 'application/json' },
      body: body === undefined ? undefined : JSON.stringify(body),
    });
    const text = await response.text();
    if (!response.ok) throw new Error(`${method} ${path} answered ${response.status}: ${text}`);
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

/**
 * Remembers the live account's time zone and each habit's state today, and gives back a function that puts them back,
 * so a live run leaves the owner's own check-in of today and his time zone as it found them. Check-ins of the day are
 * put back only while that day is still today: no other day can be written.
 */
export async function keepLiveState(product: Product): Promise<() => Promise<void>> {
  const before = await product.today();
  return async () => {
    await product.setTimeZone(before.timeZone);
    if ((await product.today()).today !== before.today) return;
    for (const habit of before.habits) {
      const doneBefore = habit.days.find((d) => d.date === before.today)?.done ?? false;
      await product.setDoneToday(habit.name, doneBefore);
    }
  };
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

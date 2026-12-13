import type { BrowserContext, Page } from '@playwright/test';
import { UserApi } from './product';
import { HistoryScreen, SignInScreen, TodayScreen, openHabitTracker } from './screens';

/**
 * The browser a scenario's visitor or user has the habit tracker open in: its tabs, the one they are looking at, and
 * its cookies, which are the sign-in. A tab is opened at the habit tracker only when a step first needs it, so a Given
 * that moves the clock or sets a check-in through the HTTP API comes before the page is loaded, as test-handover.md
 * asks.
 *
 * Its tabs are shown as `Screen`, the today screen with the checks the scenario's Then steps call; fixtures.ts names
 * that class, so this file depends on no slice's checks.
 */
export class HabitTracker<Screen extends TodayScreen = TodayScreen> {
  private tabs: Page[];
  private current: Page;
  /** The browsers this object started, which `close` closes; Playwright closes the scenario's own. */
  private readonly started: BrowserContext[] = [];

  constructor(
    private context: BrowserContext,
    firstTab: Page,
    private readonly url: string,
    private readonly screenKind: new (page: Page) => Screen,
  ) {
    this.tabs = [firstTab];
    this.current = firstTab;
  }

  /** The HTTP API, acting for whoever this browser is signed in as. */
  get api(): UserApi {
    return new UserApi(this.context.request, this.url);
  }

  async screen(): Promise<Screen> {
    return this.opened(this.current);
  }

  /**
   * The main screen in the tab the user is looking at: opened there when no page is open in it yet, and reached by the
   * link "Today" when it shows the history view.
   */
  async mainScreen(): Promise<Screen> {
    const page = await this.lookingAt();
    if (new URL(page.url()).pathname === HistoryScreen.path) await new HistoryScreen(page).openToday();
    return new this.screenKind(page);
  }

  /** The tab the visitor is looking at, as the sign-in screen; opened at `/` when no page is open in it yet. */
  async signInScreen(): Promise<SignInScreen> {
    const screen = new SignInScreen(this.current);
    return this.current.url() === 'about:blank' ? screen.open() : screen;
  }

  /** The tab the visitor or user is looking at, with the habit tracker opened in it if no page is open there yet. */
  async lookingAt(): Promise<Page> {
    if (this.current.url() === 'about:blank') await openHabitTracker(this.current);
    return this.current;
  }

  /** The user opens the habit tracker in the tab they are looking at, and sees whichever screen it shows them. */
  async open(url?: string): Promise<void> {
    await openHabitTracker(this.current, url);
  }

  async openTabs(count: number): Promise<Screen[]> {
    while (this.tabs.length < count) this.tabs.push(await this.context.newPage());
    return Promise.all(this.tabs.slice(0, count).map((tab) => this.opened(tab)));
  }

  /** The user turns to tab `n`, counted from 1, as it is now, without reloading it. */
  async useTab(n: number): Promise<Screen> {
    this.current = this.tabs[n - 1];
    return this.opened(this.current);
  }

  /** The user opens the habit tracker again, in a new tab, and looks at it from now on. */
  async openAgain(): Promise<Screen> {
    this.current = await this.context.newPage();
    this.tabs.push(this.current);
    return new this.screenKind(this.current).open();
  }

  /**
   * Opens a tab of its own, hands it to `use`, and closes it, whatever the tabs already open show. When `use` fails,
   * the tab stays open, so the failed scenario's screenshot shows it.
   */
  async inNewTab(use: (tab: Page) => Promise<void>): Promise<void> {
    const tab = await this.context.newPage();
    await use(tab);
    await tab.close();
  }

  /** Hands `look` the habit tracker as anyone opening it now, signed in as this browser is, would see it. */
  async lookAfresh(look: (screen: Screen) => Promise<void>): Promise<void> {
    await this.inNewTab(async (tab) => look(await new this.screenKind(tab).open()));
  }

  /** Signs this browser in with Google in a tab of its own, so the user's tabs stay unopened. */
  async signInWithGoogleAside(): Promise<void> {
    await this.inNewTab(async (tab) => {
      await (await new SignInScreen(tab).open()).signInWithGoogle();
      // Signed in only if the habit tracker, opened again, shows the today screen: the user's habits, or the invitation.
      await new TodayScreen(tab).open();
    });
  }

  /**
   * From now on the visitor uses a browser of their own whose time zone is `zone`, with no tab open and no cookies,
   * since a browser's time zone is set when it starts (test-handover.md, "The browser's time zone").
   */
  async useBrowserInTimeZone(zone: string): Promise<void> {
    const browser = this.context.browser();
    if (!browser) throw new Error('The scenario has no browser to start another of its kind from');
    this.context = await browser.newContext({ baseURL: this.url, timezoneId: zone });
    this.started.push(this.context);
    this.current = await this.context.newPage();
    this.tabs = [this.current];
  }

  openScreen(): Screen | undefined {
    return this.current.url() === 'about:blank' ? undefined : new this.screenKind(this.current);
  }

  async close(): Promise<void> {
    for (const context of this.started) await context.close();
  }

  private async opened(tab: Page): Promise<Screen> {
    const screen = new this.screenKind(tab);
    return tab.url() === 'about:blank' ? screen.open() : screen;
  }
}

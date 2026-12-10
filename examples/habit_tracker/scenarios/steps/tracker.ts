import type { BrowserContext, Page } from '@playwright/test';
import { TodayScreen } from './screens';

/**
 * The browser tabs a scenario's user has the habit tracker open in, and which one they are looking at. A tab is
 * opened at the habit tracker only when a step first needs it, so a Given that moves the clock or sets a check-in
 * through the HTTP API comes before the page is loaded, as test-handover.md asks.
 */
export class HabitTracker {
  private readonly tabs: Page[];
  private current: Page;

  constructor(
    private readonly context: BrowserContext,
    firstTab: Page,
  ) {
    this.tabs = [firstTab];
    this.current = firstTab;
  }

  /** The screen the user is looking at. */
  async screen(): Promise<TodayScreen> {
    return this.opened(this.current);
  }

  /** Has the user open the habit tracker in `count` tabs. */
  async openTabs(count: number): Promise<TodayScreen[]> {
    while (this.tabs.length < count) this.tabs.push(await this.context.newPage());
    return Promise.all(this.tabs.slice(0, count).map((tab) => this.opened(tab)));
  }

  /** The user turns to tab `n`, counted from 1, as it is now, without reloading it. */
  async useTab(n: number): Promise<TodayScreen> {
    this.current = this.tabs[n - 1];
    return this.opened(this.current);
  }

  /** The user opens the habit tracker again, in a new tab, and looks at it from now on. */
  async openAgain(): Promise<TodayScreen> {
    this.current = await this.context.newPage();
    this.tabs.push(this.current);
    return new TodayScreen(this.current).open();
  }

  /**
   * Opens the habit tracker in a tab of its own, hands it to `look`, and closes it: what anyone opening the habit
   * tracker now would see, whatever the tabs already open show. When `look` fails, the tab stays open, so the
   * failed scenario's screenshot shows it.
   */
  async lookAfresh(look: (screen: TodayScreen) => Promise<void>): Promise<void> {
    const tab = await this.context.newPage();
    await look(await new TodayScreen(tab).open());
    await tab.close();
  }

  /** The screen the user is looking at, if it is open already; else undefined. */
  openScreen(): TodayScreen | undefined {
    return this.current.url() === 'about:blank' ? undefined : new TodayScreen(this.current);
  }

  private async opened(tab: Page): Promise<TodayScreen> {
    const screen = new TodayScreen(tab);
    return tab.url() === 'about:blank' ? screen.open() : screen;
  }
}

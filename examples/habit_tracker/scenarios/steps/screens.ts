import { expect, type Page } from '@playwright/test';

/**
 * Every name the today screen shows, as test-handover.md ("Check-in for today") gives them and the page's
 * accessibility tree shows them: the one place step code takes them from, so a renamed control is one edit here.
 */
const todayNames = {
  habitsList: "Today's habits",
  doneToday: 'Done today',
  notDoneToday: 'Not done today',
  lastSevenDays: (habit: string) => `${habit}, the last 7 days`,
  dayInLastSevenDays: (dayText: string, done: boolean) => `${dayText}: ${done ? 'done' : 'not done'}`,
  timeZoneField: 'Time zone',
  saveTimeZone: 'Save time zone',
  checkInNotSaved: 'The check-in was not saved. Please try again.',
};

/** The page at `/`: the list of today's habits, each habit's last 7 days, and the account's time zone. */
export class TodayScreen {
  static readonly path = '/';

  constructor(readonly page: Page) {}

  async open(): Promise<this> {
    await this.page.goto(TodayScreen.path);
    await expect(this.habitsList).toBeVisible();
    return this;
  }

  /** The day the screen shows as today, as its heading reads, e.g. "Monday 2 March 2026". */
  async shownDay(): Promise<string> {
    return (await this.page.getByRole('heading', { level: 1 }).innerText()).trim();
  }

  async expectDoneToday(habit: string, done: boolean): Promise<void> {
    const item = this.habitItem(habit);
    await expect(item.getByRole('button', { name: habit, exact: true, pressed: done })).toBeVisible();
    await expect(item.getByText(done ? todayNames.doneToday : todayNames.notDoneToday, { exact: true })).toBeVisible();
  }

  async expectDoneOn(habit: string, dayText: string, done: boolean): Promise<void> {
    const lastSevenDays = this.page.getByRole('list', { name: todayNames.lastSevenDays(habit), exact: true });
    await expect(lastSevenDays.getByText(todayNames.dayInLastSevenDays(dayText, done), { exact: true })).toBeVisible();
  }

  /**
   * Taps the habit and waits for the server's answer. The page shows a tap's result only once the server has
   * answered, and keeps the button disabled until then (test-handover.md): so the answer has come when the button
   * is enabled again and either the habit's state has flipped or a status message says why it did not.
   */
  async tap(habit: string): Promise<void> {
    const item = this.habitItem(habit);
    const button = item.getByRole('button', { name: habit, exact: true });
    const wasDone = (await item.getByRole('button', { name: habit, exact: true, pressed: true }).count()) === 1;
    await button.click();
    await expect(async () => {
      const flipped = (await item.getByRole('button', { name: habit, exact: true, pressed: !wasDone }).count()) === 1;
      const message = (await this.status.innerText()).trim();
      expect(flipped || message !== '', 'the tap was answered').toBe(true);
    }).toPass();
    await expect(button).toBeEnabled();
  }

  async expectCheckInNotSavedMessage(): Promise<void> {
    await expect(this.status).toHaveText(todayNames.checkInNotSaved);
  }

  /** Waits, with no action on the page, for the status message to be gone. */
  async expectMessageGoesAway(within: number): Promise<void> {
    await expect(this.status).toHaveText(/^\s*$/, { timeout: within });
  }

  async changeTimeZone(zone: string): Promise<void> {
    await this.timeZoneField.selectOption(zone);
    await this.page.getByRole('button', { name: todayNames.saveTimeZone, exact: true }).click();
  }

  async shownTimeZone(): Promise<string> {
    return this.timeZoneField.inputValue();
  }

  private get habitsList() {
    return this.page.getByRole('list', { name: todayNames.habitsList, exact: true });
  }

  private habitItem(habit: string) {
    return this.habitsList
      .getByRole('listitem')
      .filter({ has: this.page.getByRole('button', { name: habit, exact: true }) });
  }

  private get status() {
    return this.page.getByRole('status');
  }

  private get timeZoneField() {
    return this.page.getByRole('combobox', { name: todayNames.timeZoneField, exact: true });
  }
}

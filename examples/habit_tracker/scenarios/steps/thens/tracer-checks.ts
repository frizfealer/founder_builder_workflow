// The checks the tracer's Then steps call (thens/tracer.ts), moved here from screens.ts by task 225 with their text
// unchanged. This folder is append-only (.claude/skills/manage/protected-paths.txt): a later slice adds a file of its
// own and changes nothing here, so what the tracer's scenarios promise stays as the tracer wrote it.
import { expect, type Locator } from '@playwright/test';
import { TodayScreen, todayNames } from '../screens';

/** The today screen with the tracer's checks of what it shows; the habit tracker's tabs are of this kind. */
export class TodayChecks extends TodayScreen {
  async expectDoneToday(habit: string, done: boolean): Promise<void> {
    const item = this.habitItem(habit);
    await expect(item.getByRole('button', { name: habit, exact: true, pressed: done })).toBeVisible();
    await expect(item.getByText(done ? todayNames.doneToday : todayNames.notDoneToday, { exact: true })).toBeVisible();
  }

  /**
   * A day among the main screen's last 7 days is read there. Any other day is read from the history view, stepped back
   * until the day's button shows; a day the history view does not show, a future day or one older than one year,
   * counts as not done (owner, 2026-12-13, task 238).
   */
  async expectDoneOn(habit: string, dayText: string, done: boolean): Promise<void> {
    const lastSevenDays = this.page.getByRole('list', { name: todayNames.lastSevenDays(habit), exact: true });
    await expect(lastSevenDays).toBeVisible();
    const inLastSevenDays = lastSevenDays.getByText(new RegExp(`^${dayText}: (?:not )?done$`));
    if ((await inLastSevenDays.count()) > 0) {
      await expect(lastSevenDays.getByText(todayNames.dayInLastSevenDays(dayText, done), { exact: true })).toBeVisible();
      return;
    }
    const row = await this.historyRowShowing(habit, dayText);
    if (row) {
      const day = row.getByRole('button', { name: `${habit}, ${dayText}`, exact: true, pressed: done });
      await expect(day).toHaveCount(1);
    } else {
      expect(done, `${dayText} is not shown in the history view, so "${habit}" is not done on it`).toBe(false);
    }
  }

  /** Opens the history view from the main screen and steps back until `dayText` is shown in the habit's row. */
  private async historyRowShowing(habit: string, dayText: string): Promise<Locator | undefined> {
    await this.page.getByRole('link', { name: 'History', exact: true }).click();
    await expect(this.page.getByRole('heading', { level: 1, name: 'History' })).toBeVisible();
    const row = this.page.getByRole('group', { name: habit, exact: true });
    await expect(row).toBeVisible();
    const day = row.getByRole('button', { name: `${habit}, ${dayText}`, exact: true });
    const earlier = this.page.getByRole('button', { name: 'Earlier 90 days', exact: true });
    const daysShown = this.page.getByText(/\d{1,2} [A-Z][a-z]+ \d{4} to \d{1,2} [A-Z][a-z]+ \d{4}/).first();
    for (;;) {
      if ((await day.count()) > 0) return row;
      // "Earlier 90 days" is disabled on the earliest page, and for a moment while a step waits for the server.
      const canStepBack = await expect(earlier).toBeEnabled({ timeout: 2_000 }).then(() => true, () => false);
      if (!canStepBack) return undefined;
      const before = await daysShown.textContent();
      await earlier.click();
      await expect(daysShown).not.toHaveText(before ?? '');
    }
  }

  async expectCheckInNotSavedMessage(): Promise<void> {
    await expect(this.status).toHaveText(todayNames.checkInNotSaved);
  }

  async expectMessageGoesAway(within: number): Promise<void> {
    await expect(this.status).toHaveText(/^\s*$/, { timeout: within });
  }
}

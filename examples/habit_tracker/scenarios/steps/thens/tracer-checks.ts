// The checks the tracer's Then steps call (thens/tracer.ts), moved here from screens.ts by task 225 with their text
// unchanged. This folder is append-only (.claude/skills/manage/protected-paths.txt): a later slice adds a file of its
// own and changes nothing here, so what the tracer's scenarios promise stays as the tracer wrote it.
import { expect } from '@playwright/test';
import { TodayScreen, todayNames } from '../screens';

/** The today screen with the tracer's checks of what it shows; the habit tracker's tabs are of this kind. */
export class TodayChecks extends TodayScreen {
  async expectDoneToday(habit: string, done: boolean): Promise<void> {
    const item = this.habitItem(habit);
    await expect(item.getByRole('button', { name: habit, exact: true, pressed: done })).toBeVisible();
    await expect(item.getByText(done ? todayNames.doneToday : todayNames.notDoneToday, { exact: true })).toBeVisible();
  }

  async expectDoneOn(habit: string, dayText: string, done: boolean): Promise<void> {
    const lastSevenDays = this.page.getByRole('list', { name: todayNames.lastSevenDays(habit), exact: true });
    await expect(lastSevenDays.getByText(todayNames.dayInLastSevenDays(dayText, done), { exact: true })).toBeVisible();
  }

  async expectCheckInNotSavedMessage(): Promise<void> {
    await expect(this.status).toHaveText(todayNames.checkInNotSaved);
  }

  async expectMessageGoesAway(within: number): Promise<void> {
    await expect(this.status).toHaveText(/^\s*$/, { timeout: within });
  }
}

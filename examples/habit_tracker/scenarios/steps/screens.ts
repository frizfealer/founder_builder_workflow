import { expect, type Page } from '@playwright/test';

/**
 * Every name the today screen shows, as test-handover.md ("Check-in for today", "Creating habits and the main screen",
 * and "Sign-in" for the signed-in line) gives them and the page's accessibility tree shows them: the one place step
 * code takes them from, so a renamed control is one edit here.
 */
export const todayNames = {
  habitsList: "Today's habits",
  newHabit: 'New habit',
  invitation: 'Start your first habit',
  doneToday: 'Done today',
  notDoneToday: 'Not done today',
  lastSevenDays: (habit: string) => `${habit}, the last 7 days`,
  dayInLastSevenDays: (dayText: string, done: boolean) => `${dayText}: ${done ? 'done' : 'not done'}`,
  timeZoneField: 'Time zone',
  saveTimeZone: 'Save time zone',
  checkInNotSaved: 'The check-in was not saved. Please try again.',
  signedInAs: (email: string) => `Signed in as ${email}`,
  signOut: 'Sign out',
};

/** Every name the dialog "New habit" shows, as test-handover.md ("Creating a habit through the page") gives them. */
export const newHabitNames = {
  dialog: 'New habit',
  nameField: 'Name',
  colourGroup: 'Colour',
  iconGroup: 'Icon',
  create: 'Create',
};

/**
 * The six colours of a habit, as a sentence names them: the name of the colour's radio button in the dialog "New
 * habit", and the computed `border-color` of the habit's round button, where the page shows the colour
 * (test-handover.md, "A habit's colour").
 */
export const habitColours = {
  green: { radio: 'Green', border: 'rgb(76, 138, 90)' },
  blue: { radio: 'Blue', border: 'rgb(79, 91, 166)' },
  teal: { radio: 'Teal', border: 'rgb(44, 120, 150)' },
  yellow: { radio: 'Yellow', border: 'rgb(176, 111, 36)' },
  red: { radio: 'Red', border: 'rgb(169, 71, 58)' },
  purple: { radio: 'Purple', border: 'rgb(134, 73, 127)' },
};
export type HabitColour = keyof typeof habitColours;

/**
 * The twelve icons of our own, by the thing a sentence names ("the icon of a book"), with their label: the name of the
 * icon's image in a habit's list item and of its radio button in the dialog "New habit" (test-handover.md, "A habit's
 * icon").
 */
export const habitIcons = {
  book: 'Book',
  shoe: 'Shoe',
  'glass of water': 'Glass of water',
  bed: 'Bed',
  dumbbell: 'Dumbbell',
  apple: 'Apple',
  pen: 'Pen',
  'music note': 'Music note',
  leaf: 'Leaf',
  sun: 'Sun',
  heart: 'Heart',
  pill: 'Pill',
};
export type HabitIcon = keyof typeof habitIcons;

/** Every name the sign-in screen shows, as test-handover.md ("Sign-in") gives them. */
export const signInNames = {
  heading: 'Sign in',
  withGoogle: 'Sign in with Google',
  emailAddressField: 'Email address',
  emailMeALink: 'Email me a sign-in link',
};

/**
 * Opens `url` (the habit tracker's `/` unless a sign-in link is given), which ends at `/`, and waits until it shows
 * one of its two screens: the today screen to someone signed in, the sign-in screen to anyone else.
 */
export async function openHabitTracker(page: Page, url = TodayScreen.path): Promise<void> {
  await page.goto(url);
  await expect(new TodayScreen(page).shown.or(new SignInScreen(page).heading)).toBeVisible();
}

/** What a try to create a habit through the dialog "New habit" came to: created, or refused with the alert's text. */
export type CreateOutcome = { created: true } | { created: false; alert: string };

/**
 * The page at `/` for someone signed in: the list of today's habits, each habit's last 7 days, or, with no habit, the
 * invitation to create one; the button "New habit"; the account's time zone, and the signed-in line with "Sign out".
 * Checks of what it shows are in `thens/`.
 */
export class TodayScreen {
  static readonly path = '/';

  constructor(readonly page: Page) {}

  async open(): Promise<this> {
    await this.page.goto(TodayScreen.path);
    await expect(this.shown).toBeVisible();
    return this;
  }

  /**
   * Creates a habit through the dialog "New habit", choosing a colour and an icon only when given, and waits for the
   * server's answer: the dialog closes once the habit is created, and stays open with an alert saying why when it is
   * refused (test-handover.md, "Creating a habit through the page").
   */
  async tryToCreateHabit(name: string, look: { colour?: HabitColour; icon?: HabitIcon } = {}): Promise<CreateOutcome> {
    await this.newHabitButton.click();
    const dialog = this.page.getByRole('dialog', { name: newHabitNames.dialog, exact: true });
    await dialog.getByRole('textbox', { name: newHabitNames.nameField, exact: true }).fill(name);
    if (look.colour) {
      await dialog
        .getByRole('group', { name: newHabitNames.colourGroup, exact: true })
        .getByRole('radio', { name: habitColours[look.colour].radio, exact: true })
        .check();
    }
    if (look.icon) {
      await dialog
        .getByRole('group', { name: newHabitNames.iconGroup, exact: true })
        .getByRole('radio', { name: habitIcons[look.icon], exact: true })
        .check();
    }
    await dialog.getByRole('button', { name: newHabitNames.create, exact: true }).click();
    const alert = dialog.getByRole('alert').filter({ hasText: /\S/ });
    await expect(async () => {
      const closed = !(await dialog.isVisible());
      expect(closed || (await alert.isVisible()), 'the dialog closed or shows why the habit was not created').toBe(true);
    }).toPass();
    return (await dialog.isVisible()) ? { created: false, alert: (await alert.innerText()).trim() } : { created: true };
  }

  /** The day the screen shows as today, as its heading reads, e.g. "Monday 2 March". */
  async shownDay(): Promise<string> {
    return (await this.page.getByRole('heading', { level: 1 }).innerText()).trim();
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

  async changeTimeZone(zone: string): Promise<void> {
    await this.timeZoneField.selectOption(zone);
    await this.page.getByRole('button', { name: todayNames.saveTimeZone, exact: true }).click();
  }

  async shownTimeZone(): Promise<string> {
    return this.timeZoneField.inputValue();
  }

  /** Clicks "Sign out" and waits for the sign-in screen, which the product shows once the sign-in has ended. */
  async signOut(): Promise<void> {
    await this.signOutButton.click();
    await expect(new SignInScreen(this.page).heading).toBeVisible();
  }

  /** The today screen is shown: the list of today's habits, or, when the account has no habit, the invitation. */
  get shown() {
    return this.habitsList.or(this.invitation);
  }

  get habitsList() {
    return this.page.getByRole('list', { name: todayNames.habitsList, exact: true });
  }

  /**
   * The items of the list of today's habits, one per habit, in the list's order. An item is told from the items of the
   * lists inside it ("<name>, the last 7 days") by its round button, which those have none of.
   */
  get habitItems() {
    return this.habitsList.getByRole('listitem').filter({ has: this.page.getByRole('button') });
  }

  /** The invitation to create a first habit, a region named by its heading, shown when the account has no habit. */
  get invitation() {
    return this.page.getByRole('region', { name: todayNames.invitation, exact: true });
  }

  get newHabitButton() {
    return this.page.getByRole('button', { name: todayNames.newHabit, exact: true });
  }

  habitItem(habit: string) {
    return this.habitsList
      .getByRole('listitem')
      .filter({ has: this.page.getByRole('button', { name: habit, exact: true }) });
  }

  get status() {
    return this.page.getByRole('status');
  }

  get timeZoneField() {
    return this.page.getByRole('combobox', { name: todayNames.timeZoneField, exact: true });
  }

  /** The signed-in line; its element also holds the "Sign out" button, so its text is matched as a part. */
  signedInAs(email: string) {
    return this.page.getByText(todayNames.signedInAs(email));
  }

  get signOutButton() {
    return this.page.getByRole('button', { name: todayNames.signOut, exact: true });
  }
}

/** The page at `/` for a visitor who is not signed in: the two ways to sign in and a status line. */
export class SignInScreen {
  constructor(readonly page: Page) {}

  /** Opens `/` and waits for the sign-in screen, which a visitor who is not signed in sees there. */
  async open(): Promise<this> {
    await this.page.goto(TodayScreen.path);
    await expect(this.heading).toBeVisible();
    return this;
  }

  /**
   * Clicks "Sign in with Google" and waits for the stand-in's answer: the browser comes back to `/`, signed in, or to
   * this screen with a message saying why not (test-handover.md, "Signing in with Google").
   */
  async signInWithGoogle(): Promise<void> {
    await this.withGoogleButton.click();
    await expect(new TodayScreen(this.page).shown.or(this.message)).toBeVisible();
  }

  /** Asks for a sign-in link to `email` and waits for the status line to say it was sent, or why it was not. */
  async askForLink(email: string): Promise<void> {
    await this.emailAddressField.fill(email);
    await this.emailMeALinkButton.click();
    await expect(this.message).toBeVisible();
  }

  get heading() {
    return this.page.getByRole('heading', { name: signInNames.heading, exact: true });
  }

  get withGoogleButton() {
    return this.page.getByRole('button', { name: signInNames.withGoogle, exact: true });
  }

  get emailAddressField() {
    return this.page.getByRole('textbox', { name: signInNames.emailAddressField, exact: true });
  }

  get emailMeALinkButton() {
    return this.page.getByRole('button', { name: signInNames.emailMeALink, exact: true });
  }

  /** The status line once it holds a message; empty, it matches nothing. */
  private get message() {
    return this.page.getByRole('status').filter({ hasText: /\S/ });
  }
}

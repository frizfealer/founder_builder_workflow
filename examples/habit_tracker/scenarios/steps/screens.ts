import { expect, type Locator, type Page } from '@playwright/test';

/**
 * Every name the today screen shows, as test-handover.md ("Check-in for today", "Creating habits and the main screen",
 * "Editing, archiving, deleting and ordering habits", "The free limit, the offer to pay and Settings" for the link
 * "Settings", and "Sign-in" for the signed-in line) gives them and the page's accessibility tree shows them: the one
 * place step code takes them from, so a renamed control is one edit here.
 */
export const todayNames = {
  habitsList: "Today's habits",
  newHabit: 'New habit',
  archivedHabits: 'Archived habits',
  settings: 'Settings',
  /** The button seen as "Edit" in the habit's list item, which opens the dialog "Edit habit". */
  edit: (habit: string) => `Edit ${habit}`,
  /** The handle at the left of the habit's list item, by which it is dragged or moved with the arrow keys. */
  move: (habit: string) => `Move ${habit}`,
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
  history: 'History',
  /**
   * The line under a habit's name that gives its current and best streak, found by its text as a screen reader reads
   * it, a current streak of 0 included (test-handover.md, "Streaks"). Which number is which is read in
   * `thens/streaks.ts`, not here.
   */
  streakLine: /\d+ days? in a row, best run \d+$/,
  /**
   * The group of radio buttons above the list that chooses the habits it shows: "All", then one per category some habit
   * of the list is in, named by the category's name (test-handover.md, "Choosing a category through the page").
   */
  categoryFilter: 'Filter by category',
  /** The text in the list item of a habit that is read-only (test-handover.md, "Reading a habit as working or read-only"). */
  readOnly: 'Read-only',
  /**
   * Today's amount beside the goal in the list item of a count or a measure, as `3 of 8` or `5.25 of 10 km`. Which
   * part is which is read in `thens/count-measure.ts`, not here.
   */
  amountLine: /^\d\S* of \d/,
  partlyFilled: 'Partly filled today',
  /** The buttons that open the amount editor for today, by what the editor asks for: a count's total, a measure's amount. */
  openEditor: {
    total: (habit: string) => `Enter total of ${habit}`,
    amount: (habit: string) => `Enter amount of ${habit}`,
  },
};

/** The name of the day's button in the habit's row of the history view. */
function historyDayName(habit: string, dayText: string): string {
  return `${habit}, ${dayText}`;
}

/** Every name the history view shows, as test-handover.md ("The history view and past days") gives them. */
export const historyNames = {
  heading: 'History',
  today: 'Today',
  earlier: 'Earlier 90 days',
  /** The line beside the heading, which starts with the days shown, as `6 December 2025 to 5 March 2026`. */
  daysShown: /^\d{1,2} [A-Z][a-z]+ \d{4} to \d{1,2} [A-Z][a-z]+ \d{4}/,
  noHabit: 'No habit yet. Create one on the main screen, under “Today”.',
  day: historyDayName,
  readOnly: todayNames.readOnly,
  /** The name of the day's button in any habit's row; a day's text, as `Monday 2 March 2026`, has no regex sign. */
  anyHabitsDay: (dayText: string) => new RegExp(`^.+${historyDayName('', dayText)}$`),
};

/**
 * Every name the dialog "New habit" shows, as test-handover.md ("Creating a habit through the page", and "The habit's
 * categories in its form" for the categories) gives them.
 */
export const newHabitNames = {
  dialog: 'New habit',
  nameField: 'Name',
  colourGroup: 'Colour',
  iconGroup: 'Icon',
  /** The group of checkboxes, one per category the user can choose, named by the category's name. */
  categoriesGroup: 'Categories',
  newCategoryField: 'New category',
  addCategory: 'Add',
  create: 'Create',
  cancel: 'Cancel',
};

/**
 * The names of the dialog "Edit habit" that step code uses, as test-handover.md ("Editing a habit through the page")
 * gives them: the fields and groups of the dialog "New habit", and its own buttons.
 */
export const editHabitNames = {
  dialog: 'Edit habit',
  nameField: newHabitNames.nameField,
  colourGroup: newHabitNames.colourGroup,
  categoriesGroup: newHabitNames.categoriesGroup,
  archive: 'Archive',
  save: 'Save',
};

/**
 * The names of a habit's tracking settings in the dialogs "New habit" and "Edit habit", as test-handover.md ("Tracking
 * by count and by measure") gives them. The group "Tracking" is in "New habit" only.
 */
export const trackingNames = {
  group: 'Tracking',
  count: 'Count',
  measure: 'Measure',
  goalField: 'Daily goal',
  unitField: 'Unit',
  onTapGroup: 'On tap',
  onTap: { 'add-one': 'Add one', 'enter-total': 'Enter total' },
};
/** A count's "on tap" setting, as the HTTP API writes it. */
export type OnTap = keyof typeof trackingNames.onTap;

/** The names of the amount editor, as test-handover.md ("The amount editor") gives them. */
export const amountEditorNames = {
  /** The dialog for today, `dayText` being today as `Thursday 5 March 2026`. */
  dialogToday: (habit: string, dayText: string) => `${habit} Today, ${dayText}`,
  /** The dialog for any habit and any day; one is open at a time. */
  anyDialog: /^.+ (?:Today, )?[A-Z][a-z]+day \d{1,2} [A-Z][a-z]+ \d{4}$/,
  field: { total: 'Total', amount: 'Amount' },
  minusOne: 'Minus one',
  returnToZero: 'Return to 0',
  save: 'Save',
};
/** What the amount editor asks for: a count's total or a measure's amount. */
export type AmountKind = keyof typeof amountEditorNames.field;

/**
 * Every name the list of archived habits at `/archived` shows, as test-handover.md ("The list of archived habits",
 * "Restoring through the page", "Deleting through the page") gives them.
 */
export const archivedNames = {
  heading: 'Archived habits',
  list: 'Archived habits',
  today: 'Today',
  noArchivedHabit: 'No archived habit. A habit is archived from its “Edit” on the main screen.',
  restore: (habit: string) => `Restore ${habit}`,
  delete: (habit: string) => `Delete ${habit}`,
  restoreDialog: (habit: string) => `Restore ${habit}?`,
  deleteDialog: (habit: string) => `Delete ${habit} and all its days? This cannot be undone.`,
  confirmRestore: 'Restore',
  cancel: 'Cancel',
};

/**
 * The names of the offer to pay that step code uses, as test-handover.md ("The free limit, the offer to pay and
 * Settings", "The offer") gives them.
 */
export const offerNames = {
  dialog: 'The full version',
  prices: 'Prices of the full version',
  notNow: 'Not now',
};

/**
 * The names of the list from which a user who does not pay chooses the habits that stay active, as test-handover.md
 * ("The list to choose from") gives them.
 */
export const chooseActiveNames = {
  dialog: 'Choose which 3 habits stay active',
  list: 'Habits to choose from',
  keep: 'Keep these 3',
};

/**
 * The names of the warning on the main screen that some habits are read-only, as test-handover.md ("Lapsed and cancelled
 * payments", "The warning") gives them.
 */
export const readOnlyWarningNames = {
  heading: 'Some of your habits are read-only',
  pay: 'Pay for the full version',
  choose: 'Choose 3 habits',
};

/**
 * The names of the list from which a user with read-only habits chooses the habits that keep working, as
 * test-handover.md ("Choosing which three keep working") gives them.
 */
export const chooseWorkingNames = {
  dialog: 'Choose which 3 habits keep working',
  list: chooseActiveNames.list,
  keep: chooseActiveNames.keep,
};

/**
 * The names of the page "Settings" that step code uses, as test-handover.md ("Settings", and "The full version on the
 * page" for a user who has paid) gives them.
 */
export const settingsNames = {
  heading: 'Settings',
  fullVersion: 'Full version',
  prices: offerNames.prices,
  hasFullVersion: 'You have the full version: you can have any number of active habits.',
};

/** The two prices, by the period each pays for: the button that leads to its payment page, in the offer and in Settings. */
export const payButtons = { month: 'Pay monthly', year: 'Pay yearly' };
export type Period = keyof typeof payButtons;

/** A price as every screen shows it (test-handover.md, "Where a price is shown"). */
export function priceText(usDollars: number, period: Period): string {
  return priceWith(String(usDollars), period);
}

/** Matches a text that is `priceText` of any amount for `period`, and nothing else. */
export function anyPriceText(period: Period): RegExp {
  return new RegExp(`^${priceWith(String.raw`\S+`, period)}$`);
}

function priceWith(amount: string, period: Period): string {
  return `${amount} US dollars a ${period}`;
}

/** The names of the stand-in's payment page, as test-handover.md ("The payment page") gives them. */
export const paymentPageNames = {
  heading: 'Payment page',
  pay: 'Pay',
};

/**
 * The colours of a habit, as a sentence names them: the name of the colour's radio button in the dialog "New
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
 * The icons of our own, by the thing a sentence names ("the icon of a book"), with their label: the name of the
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

/**
 * Clicks the button `button` of a habit's dialog and waits for the server's answer: the dialog closes once the server
 * has done what was asked, and stays open with an alert in it saying why when it was refused (test-handover.md,
 * "Creating a habit through the page" and "Editing a habit through the page"). Gives back that alert, or undefined
 * once the dialog has closed. Some refusals close the dialog too and are shown elsewhere on the page: a method that can
 * meet one says so.
 */
async function answerOfDialog(dialog: Locator, button: string): Promise<string | undefined> {
  await dialog.getByRole('button', { name: button, exact: true }).click();
  const alert = dialog.getByRole('alert').filter({ hasText: /\S/ });
  await expect(async () => {
    const closed = !(await dialog.isVisible());
    expect(closed || (await alert.isVisible()), 'the dialog closed or shows why it was refused').toBe(true);
  }).toPass();
  return (await dialog.isVisible()) ? (await alert.innerText()).trim() : undefined;
}

/**
 * A change to a habit through the dialog "Edit habit"; what is not given is left as it is. `toCategories` are the
 * categories whose checkboxes are checked, by their names; the others stay as they are.
 */
export type HabitChange = {
  name?: string;
  colour?: HabitColour;
  toCategories?: string[];
  /** Of a count or a measure. */
  goal?: string;
  /** Of a count. */
  onTap?: OnTap;
};

/** How a new habit is tracked when not as yes or no, with the goal as the user types it. */
export type NewTracking = { mode: 'count'; goal: string; onTap: OnTap } | { mode: 'measure'; goal: string; unit: string };

async function chooseOnTap(dialog: Locator, onTap: OnTap): Promise<void> {
  await dialog
    .getByRole('group', { name: trackingNames.onTapGroup, exact: true })
    .getByRole('radio', { name: trackingNames.onTap[onTap], exact: true })
    .check();
}

async function typeGoal(dialog: Locator, goal: string): Promise<void> {
  await dialog.getByRole('textbox', { name: trackingNames.goalField, exact: true }).fill(goal);
}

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
   * Tries to create a habit through the dialog "New habit", choosing a colour, an icon and how it is tracked only when
   * given, and waits for the server's answer. Gives back the alert saying why the habit was refused, or undefined once the dialog has closed:
   * the habit is then created, or, when the user had as many active habits as the free version allows, it is not and
   * the offer to pay opens (test-handover.md, "Creating a habit through the page"). Telling those two apart is left to
   * the Then steps.
   */
  async tryToCreateHabit(
    name: string,
    look: { colour?: HabitColour; icon?: HabitIcon; tracking?: NewTracking } = {},
  ): Promise<string | undefined> {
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
    if (look.tracking) {
      const { tracking } = look;
      await dialog
        .getByRole('group', { name: trackingNames.group, exact: true })
        .getByRole('radio', { name: trackingNames[tracking.mode], exact: true })
        .check();
      await typeGoal(dialog, tracking.goal);
      if (tracking.mode === 'count') await chooseOnTap(dialog, tracking.onTap);
      else await dialog.getByRole('textbox', { name: trackingNames.unitField, exact: true }).fill(tracking.unit);
    }
    return answerOfDialog(dialog, newHabitNames.create);
  }

  /** Clicks the habit's "Edit" and waits for its dialog "Edit habit", which it gives back, open. */
  async openEditDialog(habit: string): Promise<Locator> {
    await this.habitItem(habit).getByRole('button', { name: todayNames.edit(habit), exact: true }).click();
    const dialog = this.editDialog;
    await expect(dialog).toBeVisible();
    return dialog;
  }

  /**
   * Changes the habit through its dialog "Edit habit" and clicks "Save"; fails, saying why, when the server does not
   * save it (test-handover.md, "Editing a habit through the page").
   */
  async editHabit(habit: string, change: HabitChange): Promise<void> {
    const dialog = await this.openEditDialog(habit);
    if (change.name !== undefined) {
      await dialog.getByRole('textbox', { name: editHabitNames.nameField, exact: true }).fill(change.name);
    }
    if (change.colour) {
      await dialog
        .getByRole('group', { name: editHabitNames.colourGroup, exact: true })
        .getByRole('radio', { name: habitColours[change.colour].radio, exact: true })
        .check();
    }
    for (const category of change.toCategories ?? []) {
      await dialog
        .getByRole('group', { name: editHabitNames.categoriesGroup, exact: true })
        .getByRole('checkbox', { name: category, exact: true })
        .check();
    }
    if (change.goal !== undefined) await typeGoal(dialog, change.goal);
    if (change.onTap) await chooseOnTap(dialog, change.onTap);
    const alert = await answerOfDialog(dialog, editHabitNames.save);
    if (alert !== undefined) throw new Error(`"${habit}" was not saved: ${alert}`);
  }

  /**
   * Creates a category with "Add" in the dialog "New habit", then closes the dialog with "Cancel", which creates no
   * habit: the category exists once the server has answered (test-handover.md, "Creating a category through the
   * page"). Fails, saying why, when the server refuses it.
   */
  async createCategory(name: string): Promise<void> {
    await this.newHabitButton.click();
    const dialog = this.page.getByRole('dialog', { name: newHabitNames.dialog, exact: true });
    const field = dialog.getByRole('textbox', { name: newHabitNames.newCategoryField, exact: true });
    await field.fill(name);
    await dialog.getByRole('button', { name: newHabitNames.addCategory, exact: true }).click();
    const added = dialog
      .getByRole('group', { name: newHabitNames.categoriesGroup, exact: true })
      .getByRole('checkbox', { name, exact: true, checked: true });
    const alert = dialog.getByRole('alert').filter({ hasText: /\S/ });
    await expect(async () => {
      const done = (await field.inputValue()) === '' && (await added.count()) === 1;
      expect(done || (await alert.isVisible()), 'the click on "Add" was answered').toBe(true);
    }).toPass();
    if (await alert.isVisible()) throw new Error(`The category "${name}" was not created: ${(await alert.innerText()).trim()}`);
    await dialog.getByRole('button', { name: newHabitNames.cancel, exact: true }).click();
    await expect(dialog).toBeHidden();
  }

  /**
   * Waits for nothing after the check: the list narrows at once, with no request to the server (test-handover.md,
   * "Choosing a category through the page").
   */
  async chooseCategory(category: string): Promise<void> {
    await this.categoryFilter.getByRole('radio', { name: category, exact: true }).check();
  }

  /** Archives the habit through its dialog "Edit habit"; fails, saying why, when the server does not archive it. */
  async archive(habit: string): Promise<void> {
    const alert = await answerOfDialog(await this.openEditDialog(habit), editHabitNames.archive);
    if (alert !== undefined) throw new Error(`"${habit}" was not archived: ${alert}`);
  }

  /**
   * Drags the habit by its handle above the middle of the first row, which puts it first (test-handover.md, "Ordering
   * through the page"), and waits for the server's answer: every handle is disabled until it comes, and a move that
   * fails puts the list back and says so in the status line.
   */
  async dragToTop(habit: string): Promise<void> {
    const before = await this.habitItems.allInnerTexts();
    const handle = this.moveHandle(habit);
    await handle.dragTo(this.habitItems.first(), { targetPosition: { x: 30, y: 2 } });
    await expect(async () => {
      const moved = JSON.stringify(await this.habitItems.allInnerTexts()) !== JSON.stringify(before);
      const message = (await this.status.innerText()).trim();
      expect(moved || message !== '', 'the drag was answered').toBe(true);
    }).toPass();
    await expect(handle).toBeEnabled();
  }

  /** Opens the amount editor for today with the habit's own button for it, whatever a tap does. */
  async openAmountEditor(habit: string, kind: AmountKind): Promise<AmountEditor> {
    await this.habitItem(habit).getByRole('button', { name: todayNames.openEditor[kind](habit), exact: true }).click();
    const editor = new AmountEditor(this.page);
    await expect(editor.dialog).toBeVisible();
    return editor;
  }

  /** The day the screen shows as today, as its heading reads, e.g. "Monday 2 March". */
  async shownDay(): Promise<string> {
    return (await this.page.getByRole('heading', { level: 1 }).innerText()).trim();
  }

  /**
   * Taps the habit and waits for the server's answer. The page shows a tap's result only once the server has
   * answered, and keeps the button disabled until then (test-handover.md): so the answer has come when the button
   * is enabled again and either the habit's state has flipped, or today's amount has changed, which a count's tap does
   * without flipping it, or a status message says why not. A tap that opens the amount editor is answered once the
   * editor is open.
   */
  async tap(habit: string): Promise<void> {
    const item = this.habitItem(habit);
    const button = item.getByRole('button', { name: habit, exact: true });
    const wasDone = (await item.getByRole('button', { name: habit, exact: true, pressed: true }).count()) === 1;
    const amounts = () => this.amountLine(habit).allInnerTexts();
    const before = (await amounts()).join();
    const editor = new AmountEditor(this.page).dialog;
    await button.click();
    await expect(async () => {
      const flipped = (await item.getByRole('button', { name: habit, exact: true, pressed: !wasDone }).count()) === 1;
      const changed = (await amounts()).join() !== before || (await editor.isVisible());
      const message = (await this.status.innerText()).trim();
      expect(flipped || changed || message !== '', 'the tap was answered').toBe(true);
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

  streakLine(habit: string) {
    return this.habitItem(habit).getByText(todayNames.streakLine);
  }

  amountLine(habit: string) {
    return this.habitItem(habit).getByText(todayNames.amountLine);
  }

  moveHandle(habit: string) {
    return this.habitItem(habit).getByRole('button', { name: todayNames.move(habit), exact: true });
  }

  get categoryFilter() {
    return this.page.getByRole('group', { name: todayNames.categoryFilter, exact: true });
  }

  get editDialog() {
    return this.page.getByRole('dialog', { name: editHabitNames.dialog, exact: true });
  }

  get archivedHabitsLink() {
    return this.page.getByRole('link', { name: todayNames.archivedHabits, exact: true });
  }

  get settingsLink() {
    return this.page.getByRole('link', { name: todayNames.settings, exact: true });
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

/**
 * The amount editor, a dialog for one habit's day, on the main screen or the history view. It stores nothing until
 * "Save". Checks of what it shows are in `thens/`.
 */
export class AmountEditor {
  constructor(readonly page: Page) {}

  /**
   * Types the amount in place of the one there, clicks "Save" and waits for the server's answer. Gives back the alert
   * saying why the amount was refused, with the editor still open, or undefined once it is stored and the editor closed.
   */
  async enter(kind: AmountKind, typed: string): Promise<string | undefined> {
    await this.field(kind).fill(typed);
    return answerOfDialog(this.dialog, amountEditorNames.save);
  }

  /** Clicks a button that only writes a number in the field, then "Save"; gives back what `enter` does. */
  async choose(button: 'minusOne' | 'returnToZero'): Promise<string | undefined> {
    await this.dialog.getByRole('button', { name: amountEditorNames[button], exact: true }).click();
    return answerOfDialog(this.dialog, amountEditorNames.save);
  }

  /** The name of the habit the editor is open for. */
  async habit(): Promise<string> {
    return (await this.dialog.getByRole('heading', { level: 2 }).innerText()).trim();
  }

  field(kind: AmountKind) {
    return this.dialog.getByRole('textbox', { name: amountEditorNames.field[kind], exact: true });
  }

  get dialog() {
    return this.page.getByRole('dialog', { name: amountEditorNames.anyDialog });
  }

  /** The editor only while it is open for this habit's today, `dayText` being today as `Thursday 5 March 2026`. */
  dialogToday(habit: string, dayText: string) {
    return this.page.getByRole('dialog', { name: amountEditorNames.dialogToday(habit, dayText), exact: true });
  }
}

/**
 * The history view at `/history`: one row per habit, a button per day shown, and the buttons that step it 90 days at a
 * time. Checks of what it shows are in `thens/`.
 */
export class HistoryScreen {
  static readonly path = '/history';

  constructor(readonly page: Page) {}

  /** Clicks the link "History" on the main screen open in `page` and waits for the history view. */
  static async openFrom(page: Page): Promise<HistoryScreen> {
    await page.getByRole('link', { name: todayNames.history, exact: true }).click();
    const screen = new HistoryScreen(page);
    await screen.expectShown();
    return screen;
  }

  /** The view is shown once its heading and its first habit's row, or the text for no habit, are there. */
  async expectShown(): Promise<void> {
    await expect(this.heading).toBeVisible();
    await expect(this.rows.first().or(this.page.getByText(historyNames.noHabit, { exact: true }))).toBeVisible();
  }

  async openToday(): Promise<void> {
    await this.page.getByRole('link', { name: historyNames.today, exact: true }).click();
    await expect(new TodayScreen(this.page).shown).toBeVisible();
  }

  /** Clicks "Earlier 90 days" and waits for the server's answer: the line beside the heading names other days. */
  async stepBack(): Promise<void> {
    const before = (await this.daysShown.innerText()).trim();
    await this.earlierButton.click();
    await expect(this.daysShown).not.toHaveText(before);
  }

  /**
   * Clicks the day's button in the habit's row and waits for the server's answer: the page shows a click's result only
   * once the server has stored it, with the day's button disabled until then, so the answer has come when the button
   * is enabled again and either it has flipped or the status line says why not (test-handover.md).
   */
  async tapDay(habit: string, dayText: string): Promise<void> {
    const button = this.dayButton(habit, dayText);
    const wasDone = (await this.dayButton(habit, dayText, true).count()) === 1;
    await button.click();
    await expect(async () => {
      const flipped = (await this.dayButton(habit, dayText, !wasDone).count()) === 1;
      const message = (await this.status.innerText()).trim();
      expect(flipped || message !== '', 'the click on the day was answered').toBe(true);
    }).toPass();
    await expect(button).toBeEnabled();
  }

  get heading() {
    return this.page.getByRole('heading', { level: 1, name: historyNames.heading, exact: true });
  }

  /** The rows, one per habit, in the order of the list of today's habits. */
  get rows() {
    return this.page.getByRole('group');
  }

  /** The habit's row; two habits of the same name have two rows of that name. */
  row(habit: string) {
    return this.page.getByRole('group', { name: habit, exact: true });
  }

  /** The day's button in the habit's row; with `done` given, only while it is pressed (done) or not (not done). */
  dayButton(habit: string, dayText: string, done?: boolean) {
    return this.row(habit).getByRole('button', { name: historyNames.day(habit, dayText), exact: true, pressed: done });
  }

  get earlierButton() {
    return this.page.getByRole('button', { name: historyNames.earlier, exact: true });
  }

  get daysShown() {
    return this.page.getByText(historyNames.daysShown);
  }

  get status() {
    return this.page.getByRole('status');
  }
}

/**
 * The list of archived habits at `/archived`: one item per archived habit, each with "Restore" and "Delete", which ask
 * for a confirmation in a dialog. Checks of what it shows are in `thens/`.
 */
export class ArchivedScreen {
  static readonly path = '/archived';

  constructor(readonly page: Page) {}

  /**
   * Clicks the link "Archived habits" on the main screen open in `page` and waits for the list of archived habits: its
   * heading, and either its list or the text for no archived habit.
   */
  static async openFrom(page: Page): Promise<ArchivedScreen> {
    await new TodayScreen(page).archivedHabitsLink.click();
    const screen = new ArchivedScreen(page);
    await expect(screen.heading).toBeVisible();
    await expect(screen.list.or(page.getByText(archivedNames.noArchivedHabit, { exact: true }))).toBeVisible();
    return screen;
  }

  async openToday(): Promise<TodayScreen> {
    await this.page.getByRole('link', { name: archivedNames.today, exact: true }).click();
    const today = new TodayScreen(this.page);
    await expect(today.shown).toBeVisible();
    return today;
  }

  /**
   * Clicks the habit's "Restore", then "Restore" in the dialog that asks, and waits for the server's answer: the dialog
   * closes, and either the habit leaves the list, or the offer to pay opens because the user has as many active
   * habits as the free version allows, or the status line says the habit was not restored, in which case this fails.
   */
  async restore(habit: string): Promise<'restored' | 'offer to pay'> {
    await this.restoreButton(habit).click();
    const dialog = this.page.getByRole('dialog', { name: archivedNames.restoreDialog(habit), exact: true });
    await dialog.getByRole('button', { name: archivedNames.confirmRestore, exact: true }).click();
    await expect(dialog).toBeHidden();
    const offer = new OfferToPay(this.page).dialog;
    await expect(async () => {
      const gone = (await this.item(habit).count()) === 0;
      const answered = gone || (await offer.isVisible()) || (await this.message.count()) > 0;
      expect(answered, 'the restore was answered').toBe(true);
    }).toPass();
    if ((await this.message.count()) > 0) throw new Error(`"${habit}" was not restored: ${await this.message.innerText()}`);
    return (await offer.isVisible()) ? 'offer to pay' : 'restored';
  }

  /** Clicks the habit's "Delete" and gives back the dialog that asks for a confirmation, open. */
  async askToDelete(habit: string): Promise<Locator> {
    await this.deleteButton(habit).click();
    const dialog = this.deleteDialog(habit);
    await expect(dialog).toBeVisible();
    return dialog;
  }

  /** Clicks "Cancel" in the dialog that asks whether to delete the habit, and waits for it to close. */
  async cancelDelete(habit: string): Promise<void> {
    const dialog = this.deleteDialog(habit);
    await dialog.getByRole('button', { name: archivedNames.cancel, exact: true }).click();
    await expect(dialog).toBeHidden();
  }

  deleteDialog(habit: string) {
    return this.page.getByRole('dialog', { name: archivedNames.deleteDialog(habit), exact: true });
  }

  get heading() {
    return this.page.getByRole('heading', { level: 1, name: archivedNames.heading, exact: true });
  }

  get list() {
    return this.page.getByRole('list', { name: archivedNames.list, exact: true });
  }

  /** The habit's item: one per archived habit of that name, told from another by the name's text, matched whole. */
  item(habit: string) {
    return this.list.getByRole('listitem').filter({ has: this.page.getByText(habit, { exact: true }) });
  }

  restoreButton(habit: string) {
    return this.page.getByRole('button', { name: archivedNames.restore(habit), exact: true });
  }

  deleteButton(habit: string) {
    return this.page.getByRole('button', { name: archivedNames.delete(habit), exact: true });
  }

  /** The status line once it holds a message; empty, it matches nothing. */
  private get message() {
    return this.page.getByRole('status').filter({ hasText: /\S/ });
  }
}

/** The offer to pay, a dialog that opens once the server has refused a fourth active habit. */
export class OfferToPay {
  constructor(readonly page: Page) {}

  /** Clicks "Not now" in the offer, which must be open, and waits for it to close. */
  async decline(): Promise<void> {
    await expect(this.dialog, 'the offer to pay').toBeVisible();
    await this.dialog.getByRole('button', { name: offerNames.notNow, exact: true }).click();
    await expect(this.dialog).toBeHidden();
  }

  get dialog() {
    return this.page.getByRole('dialog', { name: offerNames.dialog, exact: true });
  }
}

/**
 * Checks the habits in a dialog that lists habits to choose from and clicks `keep`, its button "Keep these 3"; fails,
 * saying why, when the dialog stays open because the choice was not saved. It does not fail when the habits have changed
 * since the list was shown: nothing is stored then either, but the dialog closes and only the page's status line says
 * so (test-handover.md, "The list to choose from" and "Choosing which three keep working"). Seeing whether the choice
 * was stored is left to the steps.
 */
async function keepHabits(dialog: Locator, habits: string[], keep: string): Promise<void> {
  for (const habit of habits) await dialog.getByRole('checkbox', { name: habit, exact: true }).check();
  const alert = await answerOfDialog(dialog, keep);
  if (alert !== undefined) throw new Error(`The choice of ${habits.join(', ')} was not stored: ${alert}`);
}

/** The list to choose from, a dialog that opens once the user has closed the offer that a restore brought. */
export class ChooseActiveHabits {
  constructor(readonly page: Page) {}

  /** As `keepHabits`. */
  async choose(habits: string[]): Promise<void> {
    const dialog = this.page.getByRole('dialog', { name: chooseActiveNames.dialog, exact: true });
    await keepHabits(dialog, habits, chooseActiveNames.keep);
  }
}

/** The warning on the main screen that some habits are read-only. Checks of what it shows are in `thens/`. */
export class ReadOnlyWarning {
  constructor(readonly page: Page) {}

  /** Clicks "Choose 3 habits" and chooses the habits that keep working, as `keepHabits`. */
  async chooseHabits(habits: string[]): Promise<void> {
    await expect(this.region, 'the warning that some habits are read-only').toBeVisible();
    await this.region.getByRole('button', { name: readOnlyWarningNames.choose, exact: true }).click();
    const dialog = this.page.getByRole('dialog', { name: chooseWorkingNames.dialog, exact: true });
    await keepHabits(dialog, habits, chooseWorkingNames.keep);
  }

  get region() {
    return this.page.getByRole('region', { name: readOnlyWarningNames.heading, exact: true });
  }
}

/** The page "Settings" at `/settings`, where the full version is offered. Checks of what it shows are in `thens/`. */
export class SettingsScreen {
  static readonly path = '/settings';

  constructor(readonly page: Page) {}

  /** Clicks the link "Settings" on the main screen open in `page` and waits for the page "Settings". */
  static async openFrom(page: Page): Promise<SettingsScreen> {
    await new TodayScreen(page).settingsLink.click();
    const screen = new SettingsScreen(page);
    await expect(screen.heading).toBeVisible();
    return screen;
  }

  /** Does not wait for the payment page to be shown in this tab: the caller does, before it uses what this gives back. */
  async openPaymentPage(period: Period): Promise<PaymentPage> {
    await this.page.getByRole('button', { name: payButtons[period], exact: true }).click();
    return new PaymentPage(this.page);
  }

  get heading() {
    return this.page.getByRole('heading', { level: 1, name: settingsNames.heading, exact: true });
  }
}

/** The payment page of the product's stand-in for Stripe. Checks of what it shows are in `thens/`. */
export class PaymentPage {
  constructor(readonly page: Page) {}

  /**
   * Clicks "Pay" and waits for the answer: Settings once the payment is accepted, or this page with an alert when it is
   * refused, which does not fail here: whether the user has the full version is left to the Then steps.
   */
  async pay(): Promise<void> {
    await this.page.getByRole('button', { name: paymentPageNames.pay, exact: true }).click();
    const refusal = this.page.getByRole('alert').filter({ hasText: /\S/ });
    await expect(new SettingsScreen(this.page).heading.or(refusal)).toBeVisible();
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

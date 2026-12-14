// What a category is (use case 13; spec.md, "Build step 3, slice 5"): one of the twelve ready-made ones, or one a user
// creates, whose name is unique in the account in any case. The server takes only these (lib/habits.ts), and the page
// draws them (app/categories.tsx). Like lib/habit-looks.ts, this module imports nothing of the server's, so the page can
// load it.

/** The ready-made categories, in the order the page offers them; each is also its own name. */
export const READY_MADE_CATEGORIES = [
  "fitness", "art", "study", "health", "social", "finances", "work", "nutrition", "other", "morning", "day", "evening",
] as const;
export type ReadyMadeCategory = (typeof READY_MADE_CATEGORIES)[number];

export const CATEGORY_NAME_MAX_CHARACTERS = 30;

/** A category as the HTTP API gives it: its name as stored, and whether it is one of the twelve. */
export type Category = { name: string; readyMade: boolean };

/**
 * The form of a name that two names share when they are one category (point 3): when they differ only in case, as
 * "Languages" and "LANGUAGES", or "Straße" and "STRASSE"; and when they are the same text in different Unicode forms,
 * as "Café" written with "é" or with "e" and a combining accent. Turkish "ı" and "i" also share it, which Unicode case
 * folding keeps apart. Stored with each category the user creates (migrations/1797379200000_categories.sql), so
 * changing it needs the stored keys rebuilt.
 */
export function nameKey(name: string): string {
  // Upper-casing between two lower-casings applies the case mappings that change a letter's length, which toLowerCase
  // alone does not; this is close to Unicode full case folding. NFC first makes one form of the name, and NFC again
  // composes what a case mapping took apart, as the upper case of "ΐ" does.
  return name.normalize("NFC").toLowerCase().toUpperCase().toLowerCase().normalize("NFC");
}

/** The ready-made category a name means, in any case, or undefined when it means none of them. */
export function readyMadeNamed(name: string): ReadyMadeCategory | undefined {
  const key = nameKey(name);
  return READY_MADE_CATEGORIES.find((category) => category === key);
}

/** The habits in the category named `category`, as stored, in the order given. */
export function habitsIn<H extends { categories: string[] }>(habits: H[], category: string): H[] {
  return habits.filter((habit) => habit.categories.includes(category));
}

/** The categories at least one of `habits` is in, in the order of `categories`. */
export function categoriesInUse(categories: Category[], habits: { categories: string[] }[]): Category[] {
  return categories.filter((category) => habits.some((habit) => habit.categories.includes(category.name)));
}

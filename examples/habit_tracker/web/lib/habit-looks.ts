// What a habit can look like (spec.md, "Build step 3, slice 1", answer 2; owner, 2026-12-12): one of six colours, and
// one of twelve line icons of our own or one emoji the user chooses. The server takes only these (lib/habits.ts), and
// the page offers them (app/looks.tsx draws them). This module imports nothing of the server's, so the page can load it.

export const COLOURS = ["green", "blue", "teal", "yellow", "red", "purple"] as const;
export type Colour = (typeof COLOURS)[number];

/** Our own icons, by the name the HTTP API uses, with the label the page gives each. */
export const DRAWN_ICONS = {
  book: "Book",
  shoe: "Shoe",
  glass: "Glass of water",
  bed: "Bed",
  dumbbell: "Dumbbell",
  apple: "Apple",
  pen: "Pen",
  music: "Music note",
  leaf: "Leaf",
  sun: "Sun",
  heart: "Heart",
  pill: "Pill",
} as const;
export type DrawnIcon = keyof typeof DRAWN_ICONS;

/** A habit's icon: the name of one of ours, or the emoji itself. No emoji is spelt like one of our names. */
export type Icon = DrawnIcon | string;

export function isColour(value: unknown): value is Colour {
  return typeof value === "string" && (COLOURS as readonly string[]).includes(value);
}

export function isDrawnIcon(value: unknown): value is DrawnIcon {
  return typeof value === "string" && Object.hasOwn(DRAWN_ICONS, value);
}

// The longest single emoji in use, such as a family joined by zero-width joiners, is well under this many UTF-16 units.
const EMOJI_MAX_UNITS = 32;
const PICTOGRAPHIC = /\p{Extended_Pictographic}|\p{Regional_Indicator}|⃣/u;

/**
 * Whether `text` is one emoji, as a person sees it: one character on screen, a picture and not a letter or digit.
 * Needs Intl.Segmenter, which the server has; it is made here, not when the module loads, so that a browser without
 * it (Firefox before 125) can still load the page, which imports this module and never calls this function.
 */
export function isEmoji(text: string): boolean {
  if (text.length === 0 || text.length > EMOJI_MAX_UNITS) return false;
  const graphemes = new Intl.Segmenter("en", { granularity: "grapheme" });
  return [...graphemes.segment(text)].length === 1 && PICTOGRAPHIC.test(text);
}

export function isIcon(value: unknown): value is Icon {
  return isDrawnIcon(value) || (typeof value === "string" && isEmoji(value));
}

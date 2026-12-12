import type { ReactNode } from "react";
import { DRAWN_ICONS, isDrawnIcon, type Colour, type DrawnIcon, type Icon } from "../lib/habit-looks";

// How a habit's colour and icon are drawn on the page. The colours are the six of task 211's prototype, which the owner
// named green, blue, teal, yellow, red and purple (spec.md, "Build step 3, slice 1", answer 2); the icons are plain
// line drawings of our own, drawn here on a 24-unit square in the colour of the text around them.

export const COLOUR_HEX: Record<Colour, string> = {
  green: "#4C8A5A",
  blue: "#4F5BA6",
  teal: "#2C7896",
  yellow: "#B06F24",
  red: "#A9473A",
  purple: "#86497F",
};

const DRAWINGS: Record<DrawnIcon, ReactNode> = {
  book: <path d="M12 6.5c-2-1.5-5-2-8-1.5v13c3-.5 6 0 8 1.5 2-1.5 5-2 8-1.5v-13c-3-.5-6 0-8 1.5zM12 6.5v13" />,
  shoe: <path d="M3 17h18c0-1.8-1.3-3-3-3.5l-5-1.5-3-4H4zM3 20h18M9.5 10.5l1.5-1M11 12.5l1.5-1" />,
  glass: <path d="M6 4h12l-1.5 16h-9zM6.6 10h10.8" />,
  bed: (
    <>
      <path d="M3 18V7M3 14h18v4M21 14v-2.5A2.5 2.5 0 0 0 18.5 9H11v5" />
      <circle cx="7" cy="11" r="1.8" />
    </>
  ),
  dumbbell: <path d="M6.5 6.5v11M17.5 6.5v11M3.5 9v6M20.5 9v6M6.5 12h11" />,
  apple: (
    <path d="M12 7.5c-1.5-1-4.5-1.2-6 .8-1.8 2.4-1 6.6 1.2 9.4 1.3 1.6 2.6 2 4.8 1.3 2.2.7 3.5.3 4.8-1.3 2.2-2.8 3-7 1.2-9.4-1.5-2-4.5-1.8-6-.8zM12 7.5c0-2 1-3.5 3-4" />
  ),
  pen: <path d="M4 20l1-4L16 5l3 3L8 19zM14 7l3 3" />,
  music: (
    <>
      <path d="M9 18V5l11-2v13" />
      <circle cx="6" cy="18" r="3" />
      <circle cx="17" cy="16" r="3" />
    </>
  ),
  leaf: <path d="M5 19c0-8 5-14 15-15 0 10-6 15-14 15zM5 19l8-8" />,
  sun: (
    <>
      <circle cx="12" cy="12" r="4" />
      <path d="M12 2.5V5M12 19v2.5M2.5 12H5M19 12h2.5M5.3 5.3l1.8 1.8M16.9 16.9l1.8 1.8M5.3 18.7l1.8-1.8M16.9 7.1l1.8-1.8" />
    </>
  ),
  heart: <path d="M12 20s-7.5-4.6-7.5-10A4.2 4.2 0 0 1 12 7.5 4.2 4.2 0 0 1 19.5 10C19.5 15.4 12 20 12 20z" />,
  pill: <path d="M10.5 4.5a4.95 4.95 0 0 1 7 7l-6 6a4.95 4.95 0 0 1-7-7zM7.5 7.5l7 7" />,
};

/**
 * A habit's icon. `named`, it is an image named by the icon's label, as "Book", or by the emoji itself; otherwise it is
 * for the eye only, where a label beside it already names it.
 */
export function HabitIcon({ icon, named = false }: { icon: Icon; named?: boolean }) {
  const label = isDrawnIcon(icon) ? DRAWN_ICONS[icon] : icon;
  const naming = named ? { role: "img", "aria-label": label } : { "aria-hidden": true };
  if (!isDrawnIcon(icon)) return <span className="habit-icon emoji" {...naming}>{icon}</span>;
  return (
    <svg className="habit-icon" viewBox="0 0 24 24" {...naming} fill="none" stroke="currentColor"
      strokeWidth={1.8} strokeLinecap="round" strokeLinejoin="round">
      {DRAWINGS[icon]}
    </svg>
  );
}

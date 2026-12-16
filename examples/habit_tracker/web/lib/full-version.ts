// What the free version allows (rule 8) and what the full version costs (spec.md, section (b), row "Price"). The server
// holds the limit (lib/habits.ts) and the page shows the prices (app/full-version.tsx). Like lib/habit-looks.ts, this
// module imports nothing of the server's, so the page can load it.

/** How many active habits an account on the free version may have; archived habits do not count. */
export const FREE_ACTIVE_HABITS = 3;

/** The only two prices of the full version, in US dollars; there is no lifetime price. */
export const FULL_VERSION_PRICES = [
  { dollars: 3, period: "month" },
  { dollars: 20, period: "year" },
] as const;

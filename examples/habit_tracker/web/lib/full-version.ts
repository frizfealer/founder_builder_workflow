// What the free version allows (rule 8) and what the full version costs (spec.md, section (b), row "Price"). Like
// lib/habit-looks.ts, this module imports nothing of the server's, so the page can load it.

/** How many active habits an account on the free version may have; archived habits do not count. */
export const FREE_ACTIVE_HABITS = 3;

export const FULL_VERSION_PRICES = [
  { dollars: 3, period: "month" },
  { dollars: 20, period: "year" },
] as const;

export type FullVersionPrice = (typeof FULL_VERSION_PRICES)[number];
export type PricePeriod = FullVersionPrice["period"];

/**
 * The version an account is on: "confirming" when the user has paid and Stripe's event has not arrived, which allows
 * what "free" allows and offers no payment.
 */
export type AccountVersion = "free" | "confirming" | "full";

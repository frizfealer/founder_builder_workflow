"use client";

import { FREE_ACTIVE_HABITS, FULL_VERSION_PRICES } from "../lib/full-version";
import { ModalDialog } from "./new-habit";

// The full version and its two prices, shown in two places only: the offer to pay, here, and the settings
// (app/settings/page.tsx; rule 8a).

export function FullVersion() {
  return (
    <>
      <p>
        The free version allows {FREE_ACTIVE_HABITS} active habits. The full version has no such limit. Archived habits
        do not count.
      </p>
      <ul className="prices" aria-label="Prices of the full version">
        {FULL_VERSION_PRICES.map(({ dollars, period }) => (
          <li key={period}>{`${dollars} US dollars a ${period}`}</li>
        ))}
      </ul>
    </>
  );
}

/**
 * The offer to pay (rule 8a). `onClose` is called once, when the user closes it without paying: by "Not now" or the
 * Escape key.
 */
export function OfferDialog({ open, onClose }: { open: boolean; onClose: () => void }) {
  return (
    <ModalDialog open={open} titleId="offer-title" onClose={onClose}>
      {/* method="dialog": the button closes the dialog itself, so `onClose` has one caller, the dialog. */}
      <form method="dialog" className="offer">
        <h2 id="offer-title">The full version</h2>
        <FullVersion />
        <div className="actions"><button>Not now</button></div>
      </form>
    </ModalDialog>
  );
}

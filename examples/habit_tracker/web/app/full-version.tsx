"use client";

import { useState } from "react";
import { FREE_ACTIVE_HABITS, FULL_VERSION_PRICES, type PricePeriod } from "../lib/full-version";
import { Refused, send } from "./client";
import { ModalDialog } from "./new-habit";

// The full version, its two prices and the buttons to the payment page, shown in two places only: the offer to pay,
// here, and the settings (app/settings/page.tsx; rule 8a).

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
      <PayButtons />
    </>
  );
}

export function PayButtons() {
  const [opening, setOpening] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);

  async function pay(period: PricePeriod) {
    setProblem(null);
    setOpening(true);
    try {
      const { paymentPage } = await send<{ paymentPage: string }>("POST", "/api/payment", { period });
      window.location.assign(paymentPage);
    } catch (error) {
      const reason = error instanceof Refused && [401, 409].includes(error.status) ? error.reason : null;
      setProblem(`The payment page was not opened${reason ? `: ${reason}.` : ". Please try again."}`);
    }
    // Also once the payment page is on its way: the browser may keep this page as it is now and show it again on "Back".
    setOpening(false);
  }

  return (
    <>
      <div className="pay">
        {FULL_VERSION_PRICES.map(({ period }) => (
          <button key={period} type="button" className="primary" disabled={opening} onClick={() => pay(period)}>
            {`Pay ${period}ly`}
          </button>
        ))}
      </div>
      <p className="problem" role="alert">{problem}</p>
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

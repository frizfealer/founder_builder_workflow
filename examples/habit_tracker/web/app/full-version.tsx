"use client";

import { useEffect, useState } from "react";
import { FREE_ACTIVE_HABITS, FULL_VERSION_PRICES, type PricePeriod } from "../lib/full-version";
import { Refused, send } from "./client";
import { ModalDialog } from "./new-habit";

// The full version: its two prices and the buttons to the payment page, shown in two places only, the offer to pay,
// here, and the settings (app/settings/page.tsx; rule 8a); and the button of a user who has paid to the page of Stripe's
// on which they cancel or change their card.

type Paying = {
  /** Called when the server opens no payment page because the user has paid already, as in another tab. */
  onAlreadyPaid?: () => void;
};

export function FullVersion({ onAlreadyPaid }: Paying) {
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
      <PayButtons onAlreadyPaid={onAlreadyPaid} />
    </>
  );
}

/**
 * How a button leads to a page of Stripe's. `leave` asks the server for the page's address and sends the browser there;
 * when the server opens none, `problem` says so, starting with `notOpened`, and `onRefused` is called if that is because
 * of the version the account is on now. The buttons are to be disabled while `opening`.
 */
function useWayToStripe() {
  const [opening, setOpening] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);

  // On "Back" from Stripe's page the browser may show this page as it kept it, its buttons still disabled.
  useEffect(() => {
    const shown = ({ persisted }: PageTransitionEvent) => {
      if (persisted) setOpening(false);
    };
    window.addEventListener("pageshow", shown);
    return () => window.removeEventListener("pageshow", shown);
  }, []);

  async function leave(address: () => Promise<string>, notOpened: string, onRefused?: () => void) {
    setProblem(null);
    setOpening(true);
    try {
      // The buttons stay disabled while the page loads: a second click on one to the payment page would close it.
      window.location.assign(await address());
    } catch (error) {
      const reason = error instanceof Refused && [401, 409].includes(error.status) ? error.reason : null;
      setProblem(`${notOpened}${reason ? `: ${reason}.` : ". Please try again."}`);
      setOpening(false);
      if (error instanceof Refused && error.status === 409) onRefused?.();
    }
  }

  return { opening, problem, leave };
}

export function PayButtons({ onAlreadyPaid }: Paying) {
  const { opening, problem, leave } = useWayToStripe();

  const pay = (period: PricePeriod) => leave(
    async () => (await send<{ paymentPage: string }>("POST", "/api/payment", { period })).paymentPage,
    "The payment page was not opened", onAlreadyPaid);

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
 * The button to the page of Stripe's on which the user cancels or changes their card (spec.md, "Build step 4", point 4).
 * `onNotFull` is called when the server opens none because the account no longer has the full version.
 */
export function ManagePayment({ onNotFull }: { onNotFull: () => void }) {
  const { opening, problem, leave } = useWayToStripe();

  const manage = () => leave(
    async () => (await send<{ managePage: string }>("POST", "/api/payment/manage")).managePage,
    "The page to manage your payment was not opened", onNotFull);

  return (
    <>
      <div className="manage">
        <button type="button" disabled={opening} onClick={manage}>Manage payment</button>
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

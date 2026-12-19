"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import type { AccountVersion } from "../../lib/full-version";
import { Refused, send } from "../client";
import { FullVersion, ManagePayment } from "../full-version";
import { SignInScreen } from "../sign-in";
import { dayText } from "../todays-habits";

// The settings (spec.md, "Build step 4", point 1).

const ASK_AGAIN_SECONDS = 2;

/** What GET /api/payment answers. */
type AccountPayment = { version: AccountVersion; fullUntil: string | null; stillCharged: boolean };

export default function SettingsPage() {
  // The answer as an object, so that each one is a new state: while a payment is being confirmed, the same answer again
  // starts the next wait.
  const [account, setAccount] = useState<AccountPayment | null>(null);
  const [problem, setProblem] = useState<"signed-out" | "failed" | null>(null);

  function load() {
    send<AccountPayment>("GET", "/api/payment").then(setAccount, (error) => {
      if (error instanceof Refused && error.status === 401) setProblem("signed-out");
      else if (account === null) setProblem("failed");
      // Asking again failed: the page keeps what it shows, and asks once more.
      else setAccount({ ...account });
    });
  }

  useEffect(load, []);

  useEffect(() => {
    if (account?.version !== "confirming") return;
    const timer = setTimeout(load, ASK_AGAIN_SECONDS * 1000);
    return () => clearTimeout(timer);
  }, [account]);

  if (problem === "signed-out") return <SignInScreen />;
  if (problem === "failed") return <main><p>The settings could not be loaded. Reload the page to try again.</p></main>;
  if (!account) return <main><p>Loading…</p></main>;

  return (
    <main className="settings">
      <header className="today-head">
        <nav className="views"><Link href="/">Today</Link></nav>
        <h1>Settings</h1>
      </header>
      <section className="setting" aria-labelledby="full-version-title">
        <h2 id="full-version-title">Full version</h2>
        {account.version === "free" && !account.stillCharged && <FullVersion onAlreadyPaid={load} />}
        {account.version === "free" && account.stillCharged && (
          <>
            <p>
              Your subscription is cancelled, but Stripe is still trying your card for the period after the last one you
              paid. If a charge goes through, you have the full version until the end of that period. Once Stripe stops
              trying, you can pay again here.
            </p>
            <ManagePayment onNothingToManage={load} />
          </>
        )}
        {account.version === "confirming" && (
          <p role="status">
            Your payment is being confirmed. This page shows the full version as soon as it is. There is no need to pay
            again.
          </p>
        )}
        {account.version === "full" && (
          <>
            <p>You have the full version: you can have any number of active habits.</p>
            {account.fullUntil && (
              <p>
                Your subscription is cancelled. The full version lasts until{" "}
                {dayText(account.fullUntil, { withYear: true })}.
              </p>
            )}
            <ManagePayment onNothingToManage={load} />
          </>
        )}
      </section>
    </main>
  );
}

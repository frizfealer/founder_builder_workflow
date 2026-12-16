"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { Refused, send } from "../client";
import { FullVersion } from "../full-version";
import { SignInScreen } from "../sign-in";

// The settings (spec.md, "Build step 4", point 1), a page of its own that the link "Settings" on the main screen opens
// and the link "Today" leaves. It holds the "full version" row with the two prices (rule 8a). The time zone and "Sign
// out" are at the foot of the main screen.

export default function SettingsPage() {
  const [shown, setShown] = useState<"loading" | "settings" | "sign-in" | "failed">("loading");

  useEffect(() => {
    // Nothing of the answer is shown: the request tells whether someone is signed in.
    send("GET", "/api/today").then(
      () => setShown("settings"),
      (error) => setShown(error instanceof Refused && error.status === 401 ? "sign-in" : "failed"));
  }, []);

  if (shown === "sign-in") return <SignInScreen />;
  if (shown === "failed") return <main><p>The settings could not be loaded. Reload the page to try again.</p></main>;
  if (shown === "loading") return <main><p>Loading…</p></main>;

  return (
    <main className="settings">
      <header className="today-head">
        <nav className="views"><Link href="/">Today</Link></nav>
        <h1>Settings</h1>
      </header>
      <section className="setting" aria-labelledby="full-version-title">
        <h2 id="full-version-title">Full version</h2>
        <FullVersion />
      </section>
    </main>
  );
}

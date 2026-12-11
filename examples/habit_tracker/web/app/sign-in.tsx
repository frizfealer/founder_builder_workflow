"use client";

import { useEffect, useState, type FormEvent } from "react";

// The choice to sign in, shown to a visitor who is not signed in: with Google, or with a link sent by email
// (decisions.md, section (b), row "Account"). Better Auth answers both (lib/auth.ts). After either, the visitor comes
// back to "/", with `failed` naming the way when it did not sign them in.

const FAILED = "failed";

/** What a visitor is told when coming back to "/" from a sign-in that did not sign them in. */
const FAILURE_MESSAGES: Record<string, string> = {
  google: "Google did not sign you in. Please try again.",
  email: "That sign-in link has expired or has already been used. Ask for a new one below.",
};

async function postToAuth(path: string, body: object): Promise<Record<string, unknown>> {
  const response = await fetch(`/api/auth${path}`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!response.ok) throw new Error(`${path} answered ${response.status}`);
  return response.json();
}

export function SignInScreen() {
  const [message, setMessage] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    const failed = new URLSearchParams(window.location.search).get(FAILED);
    if (failed === null) return;
    setMessage(FAILURE_MESSAGES[failed] ?? FAILURE_MESSAGES.google);
    // So that a reload does not show the message again.
    window.history.replaceState(null, "", "/");
  }, []);

  async function signInWithGoogle() {
    setBusy(true);
    try {
      const { url } = await postToAuth("/sign-in/social", {
        provider: "google", callbackURL: "/", errorCallbackURL: `/?${FAILED}=google`,
      });
      window.location.assign(String(url));
    } catch {
      setMessage("Sign-in with Google could not start. Please try again.");
      setBusy(false);
    }
  }

  async function sendLink(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const email = String(new FormData(event.currentTarget).get("email"));
    setBusy(true);
    try {
      await postToAuth("/sign-in/magic-link", { email, callbackURL: "/", errorCallbackURL: `/?${FAILED}=email` });
      setMessage(`A sign-in link is on its way to ${email}. Open it to sign in.`);
    } catch {
      setMessage("The sign-in link could not be sent. Please check the address and try again.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main>
      <h1>Sign in</h1>
      <p>Sign in to the habit tracker with Google, or with a link sent to your email address.</p>
      <p>
        <button type="button" disabled={busy} onClick={signInWithGoogle}>Sign in with Google</button>
      </p>
      <form onSubmit={sendLink}>
        <label htmlFor="email">Email address</label>{" "}
        <input id="email" name="email" type="email" required autoComplete="email" />{" "}
        <button type="submit" disabled={busy}>Email me a sign-in link</button>
      </form>
      <p role="status">{message}</p>
    </main>
  );
}

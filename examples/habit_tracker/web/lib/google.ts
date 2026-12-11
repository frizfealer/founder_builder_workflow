import type { GenericOAuthConfig } from "better-auth/plugins/generic-oauth";
import { fromEnvironment } from "./environment";
import { assertTestSwitchesAreOn, testSwitchesAreOn } from "./test-switches";

// The Google sign-in adapter (architecture notes, provider adapters): where Better Auth reaches Google. Live these are
// Google's own addresses, with the client's id and secret from the environment. In a local or test run, where the test
// switches work, they are the stand-in's under /api/test/google/ (app/api/test/google/), which forces Google's answer:
// it confirms the account a test has set, or refuses, and holds no other logic of Google's (DECISIONS.md, "What a
// product's tests run against"). The same Better Auth code runs against either.

export const GOOGLE = "google";

// The person's address and name come from the ID token in the token endpoint's answer, so no user-info address is
// needed.
const GOOGLE_ENDPOINTS = {
  authorizationUrl: "https://accounts.google.com/o/oauth2/v2/auth",
  tokenUrl: "https://oauth2.googleapis.com/token",
};

/** The stand-in's addresses, each answered by a route of the same name under app/api/test/google/. */
function standInEndpoints(baseURL: string) {
  return {
    authorizationUrl: `${baseURL}/api/test/google/authorize`,
    tokenUrl: `${baseURL}/api/test/google/token`,
  };
}

/** Google as Better Auth's generic OAuth plugin reaches it, from the product's own address. */
export function googleSignIn(baseURL: string): GenericOAuthConfig {
  const live = !testSwitchesAreOn();
  return {
    providerId: GOOGLE,
    name: "Google",
    ...(live ? GOOGLE_ENDPOINTS : standInEndpoints(baseURL)),
    clientId: live ? fromEnvironment("GOOGLE_CLIENT_ID") : "stand-in",
    clientSecret: live ? fromEnvironment("GOOGLE_CLIENT_SECRET") : "stand-in",
    scopes: ["openid", "email", "profile"],
  };
}

/** The Google account the stand-in confirms; none means it answers that the visitor did not sign in. */
export type GoogleAccount = { email: string; name: string };

// Kept on globalThis because Next.js may load this module once per route, and every route must see one answer.
const shared = globalThis as typeof globalThis & { habitTrackerGoogle?: { confirms: GoogleAccount | null } };
const standIn = (shared.habitTrackerGoogle ??= { confirms: null });

/** Sets the account the stand-in confirms from now on, or none. Throws unless the test switches work. */
export function makeGoogleConfirm(account: GoogleAccount | null): void {
  assertTestSwitchesAreOn();
  standIn.confirms = account;
}

/** The account the stand-in confirms now. Throws unless the test switches work. */
export function accountGoogleConfirms(): GoogleAccount | null {
  assertTestSwitchesAreOn();
  return standIn.confirms;
}

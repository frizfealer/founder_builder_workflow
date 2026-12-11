import { betterAuth } from "better-auth";
import { genericOAuth } from "better-auth/plugins/generic-oauth";
import { magicLink } from "better-auth/plugins/magic-link";
import { db } from "./db";
import { sendEmail } from "./email";
import { fromEnvironment } from "./environment";
import { GOOGLE, googleSignIn } from "./google";
import { log } from "./log";

// Sign-in (build order step 2; architecture notes, R3): Better Auth, keeping who has signed in in our own Postgres, with
// Google and a link sent by email, both through the adapters of lib/google.ts and lib/email.ts. The rules of
// decisions.md section (b), row "Account", are set here: a link signs in once and stops working 15 minutes after it
// was sent; a sign-in lasts 30 days from the last visit; the same email address through either way is one person,
// since Better Auth finds a person by their email address and links a Google account whose address Google has
// verified. Better Auth reads time from Date, which a local or test run's moved clock sets (lib/clock.ts).

const LINK_MINUTES = 15;
const SIGN_IN_DAYS = 30;

/** Where Better Auth answers, under the product's address. */
const BASE_PATH = "/api/auth";

function createAuth() {
  // RENDER_EXTERNAL_URL is the address Render gives the service; a local run sets BETTER_AUTH_URL.
  const baseURL = process.env.BETTER_AUTH_URL || fromEnvironment("RENDER_EXTERNAL_URL");
  return betterAuth({
    appName: "Habit tracker",
    baseURL,
    basePath: BASE_PATH,
    secret: fromEnvironment("BETTER_AUTH_SECRET"),
    database: db(),
    user: { modelName: "auth_users" },
    session: {
      modelName: "auth_sessions",
      expiresIn: SIGN_IN_DAYS * 24 * 60 * 60,
      // Every visit moves the end of the sign-in to 30 days after it, not once a day as by default.
      updateAge: 0,
    },
    account: { modelName: "auth_accounts", encryptOAuthTokens: true },
    verification: { modelName: "auth_verifications" },
    plugins: [
      magicLink({
        expiresIn: LINK_MINUTES * 60,
        sendMagicLink: ({ email, url }) => sendEmail(signInLinkEmail(email, url)),
      }),
      genericOAuth({ config: [googleSignIn(baseURL)] }),
    ],
  });
}

function signInLinkEmail(to: string, link: string) {
  return {
    to,
    subject: "Your sign-in link for the habit tracker",
    text:
      `Open this link to sign in to the habit tracker. It works once, for ${LINK_MINUTES} minutes.\n\n${link}\n\n` +
      "If you did not ask for it, you can ignore this email.",
  };
}

// Made at the first request, not when a module is loaded, so that a build needs no secret. Kept on globalThis because
// Next.js may load this module once per route.
const shared = globalThis as typeof globalThis & { habitTrackerAuth?: ReturnType<typeof createAuth> };

export function auth() {
  return (shared.habitTrackerAuth ??= createAuth());
}

/** The session of a request, and the cookies Better Auth sets with it, such as the sign-in's new end after a visit. */
export async function sessionOf(request: Request) {
  const { headers, response } = await auth().api.getSession({ headers: request.headers, returnHeaders: true });
  return { user: response?.user ?? null, setCookies: headers.getSetCookie() };
}

/**
 * Answers a request to Better Auth (app/api/auth/), and writes a log line for each sign-in and each failed sign-in,
 * naming the way and, on a failure, Better Auth's error code: never the address, the name or the link (R10).
 */
export async function handleAuthRequest(request: Request): Promise<Response> {
  const response = await auth().handler(request);
  const step = signInStep(new URL(request.url).pathname.slice(BASE_PATH.length));
  if (!step) return response;
  const failure = failureOf(response);
  if (failure) log(`sign-in failed, ${step.way}: ${failure}`);
  else if (step.signsIn && startsSession(response)) log(`signed in, ${step.way}`);
  return response;
}

/** The way of signing in a Better Auth path is a step of, and whether it is the step that signs the person in. */
function signInStep(path: string): { way: string; signsIn: boolean } | null {
  const byLink = "by a link sent by email";
  const withGoogle = "with Google";
  if (path === "/sign-in/magic-link") return { way: byLink, signsIn: false };
  if (path === "/magic-link/verify") return { way: byLink, signsIn: true };
  if (path === "/sign-in/social") return { way: withGoogle, signsIn: false };
  if (path === `/callback/${GOOGLE}`) return { way: withGoogle, signsIn: true };
  return null;
}

/** Better Auth's error code when a step failed, as a status or as a redirect that names an error. */
function failureOf(response: Response): string | null {
  const location = response.headers.get("location");
  const error = location ? new URL(location, "http://x").searchParams.get("error") : null;
  // Only a code of letters and underscores is written, so nothing a visitor typed reaches the log.
  if (error) return /^[A-Za-z_]{1,64}$/.test(error) ? error : "an error";
  return response.status >= 400 ? `status ${response.status}` : null;
}

function startsSession(response: Response): boolean {
  return response.headers.getSetCookie().some((cookie) => /session_token=[^;]+/.test(cookie));
}

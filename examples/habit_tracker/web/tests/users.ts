import { randomBytes, randomUUID } from "node:crypto";
import type { Pool } from "pg";
import { expect, inject } from "vitest";
import { Visitor } from "./visitor";

let users = 0;

export async function setClock(now: string) {
  expect((await new Visitor().call("PUT", "/api/test/clock", { now })).status).toBe(200);
}

/** Whether a visitor without a sign-in acts for the fixed user, as on a fresh start, or is no one. */
export async function actForFixedUser(on: boolean) {
  expect((await new Visitor().call("PUT", "/api/test/fixed-user", { on })).status).toBe(200);
}

/**
 * A user who signs up at `now`, in `timeZone`, with these habits, the first named first in the list. `emailPrefix` is
 * the calling test file's own: each file loads this module afresh, so the count after it starts again in every file.
 */
export async function newUser(emailPrefix: string, now: string, habits: string[], timeZone = "UTC"): Promise<Visitor> {
  await setClock(now);
  const user = new Visitor(timeZone);
  users += 1;
  await user.signInByLink(`${emailPrefix}.${users}@example.com`);
  for (const name of [...habits].reverse()) {
    expect((await user.call("POST", "/api/habits", { name, colour: "green", icon: "book" })).status).toBe(201);
  }
  return user;
}

/**
 * A person who has just signed up on the live-like product (tests/start-product.ts), where a test cannot read an email.
 * The link the email would carry is stored as Better Auth's magic-link plugin stores one (better-auth 1.7.30, tokens
 * kept plain) and opened, so the product itself signs the person in and makes their account at the next request, as live.
 */
export async function newLiveLikeUser(liveLikeDatabase: Pool, email: string): Promise<Visitor> {
  const user = new Visitor("UTC", inject("liveLikeUrl"));
  const token = randomBytes(24).toString("base64url");
  await liveLikeDatabase.query(
    `INSERT INTO auth_verifications (id, identifier, value, "expiresAt")
       VALUES ($1, $2, $3, now() + interval '15 minutes')`,
    [randomUUID(), `magic-link:${token}`, JSON.stringify({ type: "magic-link", email })]);
  const opened = await user.open(`/api/auth/magic-link/verify?token=${token}&callbackURL=/`);
  expect(opened.location, "sent back to the habit tracker, signed in").toBe(`${user.product}/`);
  return user;
}

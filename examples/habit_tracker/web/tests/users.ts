import { expect } from "vitest";
import { Visitor } from "./visitor";

let users = 0;

export async function setClock(now: string) {
  expect((await new Visitor().call("PUT", "/api/test/clock", { now })).status).toBe(200);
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

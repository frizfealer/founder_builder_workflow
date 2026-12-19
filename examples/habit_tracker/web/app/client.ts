"use client";

import { useEffect, useState } from "react";
import { BROWSER_TIME_ZONE } from "../lib/http";

// What the pages share: how they ask the HTTP API, and how long a status message stays.

const MESSAGE_SECONDS = 5;

export class Refused extends Error {
  constructor(readonly status: number, readonly reason: string | null, method: string, path: string) {
    super(`${method} ${path} answered ${status}${reason ? `: ${reason}` : ""}`);
  }
}

/**
 * Sends a request to the HTTP API with the browser's time zone, which a new account takes as its own (rule 1), and
 * gives the answer's body. Throws Refused for an answer that is not a success.
 */
export async function send<T>(method: string, path: string, body?: unknown): Promise<T> {
  const headers: Record<string, string> = { [BROWSER_TIME_ZONE]: Intl.DateTimeFormat().resolvedOptions().timeZone };
  if (body !== undefined) headers["content-type"] = "application/json";
  const response = await fetch(path, {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (!response.ok) {
    const answer: unknown = await response.json().catch(() => null);
    const reason = typeof answer === "object" && answer !== null && "error" in answer ? String(answer.error) : null;
    throw new Refused(response.status, reason, method, path);
  }
  return response.json();
}

/** Whether a request was refused because one more active habit would pass the free limit (rule 8). */
export function overFreeLimit(error: unknown): boolean {
  return error instanceof Refused && error.status === 402;
}

/**
 * Whether creating or restoring a habit was refused only until the user's payment is confirmed. Only for the answer to
 * one of those two: the API refuses other requests with the same status for other reasons.
 */
export function awaitsPayment(error: unknown): error is Refused {
  return error instanceof Refused && error.status === 409;
}

/** Whether a check-in or an edit was refused because the habit is read-only (rule 7), as on a page opened before it was. */
export function habitIsReadOnly(error: unknown): boolean {
  return error instanceof Refused && error.status === 403;
}

/** A status message that goes away MESSAGE_SECONDS after it was last set; the same text set again restarts its time. */
export function useMessage(): [string | null, (text: string | null) => void] {
  // An object, not the bare text, so that the same message set twice is a new state and restarts its timer.
  const [message, setMessage] = useState<{ text: string } | null>(null);
  useEffect(() => {
    if (!message) return;
    const timer = setTimeout(() => setMessage(null), MESSAGE_SECONDS * 1000);
    return () => clearTimeout(timer);
  }, [message]);
  return [message?.text ?? null, (text) => setMessage(text === null ? null : { text })];
}

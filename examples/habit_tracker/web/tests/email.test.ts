// The email adapter: the stand-in keeps each email while the test switches work, and without their setting, as live,
// every email goes to Resend with the key from the environment. No test here reaches Resend.
import { afterEach, describe, expect, test, vi } from "vitest";
import { sendEmail, sentEmails } from "../lib/email";

afterEach(() => vi.unstubAllEnvs());

const email = { to: "ana@example.com", subject: "A subject", text: "A text" };

describe("the email adapter", () => {
  test("test_stand_in_keeps_the_email_with_the_setting", async () => {
    vi.stubEnv("HABIT_TRACKER_TEST_SWITCHES", "on");
    vi.stubEnv("RENDER", "");

    await sendEmail(email);

    expect(sentEmails().at(-1)).toEqual(email);
  });

  test("test_resend_takes_the_email_without_the_setting", async () => {
    vi.stubEnv("HABIT_TRACKER_TEST_SWITCHES", "");
    vi.stubEnv("RESEND_API_KEY", "");

    await expect(sendEmail(email)).rejects.toThrow(/RESEND_API_KEY is not set/);
    expect(() => sentEmails()).toThrow();
  });
});

// The clock's guard (AD-5): it moves only with the test switches on, and never on Render, where the live product runs.
import { afterEach, describe, expect, test, vi } from "vitest";
import { moveClockTo, today } from "../lib/clock";
import { testSwitchesAreOn } from "../lib/test-switches";

afterEach(() => vi.unstubAllEnvs());

describe("the clock", () => {
  test("test_move_refused_without_the_setting", () => {
    vi.stubEnv("HABIT_TRACKER_TEST_SWITCHES", "");

    expect(testSwitchesAreOn()).toBe(false);
    expect(() => moveClockTo(new Date("2026-03-02T12:00:00Z"))).toThrow();
  });

  test("test_setting_refused_on_render", () => {
    vi.stubEnv("HABIT_TRACKER_TEST_SWITCHES", "on");
    vi.stubEnv("RENDER", "true");

    expect(() => moveClockTo(new Date("2026-03-02T12:00:00Z"))).toThrow(/Render/);
  });

  test("test_today_follows_the_moved_clock_in_the_given_time_zone", () => {
    vi.stubEnv("HABIT_TRACKER_TEST_SWITCHES", "on");
    vi.stubEnv("RENDER", "");

    moveClockTo(new Date("2026-03-02T23:30:00+09:00"));

    expect(today("Asia/Tokyo")).toBe("2026-03-02");
    expect(today("America/New_York")).toBe("2026-03-02");
    expect(today("Pacific/Kiritimati")).toBe("2026-03-03");
  });

  test("test_date_reads_the_moved_clock", () => {
    // So that Better Auth, which reads time from Date, sees a sign-in link or a sign-in expire on the moved clock.
    vi.stubEnv("HABIT_TRACKER_TEST_SWITCHES", "on");
    vi.stubEnv("RENDER", "");

    moveClockTo(new Date("2026-03-02T23:30:00+09:00"));

    expect(new Date().toISOString()).toBe("2026-03-02T14:30:00.000Z");
    expect(Date.now()).toBe(Date.parse("2026-03-02T14:30:00Z"));
    expect(new Date(0).toISOString()).toBe("1970-01-01T00:00:00.000Z");
    expect(new Date() instanceof Date).toBe(true);
  });
});

// The clock's guard (AD-5): it moves only with the test switches on, and never on Render, where the live product runs.
import { afterEach, describe, expect, test, vi } from "vitest";
import { moveClockTo, today } from "../lib/clock";
import { testSwitchesAreOn } from "../lib/test-switches";

afterEach(() => vi.unstubAllEnvs());

describe("the clock", () => {
  test("test_move_refused_without_the_setting", () => {
    /** Should refuse to move when the test-switches setting is not on, as on the live product. */
    vi.stubEnv("HABIT_TRACKER_TEST_SWITCHES", "");

    expect(testSwitchesAreOn()).toBe(false);
    expect(() => moveClockTo(new Date("2026-03-02T12:00:00Z"))).toThrow();
  });

  test("test_setting_refused_on_render", () => {
    /** Should fail rather than move when the setting is on in a Render service. */
    vi.stubEnv("HABIT_TRACKER_TEST_SWITCHES", "on");
    vi.stubEnv("RENDER", "true");

    expect(() => moveClockTo(new Date("2026-03-02T12:00:00Z"))).toThrow(/Render/);
  });

  test("test_today_follows_the_moved_clock_in_the_given_time_zone", () => {
    /** Should give today's date in the given time zone at the moved time. */
    vi.stubEnv("HABIT_TRACKER_TEST_SWITCHES", "on");
    vi.stubEnv("RENDER", "");

    moveClockTo(new Date("2026-03-02T23:30:00+09:00"));

    expect(today("Asia/Tokyo")).toBe("2026-03-02");
    expect(today("America/New_York")).toBe("2026-03-02");
    expect(today("Pacific/Kiritimati")).toBe("2026-03-03");
  });
});

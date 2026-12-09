// The guard of the test switches: they work only with their setting on, and never on Render, where the live product runs.
import { afterEach, describe, expect, test, vi } from "vitest";
import { failCheckIns } from "../lib/test-switches";

afterEach(() => vi.unstubAllEnvs());

describe("the test switches", () => {
  test("test_forcing_check_ins_to_fail_refused_without_the_setting", () => {
    /** Should refuse to force check-ins to fail when the test-switches setting is not on, as on the live product. */
    vi.stubEnv("HABIT_TRACKER_TEST_SWITCHES", "");

    expect(() => failCheckIns(true)).toThrow();
  });
});

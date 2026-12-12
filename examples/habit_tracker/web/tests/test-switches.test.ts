// The guard of the test switches: they work only with their setting on, and never on Render, where the live product runs.
import { afterEach, describe, expect, test, vi } from "vitest";
import {
  actForFixedUser, actsForFixedUser, failCheckIns, giveNewAccountsRead, newAccountsGetRead,
} from "../lib/test-switches";

afterEach(() => vi.unstubAllEnvs());

describe("the test switches", () => {
  test("test_forcing_check_ins_to_fail_refused_without_the_setting", () => {
    vi.stubEnv("HABIT_TRACKER_TEST_SWITCHES", "");

    expect(() => failCheckIns(true)).toThrow();
  });

  test("test_fixed_user_never_acted_for_without_the_setting", () => {
    vi.stubEnv("HABIT_TRACKER_TEST_SWITCHES", "on");
    vi.stubEnv("RENDER", "");
    actForFixedUser(true);
    expect(actsForFixedUser()).toBe(true);

    vi.stubEnv("HABIT_TRACKER_TEST_SWITCHES", "");

    expect(actsForFixedUser()).toBe(false);
    expect(() => actForFixedUser(true)).toThrow();
  });

  test("test_new_accounts_never_get_read_without_the_setting", () => {
    vi.stubEnv("HABIT_TRACKER_TEST_SWITCHES", "on");
    vi.stubEnv("RENDER", "");
    giveNewAccountsRead(true);
    expect(newAccountsGetRead()).toBe(true);

    vi.stubEnv("HABIT_TRACKER_TEST_SWITCHES", "");

    expect(newAccountsGetRead()).toBe(false);
    expect(() => giveNewAccountsRead(true)).toThrow();
  });

  test("test_fixed_user_never_acted_for_on_render", () => {
    vi.stubEnv("HABIT_TRACKER_TEST_SWITCHES", "on");
    vi.stubEnv("RENDER", "true");

    expect(() => actsForFixedUser()).toThrow(/Render/);
  });
});

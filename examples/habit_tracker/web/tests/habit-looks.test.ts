// What a habit can look like (lib/habit-looks.ts), which the page loads as well as the server.
import { afterEach, expect, test, vi } from "vitest";

afterEach(() => vi.unstubAllGlobals());

test("test_page_can_load_the_looks_in_a_browser_without_intl_segmenter", async () => {
  const { Segmenter, ...withoutSegmenter } = Object.getOwnPropertyDescriptors(Intl);
  expect(Segmenter).toBeDefined();
  vi.stubGlobal("Intl", Object.defineProperties({}, withoutSegmenter));
  vi.resetModules();

  const looks = await import("../lib/habit-looks");

  expect(looks.isDrawnIcon("book")).toBe(true);
  expect(looks.isColour("green")).toBe(true);
});

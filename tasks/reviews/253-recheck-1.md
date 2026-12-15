RECHECK: COMMAND

**Command:**
`test "$(grep -c 'small-tap-targets.txt' examples/habit_tracker/scenarios/README.md)" = 1 && test "$(grep -c 'scrolls' examples/habit_tracker/scenarios/README.md)" = 1 && test "$(grep -c 'too small to tap' examples/habit_tracker/scenarios/README.md)" = 1`

It tests line (7), "scenarios/README.md describes the check and the list once". Each of its three phrases now appears on exactly one line:
- `examples/habit_tracker/scenarios/README.md:33` ("fails when one scrolls"): the fit check.
- `examples/habit_tracker/scenarios/README.md:35` ("targets too small to tap"): the list.
- `examples/habit_tracker/scenarios/README.md:38` (`small-tap-targets.txt`): the list's file.

If the description of the check or the list were written a second time, at least one count would go above 1.

**Why:** The old command used the number of times the file name `pages/fit.spec.ts` appears as a stand-in for "describes the check once". That count is narrower than the line it stands for.
- The check is described in one place: the paragraph "Every page at a phone's width", at `examples/habit_tracker/scenarios/README.md:31-39`. It covers what the check opens, what makes it fail, the tap-target list, what the file holds, where pictures and the list go, and that both tests are left out under `LIVE_URL`.
- `README.md:66` only points back to that paragraph ("every page at a phone's width, above").
- The fix pass added the mention at `README.md:5-6`, to answer a review finding. It does not describe the check again. It names the one exception to the opening rule about where the step code gets its knowledge of the product: "except that `pages/fit.spec.ts` reads the list of pages from the build's own files (task 253)". No other line of the README states that fact.

So the README still describes the check and the list once, and line (7) holds. The command failed only because a valid, review-requested mention of the file name raised the count from 2 to 3.

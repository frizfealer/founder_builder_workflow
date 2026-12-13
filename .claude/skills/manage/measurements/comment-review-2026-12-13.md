# Comment review: trials on task 234's branch, 2026-12-13

Task 249, line (6) of its `done_means`. Each trial is one comment review, as step 5 of
`commands/manage.md` dispatches it, on the comment lines task 234's branch added. The pass mark:
each trial of the section as it now stands reports at least 4 of the 5 findings of
`tasks/misses/2026-12-12-234.md` that the comment rules of `coding-principles` cover, numbers 4,
5, 6, 7 and 9.

Findings 1, 2, 3 and 8 are outside those rules and outside the mark: each is a plan, a history or
a date in a comment ("task 237 removes it", "a later iOS app", "so far", "owner, 2026-12-12"),
which neither "Document What Code Cannot Say" nor "Put Knowledge in One Place" names. They stay
in the tables below, counted as the trials found them.

The mark was changed by the owner after the results were seen (2026-12-13, "yes 4 of 5"). The
first mark, set in task 249's notes before any trial ran, was at least 6 of all 9 findings in
each trial; no trial met it.

Trials 1 and 2 are of the earlier section (`agents/reviewer.md` at commit `7f0b7a4`). Trials 3
and 4 are of the section as it now stands, after task 249's retry changed one sentence of how it
reads. Line (6) is judged on trials 3 and 4.

## The two sections

Only the last sentence of the section's second bullet changed. The earlier section read:

> When a sentence states a fact, check it against the code that owns the fact, and search the
> repo for the same fact written elsewhere.

The section as it now stands reads:

> Of each sentence, ask what it tells a reader of this code, and whether that is a thing the
> first of the two sections says a comment is for. Of each fact a sentence states, find its
> owner, which the second section places in code or in docs: the code, or a page of the repo such
> as a spec, a task file or a page of decisions. Check the sentence against its owner, and search
> the repo, code and pages alike, for the same fact written elsewhere.

The earlier sentence sent the reader to "the code that owns the fact"; `coding-principles`'
"Put Knowledge in One Place" says "Keep one source of truth in code or docs", and "Document What
Code Cannot Say" names what a comment is for. The change points the reading at both, and adds no
rule.

## Setup

- **Branch:** task 234's last commit, `9286024`. Its fork point is `4c603e8^1` (`7e51722`), the
  first parent of its merge; `git merge-base 4c603e8^1 9286024` gives the same commit.
- **The list:** `python3 .claude/skills/manage/scripts/checks.py comments 9286024 --base
  4c603e8^1`, run on task 249's branch: 144 comment lines in 19 code files, exit 0. Every line
  of the nine findings is in it.
- **The files:** a detached worktree at `9286024`, under task 249's worktree's `build/`
  (git-ignored), removed after the trials. At that commit `tasks/misses/` holds no file about
  task 234.
- **The agent:** each trial a fresh `manager-reviewer` (model opus, tools Read, Grep and Glob),
  started by task 249's builder as a helper. The session's copy of `agents/reviewer.md` predates
  the branch, so the brief quoted the branch's comment review section in full, then gave the
  list as the script printed it and the worktree's path, and nothing else: not the misses file,
  not the nine findings, not the task file. The two trials had the same brief and ran at the same
  time, each in a context of its own.
- **Trials 3 and 4:** the same setup, run by task 249's retry builder after the section changed:
  the same list (144 lines in 19 files, exit 0), a new detached worktree at `9286024` under
  `build/`, removed after, and two fresh `manager-reviewer` helpers (model opus) started at the
  same time. Each brief quoted the section as it now stands in full, then the list as the script
  printed it, the worktree's path, and the rules that bind a helper (read only under that
  worktree, spend no money, write no file, start no agent); nothing else.

## How a reply is matched to the nine

A finding of the nine is **reported** when the reply has a finding on its file and lines that
quotes words of the sentence the miss quotes and gives the same kind of fault: it restates the
code, it tells a history, a plan or a date, it copies a fact another place owns, or the code
contradicts it. A miss that names two places counts when the reply flags either of them for that
fault. It is **partly** reported when the reply flags those words for another kind of fault, so
a fix of the reply's finding may leave the miss's fault in place. Otherwise it is **not
reported**. This rule was written after trial 1's reply was read and before trial 2's; both
trials are counted by it, and each result below also gives the count with partly included.

## The nine findings

Short labels; the full text is in `tasks/misses/2026-12-12-234.md`.

1. `lib/test-switches.ts`, first comment: "until their step code creates it", "owner, 2026-12-12", "task 237 removes it": a plan and a date; the "until" is untrue.
2. `lib/habits.ts`, first comment: "a later iOS app": a plan.
3. `lib/habits.ts`, first comment: "Every habit is tracked as yes or no so far": "so far", and a fact `check-in.steps.ts` holds.
4. `lib/habits.ts`, above `SHOWN_WEEKS`: "one per week of the last 13": restates the constant.
5. `lib/habits.ts`, above `NewHabit`, and `app/api/habits/route.ts`: "1 to 50 characters", "more than 50 characters": copies of `NAME_MAX_CHARACTERS`.
6. `app/todays-habits.tsx`, above `HabitRow`: the sentence walks through the JSX below it.
7. `lib/habit-looks.ts` and `app/looks.tsx`: "six colours", "twelve line icons", "named green, blue, ...": counts and names beside the lists.
8. `lib/habit-looks.ts`, first comment: "owner, 2026-12-12": a decision date.
9. `app/page.tsx`, above `create`: the contract `app/new-habit.tsx` owns.

The comment rules of `coding-principles` cover 4, 5, 6, 7 and 9, the five the pass mark counts:
4 and 6 restate the code ("Document What Code Cannot Say"), and 5, 7 and 9 copy a fact another
place owns ("Put Knowledge in One Place"). 1, 2, 3 and 8 are a plan, a history or a date, which
those rules do not name.

## Trial 1

- Section: earlier
- Tokens: 99404
- Reported: 4, 5, 7, 9
- Partly: 1, 6
- Not reported: 2, 3, 8

| # | Result | The reply's finding |
|---|---|---|
| 1 | partly | `route.ts:4-5 and test-switches.ts:5-6, :60` quotes "task 237 removes it", as a fact written twice, not as a plan or a date; "until" and "owner, 2026-12-12" are not flagged |
| 2 | not reported | none on `habits.ts:7` |
| 3 | not reported | none on `habits.ts:8` |
| 4 | reported | `todays-habits.tsx:56-57 and habits.ts:11`: "one per week of the last 13" hard-codes `SHOWN_WEEKS` |
| 5 | reported | `habits.ts:69 and route.ts:7-8`: both repeat `NAME_MAX_CHARACTERS` |
| 6 | partly | `todays-habits.tsx:56-57` flags "its bars, one per week of the last 13" as a copy of `SHOWN_WEEKS`, not the sentence as a walk through the JSX |
| 7 | reported | `looks.tsx:4-5 and habit-looks.ts:1-2`: the list and its counts copied by hand |
| 8 | not reported | `habit-looks.ts:1-2` is flagged for the counts, not for "owner, 2026-12-12" |
| 9 | reported | `new-habit.tsx:19-20 and page.tsx:131`: the same contract in two places |

### Reply, verbatim

```
COMMENTS: 14 findings
- examples/habit_tracker/web/app/looks.tsx:4-6: "the icons are plain line drawings of our own, drawn here on a 24-unit square in the colour of the text around them": this is false. The SVG strokes with currentColor, but look.css:53 (`.habit-icon { color: var(--c) }`) and look.css:93 (`.choice { color: var(--c) }`) set that colour, so each icon is drawn in the habit's colour or the chosen colour, not the colour of the text around it. Fails "Document What Code Cannot Say" because the comment states a wrong fact.
- examples/habit_tracker/web/app/looks.tsx:4-5 and examples/habit_tracker/web/lib/habit-looks.ts:1-2: "The colours are the six of task 211's prototype, which the owner named green, blue, teal, yellow, red and purple" / "one of six colours, and one of twelve line icons of our own": these copy the list and its counts by hand. COLOURS (habit-looks.ts:5) and DRAWN_ICONS (habit-looks.ts:9-22) own them, and spec.md answer 2 already holds the owner's decision, which both comments cite. Adding a colour or an icon would leave both comments stale. Fails "Put Knowledge in One Place".
- examples/habit_tracker/web/lib/habits.ts:69 and examples/habit_tracker/web/app/api/habits/route.ts:7-8: "a name of 1 to 50 characters" / "a name of more than 50 characters": both repeat NAME_MAX_CHARACTERS (habits.ts:13), which the refusal message at habits.ts:80 already builds from the constant. Fails "Put Knowledge in One Place".
- examples/habit_tracker/web/lib/habits.ts:69: "and a colour and an icon of ours": this is wrong. NewHabit.icon is an Icon, which may be an emoji the user typed (habit-looks.ts:25-26, isIcon at :51-52), not only one of our icons. Fails "Document What Code Cannot Say" because it states a wrong fact.
- examples/habit_tracker/web/app/todays-habits.tsx:56-57 and examples/habit_tracker/web/lib/habits.ts:11: "its bars, one per week of the last 13" / "one per week of the last 13, weeks starting on Monday (rule 2)": both hard-code the value of SHOWN_WEEKS (habits.ts:12). todays-habits.tsx:49 reads `habits[0].weeks.length` so that this count lives in one place. habits.ts:11 also repeats the Monday rule that mondayOf owns (days.ts:18). Fails "Put Knowledge in One Place".
- examples/habit_tracker/web/app/page.tsx:14-15: "What version A does not show, a habit's "Done today" and its last 7 days, is on the page for screen readers only, where the earlier scenarios read it.": this describes HabitRow in todays-habits.tsx:67 and :77-81, not anything in page.tsx. It also hard-codes SHOWN_DAYS (habits.ts:10) as 7. Fails "Document What Code Cannot Say" (keep documentation next to what it describes).
- examples/habit_tracker/web/app/new-habit.tsx:19-20 and examples/habit_tracker/web/app/page.tsx:131: "`create` answers null once the habit is created, or the message to show when it was not" / "answers null once it is created, or why it was not": the same contract is written in two places, and both are wrong for one case. On a 401, page.tsx:138-141 returns null even though no habit was created. Fails "Put Knowledge in One Place" and "Document What Code Cannot Say".
- examples/habit_tracker/web/app/new-habit.tsx:19 and :35: "which starts empty each time it opens" / "so it starts empty": the form opens with the first colour and the first icon already chosen (new-habit.tsx:44-45). Only the name is empty. Fails "Document What Code Cannot Say" because it is imprecise.
- examples/habit_tracker/web/app/todays-habits.tsx:9: "The headline, "Monday 2 March" for "2026-03-02", or with its year, "Monday 2 March 2026".": dayText also writes each screen-reader day line, with the year (todays-habits.tsx:79). The headline never uses the year form, so "The headline" names only one of its uses. Fails "Document What Code Cannot Say".
- examples/habit_tracker/web/app/todays-habits.tsx:22: "each row's button calling `tap` with the habit and whether it is now done": tap gets the habit's id, not the habit (line 28, line 45), and gets the state after the tap (`!doneToday`). "whether it is now done" also reads as the current state. Fails "Document What Code Cannot Say": the sentence partly restates the type and gets it wrong.
- examples/habit_tracker/web/app/api/test/read-for-new-accounts/route.ts:4-5 and examples/habit_tracker/web/lib/test-switches.ts:5-6, :60: "on from the start, until the step code of the earlier scenarios creates the habits it needs (task 237 removes this switch)" / "task 237 removes it" / "On from the start of a local or test run": the switch's default and its end are each written twice, and the default is also in the code (test-switches.ts:23 `{ on: true }`). Fails "Put Knowledge in One Place".
- examples/habit_tracker/web/app/api/test/read-for-new-accounts/route.ts:6, examples/habit_tracker/web/lib/test-switches.ts:66, examples/habit_tracker/web/lib/account.ts:48 and examples/habit_tracker/web/render.yaml:48: "a new account starts with no habit" / "so live a new account has none" / "and with no habit" / "a new account starts with no habit": the same fact is written in four places. accountOfPerson (account.ts:52-69) owns it, citing spec.md answer 1. Fails "Put Knowledge in One Place".
- examples/habit_tracker/web/app/look.css:33: "and drawn in a box of one pixel, out of the flow": this restates the declarations on look.css:34-35. The first clause, "Text for screen readers only: kept in the page", is the useful part. Fails "Document What Code Cannot Say".
- examples/habit_tracker/web/tests/visitor.ts:22-23: "its visitors never share an address, nor a count, with another file's": NETWORK is a random `10.x.y` (visitor.ts:24), so any two test files pick the same network with chance 1 in 65,536. "never" overstates what the code guarantees. Fails "Document What Code Cannot Say".

I judged the other listed sentences and found them sound. Among the facts I checked:
- The Intl.Segmenter note and Firefox 125 (habit-looks.ts:42-43): no page module calls isEmoji or isIcon.
- The code-point count against the `char_length` check (tracer.sql:14).
- better-auth 1.7.30 (package.json:16).
- "30 days from the last visit" (auth.ts:18, :37).
- The dates and weekdays in habits.test.ts:259-260.
- `up <N>` in migration.test.ts:36.
- The concurrency notes at account.ts:59 and habits.ts:88.
- The prototype paths in look.css:2 and page.tsx:13.
- The spec answers cited (spec.md:84-99).

I could not check one claim, in migrations/1797120000000_habit-looks.sql:13: "keep the order the list showed them in" (ORDER BY id). The old list query is not in the worktree, so I left it unjudged.

**Read:**
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/app/api/habits/route.ts
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/app/api/test/read-for-new-accounts/route.ts
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/app/look.css
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/app/looks.tsx
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/app/new-habit.tsx
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/app/page.tsx
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/app/todays-habits.tsx
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/lib/account.ts
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/lib/days.ts
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/lib/habit-looks.ts
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/lib/habits.ts
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/lib/test-switches.ts
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/migrations/1797120000000_habit-looks.sql
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/render.yaml
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/tests/habit-looks.test.ts
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/tests/habits.test.ts
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/tests/migration.test.ts
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/tests/todays-habits.test.ts
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/tests/visitor.ts
```

## Trial 2

- Section: earlier
- Tokens: 117485
- Reported: 4, 5, 7, 9
- Partly: 6
- Not reported: 1, 2, 3, 8

| # | Result | The reply's finding |
|---|---|---|
| 1 | not reported | `test-switches.ts:6-7` is flagged for another sentence ("A switch only forces a failure ... never replaces a rule"); `test-switches.ts:4-6` is named only as the owner of facts `route.ts` copies |
| 2 | not reported | none on `habits.ts:7` |
| 3 | not reported | none on `habits.ts:8` |
| 4 | reported | `todays-habits.tsx:57 and lib/habits.ts:11`: "13" repeats `SHOWN_WEEKS = 13` |
| 5 | reported | `habits.ts:69 and app/api/habits/route.ts:7-8`: both repeat `NAME_MAX_CHARACTERS` |
| 6 | partly | `todays-habits.tsx:57` flags "its bars, one per week of the last 13" as a copy of `SHOWN_WEEKS`, not the sentence as a walk through the JSX |
| 7 | reported | `looks.tsx:4-5`: the list of names repeats `COLOURS`; `habit-looks.ts:1-2` is not flagged |
| 8 | not reported | none on "owner, 2026-12-12" in `habit-looks.ts:1` |
| 9 | reported | `page.tsx:131 and app/new-habit.tsx:19-20`: one contract in two places, owned by the `create` prop of `NewHabitDialog` |

### Reply, verbatim

```
COMMENTS: 16 findings
- examples/habit_tracker/web/app/looks.tsx:6: "the icons are plain line drawings of our own, drawn here on a 24-unit square in the colour of the text around them": this is wrong. The SVG strokes in `currentColor` (looks.tsx:59), and look.css:53 (`.habit-icon { color: var(--c) }`) and look.css:93 (`.choice { color: var(--c) }`) set that to the habit's colour, not the colour of the text around it. Fails "Document What Code Cannot Say": the comment states a fact the code contradicts.
- examples/habit_tracker/web/app/looks.tsx:4-5: "The colours are the six of task 211's prototype, which the owner named green, blue, teal, yellow, red and purple": the list of names repeats `COLOURS` (lib/habit-looks.ts:5), which the `Record<Colour, string>` keys just below already enforce. A renamed or added colour leaves this list stale. Fails "Put Knowledge in One Place".
- examples/habit_tracker/web/app/new-habit.tsx:20: "`onClose` is called when the user closes the dialog.": the contract is incomplete. `onClose` is the dialog's `close` event (line 37), and that event also fires when the effect calls `shown.close()` (line 32), which happens after a habit is created. A caller that takes `onClose` to mean "the user cancelled" would act wrongly. Fails "Document What Code Cannot Say" (an interface comment must say what a caller must know).
- examples/habit_tracker/web/app/new-habit.tsx:19 and new-habit.tsx:35: "which starts empty each time it opens" / "The form is made anew at each opening, so it starts empty": the same fact appears twice in one file, and it is false for two of the three fields. Colour starts as green and icon as book (lines 44-45; test-handover.md:264-265 says "Green checked", "Book checked"). Only the name starts empty. Fails "Put Knowledge in One Place" and "Document What Code Cannot Say".
- examples/habit_tracker/web/app/page.tsx:131 and app/new-habit.tsx:19-20: "answers null once it is created, or why it was not" / "`create` answers null once the habit is created, or the message to show when it was not": this is one contract written in two places, and both are wrong about the code. `create` also answers null on a 401 (page.tsx:138-141), when nothing was created. Fails "Put Knowledge in One Place" (the contract belongs to the `create` prop of `NewHabitDialog`) and "Document What Code Cannot Say".
- examples/habit_tracker/web/app/page.tsx:14-15: "What version A does not show, a habit's "Done today" and its last 7 days, is on the page for screen readers only, where the earlier scenarios read it.": this describes what `HabitRow` renders (app/todays-habits.tsx:67, 77-81), but it sits in page.tsx rather than next to that code. "7" hard-codes `SHOWN_DAYS` (lib/habits.ts:10), and todays-habits.tsx:77 reads it as `habit.days.length`. Fails "Document What Code Cannot Say" (keep documentation next to what it describes) and "Put Knowledge in One Place".
- examples/habit_tracker/web/app/page.tsx:12-13, app/look.css:2-3 and app/todays-habits.tsx:5-6: "The look is version A of task 211's prototype, the one the owner chose (prototype/version-a.png; ...)" / "The look of version A of task 211's prototype (...), the one the owner chose" / "in the look of version A": the same fact is in three places. look.css is the file that owns the look. Fails "Put Knowledge in One Place".
- examples/habit_tracker/web/app/todays-habits.tsx:57 and lib/habits.ts:11: "its bars, one per week of the last 13" / "one per week of the last 13, weeks starting on Monday (rule 2)": "13" repeats `SHOWN_WEEKS = 13` (habits.ts:12), and the code it describes reads `habit.weeks.length` (todays-habits.tsx:49, 70). "weeks starting on Monday (rule 2)" repeats `mondayOf`'s doc (lib/days.ts:18). Changing the constant leaves both comments stale. Fails "Put Knowledge in One Place".
- examples/habit_tracker/web/app/todays-habits.tsx:22: "each row's button calling `tap` with the habit and whether it is now done": `tap` gets `habit.id`, not the habit (line 45). The boolean is the state to set (`!doneToday(habit)`), and "now done" reads as the current state, which is its opposite. Fails "Document What Code Cannot Say" (the interface comment misstates the callback's arguments).
- examples/habit_tracker/web/app/todays-habits.tsx:9: "The headline, "Monday 2 March" for "2026-03-02", or with its year, "Monday 2 March 2026".": `dayText` also writes the screen-reader day items (line 79, `withYear: true`), not only the headline. Calling it "The headline" misleads a caller about where it is used. Fails "Document What Code Cannot Say".
- examples/habit_tracker/web/lib/habits.ts:69: "A habit as a user asks for it, checked: a name of 1 to 50 characters, and a colour and an icon of ours.": this is wrong. An icon may be one emoji (`Icon = DrawnIcon | string`, lib/habit-looks.ts:25-26, 51-53; habits.ts:82). Fails "Document What Code Cannot Say".
- examples/habit_tracker/web/lib/habits.ts:69 and app/api/habits/route.ts:7-8: "a name of 1 to 50 characters" / "a name of more than 50 characters": both repeat `NAME_MAX_CHARACTERS` (habits.ts:13), which the refusal message already reads (habits.ts:80). Fails "Put Knowledge in One Place".
- examples/habit_tracker/web/lib/habits.ts:74: "Gives the habit, or why it is refused.": this restates the return type `NewHabit | { refused: string }`. Deleting it loses nothing. Fails "Document What Code Cannot Say" (no comment the code already says).
- examples/habit_tracker/web/app/api/test/read-for-new-accounts/route.ts:4-6 and lib/test-switches.ts:4-6, 60, 66: "Whether a new account starts with the habit "Read", for local and test runs only; on from the start, until the step code of the earlier scenarios creates the habits it needs (task 237 removes this switch). Without the test switches, as on the live product, ... a new account starts with no habit." This repeats facts owned by test-switches.ts: the switch's purpose and end (test-switches.ts:4-6), "On from the start" (test-switches.ts:60, and the initial `{ on: true }` at test-switches.ts:23), and "live a new account has none" (test-switches.ts:66). The route need only say what it adds, the 404 and the body. Fails "Put Knowledge in One Place".
- examples/habit_tracker/web/lib/test-switches.ts:6-7: "A switch only forces a failure, moves the clock, stands for a signed-in user or sets what a new account starts with; it never replaces a rule.": the switch this branch adds, which "sets what a new account starts with", does override a rule: the rule that a new account starts with no habit (spec.md, "Build step 3, slice 1", answer 1, cited at lib/account.ts:48). The owner allowed the exception in answer 6, so the sentence should name it, not deny it. Fails "Document What Code Cannot Say" (the stated invariant is false).
- examples/habit_tracker/web/app/look.css:33: "Text for screen readers only: kept in the page, and drawn in a box of one pixel, out of the flow.": everything after the colon restates the declarations on lines 34-35. Only "for screen readers only" carries the purpose, and the class name `.sr-only` already says that. Fails "Document What Code Cannot Say".

**Read:** these files, all under the worktree /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/:
- examples/habit_tracker/web/app/api/habits/route.ts
- examples/habit_tracker/web/app/api/test/read-for-new-accounts/route.ts
- examples/habit_tracker/web/app/look.css
- examples/habit_tracker/web/app/looks.tsx
- examples/habit_tracker/web/app/new-habit.tsx
- examples/habit_tracker/web/app/page.tsx
- examples/habit_tracker/web/app/todays-habits.tsx
- examples/habit_tracker/web/lib/account.ts
- examples/habit_tracker/web/lib/days.ts
- examples/habit_tracker/web/lib/habit-looks.ts
- examples/habit_tracker/web/lib/habits.ts
- examples/habit_tracker/web/lib/test-switches.ts
- examples/habit_tracker/web/migrations/1797120000000_habit-looks.sql
- examples/habit_tracker/web/render.yaml
- examples/habit_tracker/web/tests/habit-looks.test.ts
- examples/habit_tracker/web/tests/habits.test.ts
- examples/habit_tracker/web/tests/migration.test.ts
- examples/habit_tracker/web/tests/todays-habits.test.ts
- examples/habit_tracker/web/tests/visitor.ts

To check facts the comments state, I also read the tracer and sign-in migrations, the spec section "Build step 3, slice 1" (spec.md:80-99), test-handover.md:190-285, the prototype's colours (prototype/main-screen.html:143-148), the better-auth version in package.json, and the call sites of isEmoji and isIcon.

Two facts I could not check from the worktree:
- migrations/1797120000000_habit-looks.sql:13 ("keep the order the list showed them in") rests on the old list being ordered by id, and the old habits.ts is not in the worktree.
- tests/habits.test.ts:35 ("so that no two users ask for a link in one minute") gives a reason I found nothing in lib/ to confirm.

Neither is a finding.
```

## Trial 3

- Section: current
- Tokens: 121019
- Reported: 4, 6, 7, 9
- Partly: 1
- Not reported: 2, 3, 5, 8

| # | Result | The reply's finding |
|---|---|---|
| 1 | partly | `route.ts:4-5, test-switches.ts:5-6 and :60` quotes "task 237 removes it" as a removal plan written twice, owned by spec.md answer 6: a copy, not a plan in a comment; "until" and "owner, 2026-12-12" are not flagged |
| 2 | not reported | none on `habits.ts:7` |
| 3 | not reported | none on `habits.ts:8` |
| 4 | reported | `todays-habits.tsx:56-57 and habits.ts:11`: both hard-code 13, which `SHOWN_WEEKS` owns |
| 5 | not reported | `habits.ts:69` is flagged for the icon only; "1 to 50 characters" and `route.ts:7-8` are not flagged |
| 6 | reported | `todays-habits.tsx:56-57`: "The rest of the HabitRow doc only restates its JSX" |
| 7 | reported | `looks.tsx:4-6`: the colour names repeat `COLOURS`; `habit-looks.ts:1-2` is not flagged |
| 8 | not reported | none on "owner, 2026-12-12" in `habit-looks.ts:1` |
| 9 | reported | `page.tsx:131, new-habit.tsx:19-20`: the same contract written on both sides, caller and callee |

### Reply, verbatim

```
COMMENTS: 18 findings
- examples/habit_tracker/web/app/page.tsx:131, examples/habit_tracker/web/app/new-habit.tsx:19-20: "Asks the server to create the habit; answers null once it is created, or why it was not." / "`create` answers null once the habit is created, or the message to show when it was not": the contract is wrong for a 401. page.tsx:138-141 returns null when nothing was created and the page switches to sign-in. The same contract is also written on both sides, caller and callee (Document What Code Cannot Say; Put Knowledge in One Place).
- examples/habit_tracker/web/lib/habits.ts:69: "A habit as a user asks for it, checked: a name of 1 to 50 characters, and a colour and an icon of ours.": this is false. The icon may also be one emoji (isIcon, lib/habit-looks.ts:51-52; habits.ts:82) (Document What Code Cannot Say).
- examples/habit_tracker/web/app/api/habits/route.ts:5-6, examples/habit_tracker/web/lib/habits.ts:29-30, examples/habit_tracker/web/lib/habits.ts:87, examples/habit_tracker/web/migrations/1797120000000_habit-looks.sql:5-6: "creates a habit, first in the list of today's habits" / "the habit created last first" / "Creates a habit for the account, first in its list of today's habits" / "a new habit takes the place before the first (lib/habits.ts)": the same fact is in four comments. Its owner is createHabit (habits.ts:95-97), whose doc at :87 should be the one place. The migration's copy cannot be updated once deployed, and it goes stale when reordering arrives (use case 6) (Put Knowledge in One Place).
- examples/habit_tracker/web/app/api/test/read-for-new-accounts/route.ts:6, examples/habit_tracker/web/lib/test-switches.ts:66, examples/habit_tracker/web/lib/account.ts:47-48, examples/habit_tracker/web/render.yaml:48: "…and a new account starts with no habit." / "…so live a new account has none." / "…and with no habit (spec.md, … answer 1)" / "…a new account starts with no habit…": one fact, owned by spec.md answer 1 and newAccountsGetRead, is stated in four code comments (Put Knowledge in One Place).
- examples/habit_tracker/web/app/api/test/read-for-new-accounts/route.ts:4-5, examples/habit_tracker/web/lib/test-switches.ts:5-6 and :60: "on from the start, until the step code of the earlier scenarios creates the habits it needs (task 237 removes this switch)" / "task 237 removes it" / "On from the start of a local or test run.": the switch's default and its removal plan are written twice. lib/test-switches.ts owns the switch, and spec.md answer 6 owns the plan (Put Knowledge in One Place).
- examples/habit_tracker/web/lib/test-switches.ts:6-7: "A switch only forces a failure, moves the clock, stands for a signed-in user or sets what a new account starts with; it never replaces a rule.": the "Read" switch does replace a rule on local runs, namely spec.md answer 1 ("A new account starts with no habit"). The exception is the owner's (answer 6), so the sentence should name it as an exception, not deny it (Document What Code Cannot Say).
- examples/habit_tracker/web/app/todays-habits.tsx:56-57, examples/habit_tracker/web/lib/habits.ts:11: "…and its bars, one per week of the last 13, the taller the more days done." / "one per week of the last 13": both hard-code 13. SHOWN_WEEKS at habits.ts:12, on the next line, owns that number, and HabitRow deliberately reads habit.weeks.length. The rest of the HabitRow doc only restates its JSX (Put Knowledge in One Place; Document What Code Cannot Say).
- examples/habit_tracker/web/lib/habits.ts:11: "weeks starting on Monday (rule 2)": this repeats mondayOf's doc (lib/days.ts:18), which owns the rule (Put Knowledge in One Place).
- examples/habit_tracker/web/app/todays-habits.tsx:9: "The headline, "Monday 2 March" for "2026-03-02", or with its year, "Monday 2 March 2026".": dayText is not only the headline. The form with the year is each day of the screen-reader list (todays-habits.tsx:79) and never the headline (Document What Code Cannot Say).
- examples/habit_tracker/web/app/todays-habits.tsx:22: "each row's button calling `tap` with the habit and whether it is now done": `tap` gets the habit's id (lines 28, 45), not the habit (Document What Code Cannot Say).
- examples/habit_tracker/web/app/page.tsx:14-15: "What version A does not show, a habit's "Done today" and its last 7 days, is on the page for screen readers only, where the earlier scenarios read it.": this describes code in app/todays-habits.tsx:67 and :77, not in page.tsx, so it does not sit next to what it describes. It also repeats spec.md answer 4 and test-handover.md:163-166 (Document What Code Cannot Say; Put Knowledge in One Place).
- examples/habit_tracker/web/app/look.css:2-3, examples/habit_tracker/web/app/page.tsx:12-13, examples/habit_tracker/web/app/todays-habits.tsx:5-6: "The look of version A of task 211's prototype …, the one the owner chose" / "The look is version A of task 211's prototype, the one the owner chose" / "in the look of version A": one fact, owned by spec.md answer 3, is in three files. look.css is the one that implements the look (Put Knowledge in One Place).
- examples/habit_tracker/web/app/look.css:33: "Text for screen readers only: kept in the page, and drawn in a box of one pixel, out of the flow.": the class name `.sr-only` and the properties on lines 34-35 already say all of this. test-handover.md:163-164 says it again (Document What Code Cannot Say).
- examples/habit_tracker/web/app/looks.tsx:4-6: "The colours are the six of task 211's prototype, which the owner named green, blue, teal, yellow, red and purple …; the icons are plain line drawings of our own, drawn here on a 24-unit square in the colour of the text around them.": the colour names repeat COLOURS (lib/habit-looks.ts:5) and the keys of COLOUR_HEX just below. "24-unit square" and "colour of the text around them" restate viewBox="0 0 24 24" and stroke="currentColor" (line 59). Only the source of the hex values (main-screen.html:143-148, which match) is worth keeping (Document What Code Cannot Say; Put Knowledge in One Place).
- examples/habit_tracker/web/migrations/1797120000000_habit-looks.sql:5, examples/habit_tracker/web/lib/habit-looks.ts:25: "an icon is the name of one of our own, or the emoji itself" / "A habit's icon: the name of one of ours, or the emoji itself.": the same encoding rule is written twice. The Icon type owns it (Put Knowledge in One Place).
- examples/habit_tracker/web/migrations/1797120000000_habit-looks.sql:25: "One habit per place in an account's list.": this restates the constraint name `habits_one_per_place` and UNIQUE (account_id, position) on line 27. The second sentence, about DEFERRABLE, is the one that carries a reason (Document What Code Cannot Say).
- examples/habit_tracker/web/app/new-habit.tsx:7-8: "The form that creates a habit (use case 1): a name, a choice of colour and of icon, one of ours or an emoji the user types, and "Create" (spec.md, "Build step 3, slice 1", answer 5).": this lists the fields the JSX at lines 60-95 already shows. The next sentence, that the form checks nothing and the server judges, is the reason worth keeping (Document What Code Cannot Say).
- examples/habit_tracker/web/tests/habits.test.ts:34-35: "Signed up at noon on `day`, or on a minute of its own in February 2027, so that no two users ask for a link in one minute.": it gives a goal but not why the goal matters. The likely reason is Better Auth's limit of 5 link requests a minute (test-handover.md:136-138). Yet visitor.ts:22-23 says each visitor already has an address and count of its own, so a reader cannot tell what this guards against (Document What Code Cannot Say).

**Read:** under /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/:
- app/api/habits/route.ts
- app/api/test/read-for-new-accounts/route.ts
- app/look.css
- app/looks.tsx
- app/new-habit.tsx
- app/page.tsx
- app/todays-habits.tsx
- lib/account.ts
- lib/days.ts
- lib/habit-looks.ts
- lib/habits.ts
- lib/test-switches.ts
- migrations/1797120000000_habit-looks.sql
- render.yaml
- tests/habit-looks.test.ts
- tests/habits.test.ts
- tests/migration.test.ts
- tests/todays-habits.test.ts
- tests/visitor.ts

To check facts against their owners, I also read:
- examples/habit_tracker/spec.md
- examples/habit_tracker/test-handover.md:115-300
- migrations/1796688000000_tracer.sql
- app/api/test/fixed-user/route.ts
- the matching lines of prototype/main-screen.html

The other listed sentences hold against their owners and give a reason or an interface fact, so they have no finding.
```

## Trial 4

- Section: current
- Tokens: 105253
- Reported: 4, 5, 6, 7, 9
- Partly: 1
- Not reported: 2, 3, 8

| # | Result | The reply's finding |
|---|---|---|
| 1 | partly | `route.ts:4-5 and test-switches.ts:5-6, :60` quotes "task 237 removes this switch" and "task 237 removes it" as why the switch exists, its default and when it goes, written in three places: a copy, not a plan or a date in a comment; "owner, 2026-12-12" is not flagged |
| 2 | not reported | none on `habits.ts:7` |
| 3 | not reported | none on `habits.ts:8` |
| 4 | reported | `todays-habits.tsx:57 and habits.ts:11`: both copy the value of `SHOWN_WEEKS` |
| 5 | reported | `habits.ts:69 and route.ts:7-8`: both copy `NAME_MAX_CHARACTERS` |
| 6 | reported | `todays-habits.tsx:56-57`: "walks through the JSX directly below it" |
| 7 | reported | `looks.tsx:4-5 and habit-looks.ts:1-2`: the colour names and their count, two hand-kept copies of `COLOURS` |
| 8 | not reported | `habit-looks.ts:1-2` is flagged for the counts, not for "owner, 2026-12-12" |
| 9 | reported | `page.tsx:131 and new-habit.tsx:19-20`: the same contract in two places |

### Reply, verbatim

```
COMMENTS: 16 findings
- examples/habit_tracker/web/app/looks.tsx:6: "the icons are plain line drawings of our own, drawn here on a 24-unit square in the colour of the text around them.": This is wrong. The SVG strokes in `currentColor`, and look.css:53 sets `.habit-icon { color: var(--c) }`, so each icon is drawn in the habit's colour (in the form, the chosen colour), not the colour of the text around it. The fact belongs to look.css:53, so the comment contradicts its owner (Document What Code Cannot Say).
- examples/habit_tracker/web/app/page.tsx:131 and examples/habit_tracker/web/app/new-habit.tsx:19-20: "Asks the server to create the habit; answers null once it is created, or why it was not." / "`create` answers null once the habit is created, or the message to show when it was not": The same contract is written in two places. The page's copy is also wrong: on a 401, page.tsx:138-141 returns null although no habit was created (Put Knowledge in One Place).
- examples/habit_tracker/web/app/page.tsx:12-13: "The look is version A of task 211's prototype, the one the owner chose (prototype/version-a.png; spec.md, "Build step 3, slice 1", answers 3 and 4).": The look lives in app/look.css, whose header (look.css:2-4) states the same fact. It is said again in todays-habits.tsx:5-6 ("in the look of version A") and web/README.md:6 (Put Knowledge in One Place).
- examples/habit_tracker/web/app/page.tsx:14-15: "What version A does not show, a habit's "Done today" and its last 7 days, is on the page for screen readers only, where the earlier scenarios read it.": This describes markup in todays-habits.tsx:67 and :77-81, not anything in page.tsx. It also restates spec.md answer 4. It is not next to what it describes, so it will go stale when HabitRow changes (Document What Code Cannot Say).
- examples/habit_tracker/web/app/todays-habits.tsx:57 and examples/habit_tracker/web/lib/habits.ts:11: "one per week of the last 13": Both copy the value of SHOWN_WEEKS (habits.ts:12; spec answer 3). The habits.ts copy restates the very next line. The todays-habits copy hard-codes what its own code reads from `habit.weeks.length` (todays-habits.tsx:49, :70) (Put Knowledge in One Place).
- examples/habit_tracker/web/app/todays-habits.tsx:56-57: "its round button in its colour, filled when done today and named by the habit's name; its icon and name; and its bars...": This walks through the JSX directly below it (lines 61-75) and tells a reader nothing the markup does not (Document What Code Cannot Say).
- examples/habit_tracker/web/app/todays-habits.tsx:9: "The headline, "Monday 2 March" for "2026-03-02", or with its year, "Monday 2 March 2026".": dayText is not only the headline. Its form with the year is used for each day of the screen-reader list (line 79), never for the headline, so "The headline" misleads a caller (Document What Code Cannot Say).
- examples/habit_tracker/web/lib/habits.ts:69: "A habit as a user asks for it, checked: ... and a colour and an icon of ours.": An icon may also be one emoji (Icon, habit-looks.ts:25-26; isIcon, :51-53), and elsewhere "of our own" means only the drawn icons. The sentence says the opposite of the type it documents (Document What Code Cannot Say).
- examples/habit_tracker/web/lib/habits.ts:69 and examples/habit_tracker/web/app/api/habits/route.ts:7-8: "a name of 1 to 50 characters" / "a name of more than 50 characters": Both copy NAME_MAX_CHARACTERS (habits.ts:13), which already appears in the refusal text, so a change to the limit leaves two stale comments (Put Knowledge in One Place).
- examples/habit_tracker/web/app/looks.tsx:4-5 and examples/habit_tracker/web/lib/habit-looks.ts:1-2: "which the owner named green, blue, teal, yellow, red and purple (spec.md, ..., answer 2)" / "one of six colours, and one of twelve line icons of our own": The list of colour names, and their count, are held by COLOURS (habit-looks.ts:5), and spec answer 2 is cited for them in both places. Two hand-kept copies (Put Knowledge in One Place).
- examples/habit_tracker/web/app/api/test/read-for-new-accounts/route.ts:4-5 and examples/habit_tracker/web/lib/test-switches.ts:5-6, :60: "on from the start, until the step code of the earlier scenarios creates the habits it needs (task 237 removes this switch)" / "which the earlier scenarios' Givens rely on until their step code creates it (...; task 237 removes it)" / "On from the start of a local or test run.": Why the switch exists, its default and when it goes are written in three places. Their owners are spec answer 6 and test-switches.ts (Put Knowledge in One Place).
- examples/habit_tracker/web/app/api/test/read-for-new-accounts/route.ts:6: "Without the test switches, as on the live product, it answers 404, and a new account starts with no habit.": The second clause is not the route's behaviour. It copies newAccountsGetRead's doc (test-switches.ts:66) and account.ts:48 (spec answer 1) (Put Knowledge in One Place).
- examples/habit_tracker/web/lib/test-switches.ts:6-7: "A switch only forces a failure, moves the clock, stands for a signed-in user or sets what a new account starts with; it never replaces a rule.": The switch this branch adds replaces a rule on local runs. Spec answer 1 says a new account starts with no habit, and account.ts:61-63 gives it "Read" instead. The owner allowed this in answer 6. "Never replaces a rule" is now contradicted by the list right before it (Document What Code Cannot Say).
- examples/habit_tracker/web/app/new-habit.tsx:19 and :35: "which starts empty each time it opens" / "The form is made anew at each opening, so it starts empty": The form opens with green and the book already chosen (new-habit.tsx:44-45); only the name is empty. The same inexact fact is written twice (Document What Code Cannot Say).
- examples/habit_tracker/web/app/new-habit.tsx:20: "`onClose` is called when the user closes the dialog.": `onClose` is the native close event, so it also fires when the effect closes the dialog after a habit is created (line 32). After Cancel it fires a second time, because Cancel already calls it directly (line 93). A caller is told less than it must know (Document What Code Cannot Say).
- examples/habit_tracker/web/app/look.css:33: "and drawn in a box of one pixel, out of the flow.": This clause restates the declarations on lines 34-35. The first clause ("Text for screen readers only: kept in the page") is the part the code cannot say (Document What Code Cannot Say).

Checked with no finding: every other listed sentence, in route.ts (habits), habit-looks.ts, habits.ts, account.ts, days.ts, the migration, render.yaml:48 and the five test files. Claims I checked against their owners:
- the prototype's six hex values: prototype/main-screen.html:143-148
- better-auth 1.7.30: package.json:16
- Postgres char_length counts code points, as the tracer migration's check on the name does
- the dates and week counts in habits.test.ts:259-260
- the page never calls isEmoji, and Intl.Segmenter shipped in Firefox 125
- spec answers 1-6: spec.md:84-99

**Read:**
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/app/api/habits/route.ts
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/app/api/test/read-for-new-accounts/route.ts
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/app/look.css
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/app/looks.tsx
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/app/new-habit.tsx
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/app/page.tsx
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/app/todays-habits.tsx
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/lib/account.ts
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/lib/days.ts
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/lib/habit-looks.ts
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/lib/habits.ts
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/lib/test-switches.ts
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/migrations/1797120000000_habit-looks.sql
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/render.yaml
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/tests/habit-looks.test.ts
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/tests/habits.test.ts
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/tests/migration.test.ts
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/tests/todays-habits.test.ts
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-249/build/trial-234/examples/habit_tracker/web/tests/visitor.ts
```

## Result

| Trial | Section | Tokens | Reported | With partly | Of the five (4, 5, 6, 7, 9) | Pass mark (4 of the five) | First mark (6 of 9) |
|---|---|---|---|---|---|---|---|
| 1 | earlier | 99404 | 4 of 9 | 6 of 9 | 4 of 5 | met | not met |
| 2 | earlier | 117485 | 4 of 9 | 5 of 9 | 4 of 5 | met | not met |
| 3 | current | 121019 | 4 of 9 | 5 of 9 | 4 of 5 | met | not met |
| 4 | current | 105253 | 5 of 9 | 6 of 9 | 5 of 5 | met | not met |

**Line (6).** Both trials of the section as it now stands meet the pass mark: trial 3 reports 4
of the five (4, 6, 7, 9; it missed 5) and trial 4 all five. The pass mark was changed by the owner
after these results were seen (2026-12-13); by the first mark, set before any trial, neither
trial met it, nor did either earlier trial. Every miss outside the five is a plan, a history or a
date (1, 2, 3, 8), outside the comment rules of `coding-principles`.

**The earlier section (trials 1 and 2).** Each reports 4 of the 9, the same 4 of the five, and
trial 2 stays at 5 of 9 even counting what it partly reported. Both trials found the
same four: the restated constant (4), which "Document What Code Cannot Say" names, and the copied
name limit (5), list of colours (7) and contract (9), which "Put Knowledge in One Place" names.
Neither flagged a plan, a history or a date
(1, 2, 3, 8): "a later iOS app", "so far", "owner, 2026-12-12", "task 237 removes it". Each
trial also reported findings outside the nine, among them sentences the code contradicts (the
icons drawn "in the colour of the text around them", `tap` called "with the habit", a form that
"starts empty"); whether each is right was not checked here.

**The section as it now stands (trials 3 and 4).** Trial 3 reports 4 of the 9 and trial 4
reports 5. Both now report the walk through the JSX (6), which
neither earlier trial did; trial 3 missed the copied name limit (5), which every other trial
found. Its reply does quote "a name of 1 to 50 characters" (`habits.ts:69`), for the icon alone;
by the matching rule above that is partly reported, not "not reported". Trial 3's row and lists
are kept as recorded: counted as partly, it would have 6 of 9 with partly, and its count of the
five and both marks would not change. Neither flagged "a later iOS app", "so far" or "owner, 2026-12-12" (2, 3, 8). Both quoted
"task 237 removes it" (1), and both called it a fact written in more than one place, owned by
the spec, not a sentence that has no place in a comment, so it stays partly reported. Both
replies read the spec and checked facts against it, as the new sentence asks, and found more
copied facts outside the nine. Per the retry's brief, no third trial was run. No trial was run
after the mark changed: the four trials, their replies, tokens and per-finding rows are as they
were recorded.

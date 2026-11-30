# Tool checks

Run these only when the user asks for one. Report only on functions the change
added or modified, as Design findings, and afterward remove the files the run
created (check `git status`) unless the repo keeps them.

- Test strength: run a mutation tester (such as
  [mutator](https://github.com/unclebob/mutator)) on the changed files, naming
  the tests that cover them so each mutant doesn't run the whole suite. Report
  uncovered lines and surviving mutants, with the mutant as the scenario ("if
  `<=` became `<`, no test would fail"). For each, give an input that would
  expose it, as a test to add. If you can't find one, say so and explain why
  no input can (for example, `>= 50` already implies `> 0`); leave any
  decision to delete code to the user.
- Duplication: run a structural duplicate finder (such as
  [dryer](https://github.com/unclebob/dryer)) on the whole tree, since dryer's
  `--changed` compares changed files only with each other, and keep pairs
  where one side is in the change. For each pair, ask whether one rule
  changing would force both to change together. Report it as duplicated
  knowledge only if so, naming the shared rule; code that merely looks alike
  is not a finding.
- Complexity: run a CRAP scorer (such as
  [crapper](https://github.com/unclebob/crapper)) on the changed files. Treat a
  score of 10 or more as a pointer for review, not a target. Where coverage is
  low, report the branches no test reaches as tests to add. Where cyclomatic
  complexity is 10 or more, suggest a split only when a subtask can be pulled
  out as a cleaner abstraction; otherwise say the complexity is inherent and
  leave it.

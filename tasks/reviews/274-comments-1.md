COMMENTS: 6 findings

All paths are under /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-274/examples/habit_tracker/.

- scenarios/steps/product.ts:431-433, web/tests/start-product.ts:33-35, scenarios/tests/free-port.spec.ts:1-2, web/tests/free-port.test.ts:1-2: "Asked for any port, macOS may give one that another program's connection uses, which is then refused by number, or one a program holds on 127.0.0.1 alone, where a request to localhost would reach that program." / "Asked for any port, macOS can give out one another program uses.": "Put Knowledge in One Place". One fact about macOS is written four times. The fact is right (it matches the notes of tasks/274.json) and is worth a comment at `freePort`. Each test header repeats what the doc of the `freePort` it imports already says, so that sentence can go from both headers. The two function docs have already drifted: only start-product.ts says "such as an editor". Neither function doc says that the other copy exists; only the test headers do. The two functions are separate on purpose (task 274's notes), so one doc could hold the reason and the other point to it.
- scenarios/steps/product.ts:433, web/tests/start-product.ts:35-36: "So each port is tried again by number both ways, and passed over when refused.": "Document What Code Cannot Say". It tells the steps of the loop right below it, not what a caller must know; the first sentence of the doc already gives the contract. "Both ways" is also never defined: the reader needs the body to learn it means all addresses and 127.0.0.1.
- scenarios/steps/product.ts:447, web/tests/start-product.ts:50: "Listens on the port for a moment, any free one for 0, on `host` or else on all addresses, and gives its number.": "Document What Code Cannot Say". "Any free one for 0" contradicts the doc of `freePort` just above, which exists because the port given for 0 may not be free. It should say "one the system picks for 0". The rest of the sentence is fine.
- scenarios/tests/free-port.spec.ts:2-3, web/tests/free-port.test.ts:2-3: "No test can make it do so at will, so here the test holds a port itself and only the giving out is played; whether the port is then refused is the system's own answer.": "Put Knowledge in One Place". This is a good reason and it is true of the code, but it is written word for word in both files, and scenarios/README.md:42-43 repeats part of it ("The test holds the port itself"). Each header already points to the other file, so one can keep the reason and the other only the pointer.
- scenarios/tests/free-port.spec.ts:9, web/tests/free-port.test.ts:9: "Listens on a port until closed, on the one address given or on all of them.": "Document What Code Cannot Say". It fails the deletion test: the name `holdPort(host?)`, its `Promise<Server>` type and the one `listen(0, host, ...)` call say it, and the test's own table pairs "all addresses" with `undefined`.
- scenarios/playwright.config.ts:20: "What the step code relies on to start a product, checked by itself (README.md).": "Document What Code Cannot Say" and "Put Knowledge in One Place". The project name `step-code` and its folder `./tests` say most of it, and scenarios/README.md:41-43 and :78 own the rest. It is also less exact than its owner: README.md:78 says "the tests of the step code itself", while this line speaks of something the step code relies on, though `freePort` is part of the step code.

Judged with no finding:
- The first sentence of each `freePort` doc (product.ts:431, start-product.ts:33): it is the contract.
- The first sentence of each test header.
- The pointers between the two test files (free-port.spec.ts:3-4, free-port.test.ts:3-4): a dependency between packages that the code cannot show, and both paths exist.
- The `givingOut` doc (line 18 in both test files): it says which server gets the port and what `gaveOut` means, and it matches the body.

**Read:**
- scenarios/playwright.config.ts
- scenarios/steps/product.ts
- scenarios/tests/free-port.spec.ts
- web/tests/free-port.test.ts
- web/tests/start-product.ts

Checked against scenarios/README.md and tasks/274.json, plus a search of the worktree for the same facts. I ran no code; the macOS facts were checked against the task file only.

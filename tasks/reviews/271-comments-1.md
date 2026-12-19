COMMENTS: 3 findings

- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-271/examples/habit_tracker/scenarios/records/271-live-curl.sh:6-7: "Every request is a read or one the product must refuse, and none would change anything if the refusal were missing: a body is one its endpoint answers 400 to, an id names nothing, and the event is of a type the product does nothing with.": fails "Document What Code Cannot Say". The rule is worth keeping for whoever adds a request, but the reasons given do not cover every request.
  - `POST /api/payment/manage` (line 52) has no body, no id and no event. With the sign-in check missing it would run `startManaging`, which opens a customer portal session at Stripe for an account with the full version (`web/lib/payment.ts:69-74`, `web/lib/stripe.ts:117-118`). It would be harmless for the fixed user only while that user has no full version and no card still being tried.
  - `POST /api/test/google/token` (line 85) also has no body or id. It is harmless because it only answers and stores nothing.
  - The bodies that are sent do get a 400, the ids do name nothing, and the event type is ignored (`web/lib/stripe.ts:164-174`).
  - The same fact is also in `271-live-curl.txt:33-34` ("each request still changed nothing, as its body is refused or its id names nothing"), with the same gap. The rule it follows is in the notes of `tasks/271.json:6`. "Put Knowledge in One Place": correct it in the script, and let the record point there.

- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-271/examples/habit_tracker/scenarios/records/271-live-curl.sh:8: "It holds no key: the false signature is made with the made-up secret below.": fails "Document What Code Cannot Say" (no comment the code already says). Line 42 says it itself: the variable is `false_signature` and the secret is the literal `'a made-up secret'`. `271-live-curl.txt:22-23` states the made-up secret again. Deleting the sentence loses nothing.

- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-271/examples/habit_tracker/scenarios/records/271-live-curl.sh:4: "Prints each request as a command, its body and its HTTP status, and exits 1 when an answer is not the one expected.": fails "Document What Code Cannot Say" (an interface comment must tell the caller what is true). This one is small and about wording. "Its body" reads as the request's body, but the script prints the answer's body and status (lines 24-25). The request's body appears only inside the printed command. "the answer's body and HTTP status" would be right. The exit code part is correct (lines 87-90).

No finding on the other listed lines:
- **Lines 2-3:** what the script is for and how to call it. This is correct, and the address matches `DEPLOY.md:10`.
- **Line 5:** empty.
- **Line 13:** the arguments of `expect`, which a bash function cannot declare. They match lines 15-16 and 24.
- **Line 40:** a reason the code does not give. It is correct: the signature is made over `t.body` with the current time, so it is inside the five minutes `web/lib/stripe.ts:148-156` allows, and only the secret is wrong.

I read the code and ran nothing.

**Read:** /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-271/examples/habit_tracker/scenarios/records/271-live-curl.sh

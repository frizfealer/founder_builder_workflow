# Architecture Notes — Sunrise Café Reservation Agent

Written against the Agent Spec folder `.claude/skills/agent-spec/examples/cafe/spec/`.

## Scope

**Capabilities covered by the vision:** Book a table at Sunrise Café in conversation: hold a table while the visitor decides, book it once the visitor says yes, and release a hold the agent placed (index.md). The spec names no roadmap capability.

**This update:** task 178, the booking-only agent deployed for 3 to 5 testers: a text-only web chat page with a streamed reply, one hosted service and a hosted Postgres on Render, every conversation recorded to an MLflow server only the owner reads, an access code per tester and a daily spending cap (AD-6 to AD-9), decided by the owner on 2026-12-03. The repeat of task 163 (AD-5) is built (tasks 181, 182). The next tracers are the deployment's slices, which to-tickets cuts.

**Non-goals for these slices:**
- the yes button and the time list of AD-2 (the first web chat is text-only, AD-6);
- lookup, cancel and change (tasks 168 to 170);
- a conversation that survives a restart of the service (AD-6);
- more than one process or instance of the agent service (AD-6);
- opening hours and combining tables (R6), and ids that cannot be guessed (R7);
- a separate network service for the booking system (AD-3).

## Drivers

- **D1 — A booking needs a yes that covers the exact terms of the held proposal: café, date, time, party size and name. A change to any of them after the yes voids it.** A bare "visitor said yes" flag would still read as a yes after the party size changes. Source: `rules.md R-03, R-04; claims.md C-08, C-09`
- **D2 — A call to the booking system that gets no answer is sent once more, and is its own outcome only when the repeat also gets no answer.** The repeat does the call's work at most once: one hold request becomes at most one hold, one hold at most one reservation, and a released hold stays released. When the repeat is answered, its answer is the call's outcome. When it also gets no answer, the hold may have held the table, so nothing is proposed for it; the booking is reported as neither booked nor not booked; a release leaves the earlier hold in place or not; and no further hold, booking or release call is sent in the conversation. The agent says "booked" only from a "booked" answer, with its confirmation id. Source: `rules.md R-01, R-05, R-06, R-09, R-11, R-16; claims.md C-02, C-04, C-05, C-06, C-13, C-35`; the owner's word of 2026-12-01 and 2026-12-02 in `tasks/163.json`, which the spec does not say yet (findings F9 to F12 of `spec_findings.json`)
- **D3 — A conversation holds at most one table, and the old hold is released before a new one is placed.** Source: `rules.md R-04, R-06, R-07; claims.md C-12`
- **D4 — After a hold expires, the agent holds again once, and gives up after a second expiry.** The count is kept per table, a table being its date, time and party size, and must survive across turns of the conversation. Source: `rules.md R-10; claims.md C-03, C-10`
- **D5 — No hold is placed for a party of more than 8.** Source: `rules.md R-02; claims.md C-07`
- **D6 — The agent cannot change or cancel a reservation that exists.** It is given no means to. Source: `rules.md R-08; claims.md C-11`
- **D7 — The visitor talks to the agent instead of filling a reservation form.** This limits how many questions become a fixed set of choices. Source: `index.md` ("without knowing the café's booking rules"), `product-idea.md` ("should not need to ... fill out a traditional reservation form")
- **D8 — No two live holds or bookings are for the same table with overlapping time ranges.** A hold or booking covers its start time plus the sitting length (AD-3). The store itself enforces it, so it holds when two programs share the store. The conversation that loses the race gets another table that seats the party, or "taken" when none is free. Source: `implicit, confirmed by the user after slice 119; claims.md C-01`
- **D9 — A database error or a database call that runs past its time limit is a call that got no answer, not a crash.** On a hosted Postgres a connection can drop or a statement can hang, and the call may have done its work before its answer was lost. The visitor then gets the repeat of AD-5 and, when that also fails, the reply of R-16, never a stopped program. Source: `rules.md R-16; claims.md C-01, C-04, C-05`; the owner's word in `tasks/178.json`
- **D10 — A trace and a booking hold a tester's name and words. Only the owner reads them, testers are told before their first message that their conversations are saved and read, and both are deleted 90 days after the tester round ends.** Source: the owner, 2026-12-03 (task 178)
- **D11 — Only a holder of an access code reaches the agent, and the Claude API spend of a day stays under 10 US dollars.** Each tester has a code of their own, so a conversation is known to be that tester's and one code can be withdrawn alone. Source: the owner, 2026-12-03 (task 178)
- **D12 — The visitor sees the agent at work while its turn makes model and tool calls, then the reply as it is written.** Source: the owner's word in `tasks/177.json` and `tasks/178.json` ("most AI app nowadays are streaming")

Judged to need no special structure:
- A visitor who leaves without withdrawing leaves a hold in place. It lapses 10 minutes after it was placed (C-03), because the booking system compares its stored expiry with the clock whenever the hold or its table is used (AD-3), so no clean-up job is needed.
- Load: 3 to 5 testers need no more than one process (AD-6).

Constraint: the booking system is part of this product, built from the ground up, not an outside system owned by Sunrise Café (the user's ruling after slice 119). It is the system of record for every hold and reservation. The booking tools keep no reservation book of their own. The claims about what the booking system answers (C-01 to C-05) stay, and are what the product's booking system must do. claims.md's Systems table names this product as the booking system's owner (finding F1, applied).

Constraint: the service, its Postgres and the MLflow server run on Render, the owner's choice of 2026-12-03 (task 178). The owner creates the Render account, the Anthropic API key and the access codes.

## Architecture Vision

```text
Tester's browser: web chat page (text only)
  |  access code, typed messages; the turn streamed back
  v
Agent service (one process on Render) ------- Claude API (Anthropic)
  |  access and spend guard: code, daily cap
  |  open conversations, in memory
  v
Conversation agent (AI model)
  |  asks the tools to hold, book or release      one trace per turn
  v                                               ----------------> MLflow server (Render, owner's login only)
Booking tools with the conversation's booking record                     |
  |  direct call, one interface: hold, book, release                     |
  v                                                                      |
booking system (a module of the same program)                            |
  |                                                                      |
  v                                                                      v
Postgres server on Render: the café's database (holds, reservations, spend per day)
                           and MLflow's own database (traces)
```

- **Web chat page and agent service** (AD-6): the service serves the page and keeps each open conversation in memory. It streams each turn to the page: a sign of work while model and tool calls run, then the reply's text as it is written (D12). It turns a failed model call into a fixed reply (AD-7).
- **Access and spend guard** (AD-9): lets in only a request with a known access code, tags the conversation with that code's tester label, and refuses new turns once the day's spend reaches the cap.
- **MLflow server** (AD-8): a second Render service, behind its own login, that receives one trace per turn (task 177) and only the owner reads.
- **Channel** shows the agent's messages and passes typed messages to the conversation agent. On a channel with buttons it also shows the yes button, and a press goes straight to the booking record as a yes that names the proposal it was shown for, without the AI model reading it (AD-2). The first web chat is text-only (AD-6).
- **Conversation agent** asks for the details, reads typed changes and withdrawals, chooses which tool to call, and tells the visitor what each outcome means. It never reaches the booking system except through the booking tools. On every turn it is told today's date with its weekday and the time now, from the clock the booking system reads, in the café's time zone (R-15).
- **Booking tools** are the only part that calls the booking system. They keep the conversation's booking record: the held table and its terms, the yes and the proposal it answers, the number of re-holds, and how each call ended (answered or unanswered). They refuse any call the rules forbid (AD-1), and send a call that got no answer once more (AD-5).
- **Booking system** is a module of the product, in the same program. It holds, books and releases tables as C-01 to C-05 say, and it is the only part that reads or writes holds and reservations. It knows nothing of conversations, yeses or re-hold counts (AD-3). A database error or timeout in a call comes back to the booking tools as no answer (D9, AD-7).
- A call that got no answer is sent once more by the booking tools, in the same turn, with the same hold id or request key (AD-5). Only when the repeat also gets no answer does the call come back to the conversation agent as "unknown", separate from success and failure, and the tools send no third call.

## External systems

- **booking system** — part of this product, not an outside system (AD-3); reached only by the booking tools, by a direct call through one interface, which use hold a table, book the held table, and release a hold.
- **AI model** — Anthropic, through the Claude API; called by the agent service with the Anthropic SDK's stream helper to write the agent's replies (AD-6). A call that fails after the SDK's own retries, or that stops for a refusal or for too many tokens, ends the turn with a fixed reply (AD-7, R-17).

## Significant Decisions

### AD-1 — The booking tools check the rules before calling the booking system

**Decision:** We will give the conversation agent booking tools that check the rules themselves, not plain tools that pass every request on. The tools keep the conversation's booking record and refuse:
- a hold while another table is held, or for a party over 8 (R-02, R-06);
- a hold whose start time is not on the hour or the half hour (finding F2 of `spec_findings.json`);
- a hold whose start is outside the allowed window, at least 30 minutes and at most 60 days from now on the café's clock, also a hold again after an expiry or the hold of a changed table; a change to such a start, as to a time in between, first releases the held table (R-14, C-28, C-29). The window is not checked again at the booking (C-26);
- a booking unless a yes on record covers exactly the held proposal's terms (R-03, R-04);
- any hold, booking or release call, and so any change, after a hold, booking or release call and its repeat (AD-5) both got no answer (R-16), since a booking call may have made the hold a reservation, and a hold it did not book lapses by itself (R-08, C-03);
- a third hold of the same table after expiries (R-10).

No tool changes or cancels a reservation that exists (R-08).

**Why / Trade-off:** D1 to D6 then hold even when the AI model misreads a message or retries on its own, and tests can check them against the tools alone, the same way every time. Without this decision, a Hold ticket and a Book ticket could put the same check in different places, one in the model's instructions and one in code. We accept one more piece of code between the model and the booking system, and some rules written twice: once in the instructions, so the model asks for the right call, and once in the tools, which have the final say. Tests of the tools prove nothing about how the agent words an outcome to the visitor (R-05, R-09). That needs conversation tests against the scenarios.

**Status:** Accepted. The user chose the checking tool in the first pass. The refusals after a call that got no answer wait for its repeat on the owner's decision of 2026-12-02 (AD-5).

**Revisit when:** a second capability, such as changing a reservation, needs checks that do not fit one conversation's booking record, or the booking system is made to enforce one of these rules itself.

### AD-2 — The yes is a button; the other answers stay typed

**Decision:** We will make one of the agent's questions a closed choice and leave the rest as free text.
- **The yes to the proposal** is a button tied to the exact proposal shown. On a channel that shows buttons, only the button press counts as the yes. A typed "yes" books nothing, and the agent points the visitor to the button. On a channel that shows no buttons, a typed reply that only says yes to the proposal just shown counts as the yes. A yes that also changes something counts as a change, which needs a new proposal and a new yes (R-04). Each new proposal, including the one after an expired hold (R-10), gets a new button. A press of an older proposal's button is refused, as R-03 has it: a yes to an earlier proposal books nothing.
- **The time** is picked from a list on a channel that shows buttons, as the yes is a button. The list shows the start times on the hour and the half hour, not which tables are free (R5). On a channel without buttons, the time is typed. Like the yes button, the list waits for a channel with buttons (AD-6).
- **Typed:** date, the time on a channel without buttons, party size (also when asked again after a party over 8), name, a change to the proposal, and withdrawing.

**Why / Trade-off:** On a channel with buttons, the yes reaches the booking record as an event that names its proposal, so D1 does not depend on the AI model reading a message right, and a yes can never carry a hidden change. Keeping everything else typed serves D7. Without this decision, a Propose ticket could show a button while a Book ticket reads the yes from the model's interpretation of text. We accept two ways of giving the yes, so the agent must know which kind of channel it is on, and each kind needs its own tests. On a channel without buttons the yes still depends on the model's reading, so a tracer on a button channel is no evidence for a text-only one. The spec says what the yes counts for (R-03: only the proposal the agent last showed); how the visitor gives it on each kind of channel stays here, on the user's ruling of 2026-11-24 that channels are how visitors interact.

**Status:** Accepted. The user chose the yes button, and decided that only the button counts where a button is shown and a typed yes counts elsewhere. On 2026-11-24 the user took the list of free tables out of this decision and out of the first version ("leave search out"); it is now R5. After slice 119 the user added the time list on a channel with buttons. On 2026-12-03 the owner chose a text-only web chat for the first testers (AD-6), so the typed yes of a channel without buttons is the one in use, and the button and the time list wait.

**Revisit when:** the tester traces show a typed yes misread (R4), or conversation tests show visitors on a button channel stalling because their typed yes did not book, or the café chooses a channel that cannot show buttons.

### AD-3 — The booking system is a module of the product, on Postgres

**Decision:** We will build the booking system as a module of the same program as the agent, and make it the system of record for every hold and reservation, stored in Postgres.
- **Reach:** the booking tools call it directly through one interface: hold a table, book the held table, release a hold. It is the interface they called before the module was built (a call in, an answer or no answer back), with one addition: a hold call carries a request key (AD-5). There is no separate network service yet.
- **Owner of each part:** the module owns tables, holds and reservations. The conversation's booking record (the held proposal, the yes, the re-hold count, how each call ended) stays in the booking tools (AD-1).
- **Tables:** the café's tables are a list in the store, each with its number of seats, which the café can change without a code change. The first version has two tables for 2, two for 4 and one for 8.
- **What a hold covers:** a hold or a booking is for one table and a time range, from its start to its start plus the sitting length. The sitting length is one setting, 90 minutes in the first version. A start time must be on the hour or the half hour. The booking tools refuse any other start time before calling (AD-1). The module also rejects one as an input error, as a safety net, not as an answer of the booking system; the agent is not expected to see it, and C-01 keeps its three answers. It rejects a hold whose start is outside the allowed window on its clock the same way (R-14).
- **Which table:** a hold gets the smallest free table that seats the party. If no table that seats the party is free for the whole range, the answer is "taken".
- **How a hold lapses:** each hold stores its expiry time, 10 minutes after it was placed (C-03). The module reads the time from a clock it is given. A booking compares the hold's expiry with the clock inside its transaction, and answers "hold expired" when it has passed. No background job removes holds.
- **No double hold (D8):** a Postgres exclusion constraint refuses any two live holds or bookings for the same table whose ranges overlap. A constraint cannot read the clock, so placing a hold first deletes every expired hold whose range overlaps the requested one, then picks the table and inserts the hold, in the same transaction. If the constraint refuses the insert because another conversation took that table meanwhile, the hold tries the next smallest table that seats the party; it answers "taken" only when none is left.

**Why / Trade-off:** D8 then holds even when two programs share the store, and holds and reservations survive a restart. One interface keeps the booking tools and their tests unchanged (D2), and lets the module move behind a network service later without touching them. Checking expiry when a hold is used leaves no job to deploy or watch. We accept a Postgres server for every test run (AD-4) and every deployment. SQLite would need no server and would satisfy D8 for one program; Postgres is the user's stack and keeps D8 when a second program shares the store. Overlapping ranges need an exclusion constraint over a range column (Postgres's btree_gist extension), which SQLite does not have. Giving the smallest table that fits keeps larger tables for larger parties, and costs a retry on the next table when two conversations race for the same one. An expired hold stays in the store as a row until a hold overlapping its range is placed or the hold is booked, so anything that reads holds straight from the store must compare expiry with the clock itself. Since the call is in-process, a call gets no answer only when a switch withholds it (AD-4), the program crashes, or, once deployed, the database fails or times out (AD-7); the module itself never times out.

**Status:** Accepted. The request key of a hold call is the owner's decision of 2026-12-02 (AD-5). The rest is the user's starting position after slice 119, with the user's two corrections: the constraint is per table, and placing a hold clears expired holds in the same transaction. The table list, the time range, the sitting length, the start times and the smallest-table choice are the user's answers to finding F2 of `spec_findings.json`.

**Revisit when:** a second program or a separate service must reach the booking system (it then becomes a network service, and no answer becomes a real timeout), a report or staff screen needs live holds without going through the module, or the café needs opening hours or combined tables (R6).

### AD-4 — The café's tests run against the real booking system, on a throwaway Postgres

**Decision:** We will run the café's scenario tests and the booking tools' tests against the booking module itself.
- At the start of a test run, the tests create a Postgres server in a temporary folder from the installed binaries (initdb, pg_ctl), listening only on a Unix socket in a folder of its own, and delete the server at the end of the run. A run a test starts, such as a run of pytest or of a harness script, uses the server of the run that started it rather than start one of its own. It finds the binaries on PATH, else where a Debian or Ubuntu package puts them, off PATH; if they are in none of those places, the run fails and names every place it looked. When the tests run as root, as in a Claude Code cloud session, it runs the binaries as the machine's `postgres` user, by runuser, since both refuse root.
- Each test gets a store of its own, a schema of the server's one database, the only schema its connections' search_path names, made with the café's table list and no holds or reservations, and dropped when the test ends (task 148: a database copied from a template took about 45 ms a test, most of the suite's time).
- Failures are forced by switches on the booking system, which only force a failure: a clock the test can move, for a hold that has expired, and each send of a call, the repeat of AD-5 included, whose answer is withheld after it did its work or did not, as the scenario's World line says.
- A test can set its own table list, so a scenario that needs "taken" can use a café with one table.
- Whether a table is free and when a hold lapses move from the harness's stand-in into the module. What is left of the stand-in keeps no booking logic (DECISIONS.md, "What a product's tests run against").

**Why / Trade-off:** the tests then check the booking rules against the code that ships, and no second implementation in the harness can drift from it. A server of the tests' own shares nothing with the Postgres the user already runs on port 5432, and needs no daemon. We accept about 1 to 2 seconds to start each test run and a schema made per test, and every machine that runs the tests needs Postgres binaries, on PATH or where a package puts them, and, when it runs the tests as root, a `postgres` user and runuser. Tests on the local Postgres 14.18 prove nothing about another version a deployment might use. A withheld answer is a switch, so the tests prove how the tools treat no answer, not that the module ever fails to answer. Each scenario is one conversation, so the scenarios cannot show D8. It needs its own test of the module, with two connections placing the same hold.

**Status:** Accepted. The user set the test shape in the starting position after slice 119, and chose the throwaway server over the running Homebrew server and a Docker container. The deployment of AD-6 runs Render's Postgres, whose version may differ from the local 14.18 (R8).

**Revisit when:** a deployment picks a Postgres version other than the local binaries', or the tests must run on a machine without Postgres binaries, such as a CI runner.

### AD-5 — Each call is safe to repeat, and the booking tools repeat a call that got no answer once

**Decision:** We will make each of the three calls safe to send twice, and have the booking tools send a call that got no answer once more.
- **Book:** the hold's id names the operation. A booking call for a hold that is already a reservation answers "booked" with that reservation's confirmation id, so one hold becomes at most one reservation. Today such a call raises LookupError.
- **Release:** a release of a hold already released answers "released". Today such a call raises LookupError.
- **Hold:** the booking tools send a request key with each hold call, a new key for each hold they ask for, and the booking system stores the key with the hold. A hold call whose key the store has answers "held" with that hold's id and places no second hold. A key the store has, sent with other terms, is rejected as an input error, a safety net like the start-time check of AD-3. Today a second hold call places a second hold, or answers "taken" when the first took the table.
- **Who repeats:** the booking tools, in code, not the AI model. When a call gets no answer, the tool sends the same call once more, with the same hold id or request key, in the same turn, and gives the conversation agent one outcome: the repeat's answer, or no answer when the repeat also got none. The model's instructions still tell it not to call again.
- **How often:** once. When the repeat also gets no answer, the agent gives the reply of R-16 (task 164), and the booking tools refuse every further call (AD-1).
- **No lookup call:** the booking system gets no call that asks whether earlier work was done.
- **How it is tested:** the switch of AD-4 withholds each send of a call on its own, the repeat included, and says for each whether it did its work. Both cases of a first send that got no answer are tested: the work done and the answer lost, the case the repeat exists for, in which the repeat must not book or hold twice; and the work not done. That one hold becomes at most one reservation is also tested on the booking system directly, by booking one hold twice.
- **Build order:** two slices. Slice 1 is book and release, which need only the hold's id. Slice 2 is hold, with the request key.

**Why / Trade-off:** a visitor whose call got no answer usually still gets a clear answer, and the "not known, please call the café" reply of R-16 becomes rare. The repeat is safe because the booking system, which owns the holds and reservations (AD-3), makes each call do its work at most once (D2, D8). Real systems do it the same way: in Stripe's idempotent requests (docs.stripe.com/api/idempotent_requests, read 2026-12-01) the request carries a key that names the operation, and the server answers a repeat with the result of the first attempt. Putting the repeat in the tools, not the model, keeps it to exactly one and lets tests check it against the tools alone, as for AD-1's checks. We accept that the hold call's interface changes and the store keeps a key with each hold, that the store must remember released holds to answer a repeated release, and that a turn whose call loses its answer waits for two calls. Two options were rejected. A lookup call after no answer (option B) adds a call, and the hold would still need a key. Repeating only book and release (option C) leaves out the hold, which the owner asked for. Since the calls are in-process (AD-3), an answer is lost in the tests only when the switch withholds it, and once deployed when the database fails or times out (AD-7), so the tests prove the tools' one repeat and the booking system's answers to a repeat, not how often a real network loses an answer or whether one repeat is enough.

**Status:** Accepted. The owner asked on 2026-12-01 for a second try of every call that gets no answer, and chose option A, the repeat in the booking tools, once, and the two slices, on 2026-12-02, on Claude in chat's recommendation (`tasks/163.json`).

**Revisit when:** the booking system becomes a network service and real timeouts leave visitors at "not known" often after one repeat, or a call that looks up a booking (task 168) reaches the booking system and could settle an unknown outcome in place of a repeat.

### AD-6 — One agent service on Render, conversations in its memory, a text-only web chat with the turn streamed

**Decision:** We will deploy the agent as one web service on Render, running one process, with the café's Postgres as a Render Postgres database.
- **The page:** the service serves a web chat page. The page is text-only: the visitor types every answer, the yes included, as on the text-only channel of AD-2 that talk.py and the scenario suite use.
- **Conversations:** the service keeps each open conversation, its message history and its booking record (AD-1), in the process's memory, keyed by a conversation id the page holds. A restart of the service, by a deploy or a crash, ends every open conversation. The page then says the conversation has ended and offers a new one. The owner deploys only when no conversation is open.
- **Streaming:** the service sends a turn to the page as it happens, over server-sent events (one HTTP response that the server writes to as the turn goes on): a sign that the agent is working while model and tool calls run, then each message's text as the model writes it. The model call is made with the Anthropic SDK's stream helper, and the trace records the stream's final message, as task 177's test does.
- **Store:** the booking system's schema and table list (AD-3) are made in the Render database once, by a setup step the owner runs, not by the throwaway server of AD-4. Holds and reservations then survive a restart; only open conversations are lost.

**Why / Trade-off:** one process with conversations in memory is the smallest service that can host the agent: the Conversation and booking tools run unchanged, and nothing about a conversation is stored that the agent does not already keep. 3 to 5 testers need no second process. The text-only page reuses the channel the paid scenario suite already tests, and tests what the round is for, whether the agent handles what real people type. Server-sent events need no second protocol beside HTTP and pass through Render's proxy. We accept these costs. A conversation cut by a restart is lost. We also accept the risk that R2 named before this update: a tester whose booking call was left "not known" at a restart could start again and book a second table. With 3 to 5 testers on a fictional café, this costs a stray row, read in the traces. The service cannot run a second instance, since a conversation lives in one process. A typed yes depends on the model's reading (R4); AD-1 still refuses any booking whose yes does not match the held terms. This round is no evidence for the yes button, the time list, or conversations that survive a restart.

**Status:** Accepted. The owner chose Render, the text-only page and one process whose restart ends open conversations, on Claude's recommendation, on 2026-12-03 (task 178). Streaming is the owner's wish (`tasks/177.json`); server-sent events as its transport is Claude's proposal, which the owner accepted on 2026-12-03.

**Revisit when:** a restart ends a tester's conversation in a way the traces show did harm, more testers than one process serves, a real café takes bookings from the agent, or the owner asks for the yes button.

### AD-7 — A failed database call is a call with no answer, and a failed model call ends the turn with a fixed reply

**Decision:** We will turn the deployed service's failures into outcomes the agent already has.
- **Database:** the booking system gives each statement a time limit. A call whose statement passes the limit, or whose connection fails, answers the booking tools as a call that got no answer (D9), so the repeat of AD-5 and the reply of R-16 follow. A dropped connection is replaced before the next call, so one failure does not fail every later call, the other conversations' included.
- **Model:** a Claude API call that fails, after the SDK's own retries, or that stops for a refusal or for too many tokens, ends the turn. The page shows a fixed message that the agent could not reply and to try again or call the café. When a table was booked earlier in that turn, the service adds to the message, from the booking record and without the model, that the table is booked and its confirmation id. The conversation's booking record stays as the turn's tool calls left it.

**Why / Trade-off:** today a database error raises and stops the program, which in a service would end the visitor's turn with no reply, and a booking whose answer was lost could not be told apart from one never made. As no answer, it gets exactly the care the spec already gives (R-16), with no new rule in the booking tools. We accept that a database failure that did nothing is treated as one that may have booked, so the visitor can be told "not known" when nothing happened. The spec holds the fixed reply after a model failure (R-17, task 188, on the owner's answer to finding F13 of 2026-12-03): a booking made earlier in the same turn is reported with its confirmation id by the service itself, so the visitor is never left without it. R-17 also adds a status that the Decision above does not describe, so the revisit trigger below on the spec's wording of the reply has fired: when a hold, booking or release call got no answer twice, in the turn whose model call failed or earlier in the conversation, the service also says, from the booking record, what R-16 says could not be done or is not known after that call, such as that it is not known whether the table was booked, and asks the visitor to call the café.

**Status:** Accepted. The owner accepted both parts on 2026-12-03, on Claude in chat's recommendation (task 178): the database part, which his word in `tasks/178.json` named, and for the model part his answer to F13, a fixed message that the agent could not reply and to try again or call the café, with a booking made in that turn reported by the service with its confirmation id. The spec takes F13 in a task of its own.

**Revisit when:** the traces show database failures often enough that visitors get "not known" for calls that did nothing, or the spec task for F13 words the reply differently.

### AD-8 — Every conversation is recorded to an MLflow server on Render that only the owner reads, and kept 90 days after the round

**Decision:** We will run the MLflow tracking server of task 177 as a second Render service, and record every turn of every conversation to it.
- **Where:** MLflow keeps its data in a database of its own on the same Render Postgres server as the café's database, and its artifacts where R9 finds it needs them. The agent service names it in CAFE_TRACING_URI, as talk.py does.
- **Who reads:** the server runs MLflow's built-in login, and only the owner has a login. The agent service writes with a login of its own, whose password is a setting of the service; MLflow's permissions give no login that writes without reading. Claude reads traces only through what the owner gives it.
- **What is in a trace:** as task 177 records, the visitor's words and name, the model calls and the tool calls; each conversation also carries its tester's label (AD-9).
- **Telling testers:** the page says, before the first message, that conversations are saved and read by the café's owner to improve the agent, and that they are deleted 90 days after the test ends.
- **Keeping:** 90 days after the tester round ends, the owner deletes the round's traces and its holds and reservations.
- **Why MLflow:** the owner's choice in task 177, over Arize Phoenix, Langfuse, Laminar, OpenLLMetry, promptfoo and Braintrust (`tasks/177.json`).

**Why / Trade-off:** the round's measure is read from every trace, so every conversation must be recorded, and D10 requires that only the owner reads them. Putting MLflow on the same host and Postgres server keeps one provider and one bill, and keeps testers' names away from a third party beyond Render and Anthropic. We accept a second service to run and secure, at a few dollars a month, that a trace whose export fails is lost while the conversation goes on (task 177), and that deletion after 90 days is a step the owner does by hand. MLflow's login is a username and password over HTTPS; it is no evidence of protection fit for a real café's customers.

**Status:** Accepted. The owner chose this on Claude's recommendation on 2026-12-03 (task 178): the same host, readable only by him, and 90 days after the round.

**Revisit when:** a real café's customers use the agent, someone other than the owner needs to read traces, or the traces grow past the Render database's size.

### AD-9 — An access code per tester, and a daily spending cap counted in the café's database

**Decision:** We will let in only the holders of access codes, and stop new turns once the day's Claude API spend reaches 10 US dollars.
- **Codes:** each tester has a code of their own, with a label such as "tester 3", listed in a setting of the service that the owner changes without a code change. The page asks for the code before the conversation starts. A conversation carries its code's label, in its traces too. A code taken out of the setting lets no new turn in.
- **Cap:** after each model call, the service adds the call's cost, from its token counts and the model's prices, to the day's total in the café's database, so the count survives a restart. Once the day's total reaches 10 US dollars, a new turn is refused with a message that the agent is closed until tomorrow. A turn under way finishes. The day is the café's day, on its clock.
- **Backstop:** a spend limit on the owner's Anthropic account, which the owner sets.

**Why / Trade-off:** D11. A code per tester tells the owner whose conversation a trace is and lets one leaked code be withdrawn alone. Counting in the database keeps a restart from resetting the day. At about 0.07 US dollars a conversation, 10 dollars is about 140 conversations a day, far above what 5 testers use, so it stops only a runaway loop or a leaked code. We accept that a turn under way can pass the cap by its own cost, that the prices are a setting to keep up with the model's, and that the codes protect the page and not much more: anyone who has a code can use it.

**Status:** Accepted. The owner chose a code per tester and a cap of 10 US dollars a day on 2026-12-03 (task 178).

**Revisit when:** the day's spend reaches the cap, or the agent is opened to people without a code.

## Risks / Unknowns

- **R4 — How well the AI model reads a typed change, a withdrawal, or a bare typed yes is unmeasured.** On a channel without buttons, a misread yes is the last thing between the visitor and a booking.
  - **Why safe to defer:** AD-1 refuses any booking whose yes does not match the held terms, so a misread can only stop a booking or ask again. Separate tickets cannot read the same message in conflicting ways in the tools.
  - **Resolve before:** a real café takes bookings on a channel without buttons. The tester round of AD-6 runs on one, by the owner's choice, and is how it is measured.
  - **Learn by:** tracer evidence
  - **Next evidence:** the tester traces: each typed yes, change and withdrawal, and whether the booking that followed matched what the tester asked for.

- **R5 — A list of free tables for the visitor to pick from is a later version.** The first version has none: the visitor names the date, time and party size, and the agent holds that table (spec decision D-03). The spec lists no search of free tables, so a list needs the search's answers, what the agent does when the search gets no answer, and that a pick is not a yes, in the spec first.
  - **Why safe to defer:** no ticket of the first version can show a list, since the booking tools offer no search (External systems), so no two tickets can show it in conflicting ways.
  - **Resolve before:** the user asks for a version that shows the visitor free tables to pick from.
  - **Learn by:** later human decision
  - **Next evidence:** the user's choice to show free tables, and what a search of free tables answers, which the product's booking system must then provide.

- **R6 — Opening hours and combining tables are not in the first version.** The booking system takes a hold at any start time on the hour or half hour, on any day, and gives each hold one table. A party too big for any one free table gets "taken", even when two free tables side by side would seat it.
  - **Why safe to defer:** the user left both out of the first version, so the tracer builds neither. Adding opening hours later only refuses more start times. Combining tables changes which tables a hold covers, which stays inside the booking system (AD-3), so the booking tools do not change.
  - **Resolve before:** a real café takes bookings from the agent. The owner deferred it past the tester round on 2026-12-03 (task 178): testers book a fictional café, so a booking at 3 a.m. seats no one and shows in the traces.
  - **Learn by:** ask the user
  - **Next evidence:** the café's opening hours, which tables it combines for which party sizes, and the tester traces' requests at hours a café would be closed.

- **R7 — The booking system issues counting ids (H-1, SUN-1). Before real visitors use it, choose an id format that cannot be guessed.**
  - **Why safe to defer:** the booking system alone issues the ids (AD-3), so a new format changes no booking tool and no ticket. No tool looks up, changes or cancels a booking by its id, so a guessed id gives a tester nothing. The owner kept the counting ids for the tester round on 2026-12-03 (task 178): they make each trace easy to check against the store's rows.
  - **Resolve before:** a lookup or cancel by id is built (tasks 168, 169), or a real café takes bookings.
  - **Learn by:** later human decision
  - **Next evidence:** the id format the user chooses.

- **R8 — Render's Postgres version may differ from the local 14.18 the tests run on (AD-4).** The exclusion constraint of D8 needs the btree_gist extension there.
  - **Why safe to defer:** the booking system uses no feature newer than Postgres 14, and the version is a setting of the Render database, not a choice in code, so no ticket builds it differently.
  - **Resolve before:** testers are given their codes.
  - **Learn by:** tracer evidence
  - **Next evidence:** the booking system's tests and its two-connection test of D8, run once against the Render database's version, and btree_gist created there.

- **R9 — Where MLflow 3.18 keeps a trace's spans, in its database or in an artifact store, is not checked.** If in an artifact store, the MLflow service needs a Render disk or object storage, and a deletion after 90 days (AD-8) must clear it too.
  - **Why safe to defer:** it changes only how the MLflow service is set up, not the agent service or the traces it sends (task 177), so the coding agent of the agent's slices invents nothing.
  - **Resolve before:** the slice that deploys the MLflow server.
  - **Learn by:** research
  - **Next evidence:** MLflow's documentation of the tracking server's storage for traces at 3.18, or a trace sent to a local server with a Postgres backend and no artifact folder.

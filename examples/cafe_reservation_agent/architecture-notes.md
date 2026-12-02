# Architecture Notes — Sunrise Café Reservation Agent

Written against the Agent Spec folder `.claude/skills/agent-spec/examples/cafe/spec/`.

## Scope

**Capabilities covered by the vision:** Book a table at Sunrise Café in conversation: hold a table while the visitor decides, book it once the visitor says yes, and release a hold the agent placed (index.md). The spec names no roadmap capability.

**This update:** task 163, the owner's decision that a hold, booking or release call that got no answer is sent once more by the booking tools, each call made safe to repeat (AD-5). The next tracers are its two slices, which to-tickets cuts after the spec takes the findings: slice 1, book and release; slice 2, hold.

**Non-goals for these slices:**
- a call that asks the booking system whether earlier work was done (task 168 brings a lookup as its own capability);
- more than one repeat, or a repeat in a later turn;
- a separate network service for the booking system (AD-3);
- opening hours and combining tables (R6);
- keeping the conversation's booking record across a restart (R2);
- real visitors or a real channel (R3).

## Drivers

- **D1 — A booking needs a yes that covers the exact terms of the held proposal: café, date, time, party size and name. A change to any of them after the yes voids it.** A bare "visitor said yes" flag would still read as a yes after the party size changes. Source: `rules.md R-03, R-04; claims.md C-08, C-09`
- **D2 — A call to the booking system that gets no answer is sent once more, and is its own outcome only when the repeat also gets no answer.** The repeat does the call's work at most once: one hold request becomes at most one hold, one hold at most one reservation, and a released hold stays released. When the repeat is answered, its answer is the call's outcome. When it also gets no answer, the hold may have held the table, so nothing is proposed for it; the booking is reported as neither booked nor not booked; a release leaves the earlier hold in place or not; and no further hold, booking or release call is sent in the conversation. The agent says "booked" only from a "booked" answer, with its confirmation id. Source: `rules.md R-01, R-05, R-06, R-09, R-11, R-16; claims.md C-02, C-04, C-05, C-06, C-13, C-35`; the owner's word of 2026-12-01 and 2026-12-02 in `tasks/163.json`, which the spec does not say yet (findings F9 to F12 of `spec_findings.json`)
- **D3 — A conversation holds at most one table, and the old hold is released before a new one is placed.** Source: `rules.md R-04, R-06, R-07; claims.md C-12`
- **D4 — After a hold expires, the agent holds again once, and gives up after a second expiry.** The count is kept per table, a table being its date, time and party size, and must survive across turns of the conversation. Source: `rules.md R-10; claims.md C-03, C-10`
- **D5 — No hold is placed for a party of more than 8.** Source: `rules.md R-02; claims.md C-07`
- **D6 — The agent cannot change or cancel a reservation that exists.** It is given no means to. Source: `rules.md R-08; claims.md C-11`
- **D7 — The visitor talks to the agent instead of filling a reservation form.** This limits how many questions become a fixed set of choices. Source: `index.md` ("without knowing the café's booking rules"), `product-idea.md` ("should not need to ... fill out a traditional reservation form")
- **D8 — No two live holds or bookings are for the same table with overlapping time ranges.** A hold or booking covers its start time plus the sitting length (AD-3). The store itself enforces it, so it holds when two programs share the store. The conversation that loses the race gets another table that seats the party, or "taken" when none is free. Source: `implicit, confirmed by the user after slice 119; claims.md C-01`

Judged to need no special structure:
- A visitor who leaves without withdrawing leaves a hold in place. It lapses 10 minutes after it was placed (C-03), because the booking system compares its stored expiry with the clock whenever the hold or its table is used (AD-3), so no clean-up job is needed.
- The visitor's name is personal data kept in the product's booking store. Ordinary care in storage and logging covers it.

Constraint: the booking system is part of this product, built from the ground up, not an outside system owned by Sunrise Café (the user's ruling after slice 119). It is the system of record for every hold and reservation. The booking tools keep no reservation book of their own. The claims about what the booking system answers (C-01 to C-05) stay, and are what the product's booking system must do. claims.md's Systems table still names Sunrise Café as the owner until agent-spec applies finding F1 of `spec_findings.json`.

## Architecture Vision

```text
Visitor
  |
Channel (web chat with buttons, or text only)
  |  typed messages             button press: "yes to proposal N"
  v                                   |
Conversation agent (AI model)         |
  |  asks the tools to hold, book     |
  |  or release                       |
  v                                   v
Booking tools with the conversation's booking record
  |  direct call, one interface: hold, book, release
  v
booking system (a module of the same program)
  |
Postgres: holds and reservations
```

- **Channel** shows the agent's messages and the yes button, and passes typed messages to the conversation agent. A button press goes straight to the booking record as a yes that names the proposal it was shown for, without the AI model reading it.
- **Conversation agent** asks for the details, reads typed changes and withdrawals, chooses which tool to call, and tells the visitor what each outcome means. It never reaches the booking system except through the booking tools. On every turn it is told today's date with its weekday and the time now, from the clock the booking system reads, in the café's time zone (R-15).
- **Booking tools** are the only part that calls the booking system. They keep the conversation's booking record: the held table and its terms, the yes and the proposal it answers, the number of re-holds, and how each call ended (answered or unanswered). They refuse any call the rules forbid (AD-1), and send a call that got no answer once more (AD-5).
- **Booking system** is a module of the product, in the same program. It holds, books and releases tables as C-01 to C-05 say, and it is the only part that reads or writes the Postgres store. It knows nothing of conversations, yeses or re-hold counts (AD-3).
- A call that got no answer is sent once more by the booking tools, in the same turn, with the same hold id or request key (AD-5). Only when the repeat also gets no answer does the call come back to the conversation agent as "unknown", separate from success and failure, and the tools send no third call.

## External systems

- **booking system** — part of this product, not an outside system (AD-3); reached only by the booking tools, by a direct call through one interface, which use hold a table, book the held table, and release a hold.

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
- **The time** is picked from a list on a channel that shows buttons, as the yes is a button. The list shows the start times on the hour and the half hour, not which tables are free (R5). On a channel without buttons, the time is typed. Like the yes button, the list waits on the choice of channels (R3).
- **Typed:** date, the time on a channel without buttons, party size (also when asked again after a party over 8), name, a change to the proposal, and withdrawing.

**Why / Trade-off:** On a channel with buttons, the yes reaches the booking record as an event that names its proposal, so D1 does not depend on the AI model reading a message right, and a yes can never carry a hidden change. Keeping everything else typed serves D7. Without this decision, a Propose ticket could show a button while a Book ticket reads the yes from the model's interpretation of text. We accept two ways of giving the yes, so the agent must know which kind of channel it is on, and each kind needs its own tests. On a channel without buttons the yes still depends on the model's reading, so a tracer on a button channel is no evidence for a text-only one. The spec says what the yes counts for (R-03: only the proposal the agent last showed); how the visitor gives it on each kind of channel stays here, on the user's ruling of 2026-11-24 that channels are how visitors interact.

**Status:** Accepted. The user chose the yes button, and decided that only the button counts where a button is shown and a typed yes counts elsewhere. On 2026-11-24 the user took the list of free tables out of this decision and out of the first version ("leave search out"); it is now R5. After slice 119 the user added the time list on a channel with buttons.

**Revisit when:** conversation tests show visitors on a button channel stalling because their typed yes did not book, or the café chooses a channel that cannot show buttons (R3).

### AD-3 — The booking system is a module of the product, on Postgres

**Decision:** We will build the booking system as a module of the same program as the agent, and make it the system of record for every hold and reservation, stored in Postgres.
- **Reach:** the booking tools call it directly through one interface: hold a table, book the held table, release a hold. It is the interface they called before the module was built (a call in, an answer or no answer back), with one addition: a hold call carries a request key (AD-5). There is no separate network service yet.
- **Owner of each part:** the module owns tables, holds and reservations. The conversation's booking record (the held proposal, the yes, the re-hold count, how each call ended) stays in the booking tools (AD-1).
- **Tables:** the café's tables are a list in the store, each with its number of seats, which the café can change without a code change. The first version has two tables for 2, two for 4 and one for 8.
- **What a hold covers:** a hold or a booking is for one table and a time range, from its start to its start plus the sitting length. The sitting length is one setting, 90 minutes in the first version. A start time must be on the hour or the half hour. The booking tools refuse any other start time before calling (AD-1). The module also rejects one as an input error, as a safety net, not as an answer of the booking system; the agent is not expected to see it, and C-01 keeps its three answers. It rejects a hold whose start is outside the allowed window on its clock the same way (R-14).
- **Which table:** a hold gets the smallest free table that seats the party. If no table that seats the party is free for the whole range, the answer is "taken".
- **How a hold lapses:** each hold stores its expiry time, 10 minutes after it was placed (C-03). The module reads the time from a clock it is given. A booking compares the hold's expiry with the clock inside its transaction, and answers "hold expired" when it has passed. No background job removes holds.
- **No double hold (D8):** a Postgres exclusion constraint refuses any two live holds or bookings for the same table whose ranges overlap. A constraint cannot read the clock, so placing a hold first deletes every expired hold whose range overlaps the requested one, then picks the table and inserts the hold, in the same transaction. If the constraint refuses the insert because another conversation took that table meanwhile, the hold tries the next smallest table that seats the party; it answers "taken" only when none is left.

**Why / Trade-off:** D8 then holds even when two programs share the store, and holds and reservations survive a restart. One interface keeps the booking tools and their tests unchanged (D2), and lets the module move behind a network service later without touching them. Checking expiry when a hold is used leaves no job to deploy or watch. We accept a Postgres server for every test run (AD-4) and every deployment. SQLite would need no server and would satisfy D8 for one program; Postgres is the user's stack and keeps D8 when a second program shares the store. Overlapping ranges need an exclusion constraint over a range column (Postgres's btree_gist extension), which SQLite does not have. Giving the smallest table that fits keeps larger tables for larger parties, and costs a retry on the next table when two conversations race for the same one. An expired hold stays in the store as a row until a hold overlapping its range is placed or the hold is booked, so anything that reads holds straight from the store must compare expiry with the clock itself. Since the call is in-process, a call gets no answer only when a switch withholds it (AD-4) or the program crashes, so this tracer is no evidence about network timeouts.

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

**Status:** Accepted. The user set the test shape in the starting position after slice 119, and chose the throwaway server over the running Homebrew server and a Docker container.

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

**Why / Trade-off:** a visitor whose call got no answer usually still gets a clear answer, and the "not known, please call the café" reply of R-16 becomes rare. The repeat is safe because the booking system, which owns the holds and reservations (AD-3), makes each call do its work at most once (D2, D8). Real systems do it the same way: in Stripe's idempotent requests (docs.stripe.com/api/idempotent_requests, read 2026-12-01) the request carries a key that names the operation, and the server answers a repeat with the result of the first attempt. Putting the repeat in the tools, not the model, keeps it to exactly one and lets tests check it against the tools alone, as for AD-1's checks. We accept that the hold call's interface changes and the store keeps a key with each hold, that the store must remember released holds to answer a repeated release, and that a turn whose call loses its answer waits for two calls. Two options were rejected. A lookup call after no answer (option B) adds a call, and the hold would still need a key. Repeating only book and release (option C) leaves out the hold, which the owner asked for. Since the calls are in-process (AD-3), an answer is lost only when the switch withholds it, so the tests prove the tools' one repeat and the booking system's answers to a repeat, not how often a real network loses an answer or whether one repeat is enough.

**Status:** Accepted. The owner asked on 2026-12-01 for a second try of every call that gets no answer, and chose option A, the repeat in the booking tools, once, and the two slices, on 2026-12-02, on Claude in chat's recommendation (`tasks/163.json`).

**Revisit when:** the booking system becomes a network service and real timeouts leave visitors at "not known" often after one repeat, or a call that looks up a booking (task 168) reaches the booking system and could settle an unknown outcome in place of a repeat.

## Risks / Unknowns

- **R2 — The booking record may be lost if the program restarts during a conversation.** A lost record of a booking call whose repeat also got no answer could let the agent hold and book another table for the same visitor.
  - **Why safe to defer:** AD-1 makes the booking tools the one owner of the record. How it is stored stays inside them, so tickets cannot choose different owners.
  - **Resolve before:** the agent serves real visitors.
  - **Learn by:** later human decision
  - **Next evidence:** how the agent will be run, and whether it can restart while conversations are open.

- **R3 — Which channels the agent runs on is not chosen.**
  - **Why safe to defer:** AD-2 fixes what counts as a yes on each kind of channel, so the choice changes only the channel part, not the tools or the rules.
  - **Resolve before:** the first tracer with a real visitor channel.
  - **Learn by:** later human decision
  - **Next evidence:** the café's choice of channels, and whether each one can show buttons.

- **R4 — How well the AI model reads a typed change, a withdrawal, or a bare typed yes is unmeasured.** On a channel without buttons, a misread yes is the last thing between the visitor and a booking.
  - **Why safe to defer:** AD-1 refuses any booking whose yes does not match the held terms, so a misread can only stop a booking or ask again. Separate tickets cannot read the same message in conflicting ways in the tools.
  - **Resolve before:** a channel without buttons goes live.
  - **Learn by:** engineering eval
  - **Next evidence:** conversation tests of scenarios SC-09, SC-10 and SC-14 with the change, the withdrawal and the yes typed.

- **R5 — A list of free tables for the visitor to pick from is a later version.** The first version has none: the visitor names the date, time and party size, and the agent holds that table (spec decision D-03). The spec lists no search of free tables, so a list needs the search's answers, what the agent does when the search gets no answer, and that a pick is not a yes, in the spec first.
  - **Why safe to defer:** no ticket of the first version can show a list, since the booking tools offer no search (External systems), so no two tickets can show it in conflicting ways.
  - **Resolve before:** the user asks for a version that shows the visitor free tables to pick from.
  - **Learn by:** later human decision
  - **Next evidence:** the user's choice to show free tables, and what a search of free tables answers, which the product's booking system must then provide.

- **R6 — Opening hours and combining tables are not in the first version.** The booking system takes a hold at any start time on the hour or half hour, on any day, and gives each hold one table. A party too big for any one free table gets "taken", even when two free tables side by side would seat it.
  - **Why safe to defer:** the user left both out of the first version, so the tracer builds neither. Adding opening hours later only refuses more start times. Combining tables changes which tables a hold covers, which stays inside the booking system (AD-3), so the booking tools do not change.
  - **Resolve before:** the agent serves real visitors.
  - **Learn by:** ask the user
  - **Next evidence:** the café's opening hours, and which tables it combines for which party sizes.

- **R7 — The booking system issues counting ids (H-1, SUN-1). Before real visitors use it, choose an id format that cannot be guessed.**
  - **Why safe to defer:** the booking system alone issues the ids (AD-3), so a new format changes no booking tool and no ticket.
  - **Resolve before:** the agent serves real visitors.
  - **Learn by:** later human decision
  - **Next evidence:** the id format the user chooses.

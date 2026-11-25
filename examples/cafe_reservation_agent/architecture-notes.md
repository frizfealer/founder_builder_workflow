# Architecture Notes — Sunrise Café Reservation Agent

Written against the Agent Spec folder `.claude/skills/agent-spec/examples/cafe/spec/`.

## Scope

**Capabilities covered by the vision:** Book a table at Sunrise Café in conversation: hold a table while the visitor decides, book it once the visitor says yes, and release a hold the agent placed (index.md). The spec names no roadmap capability.

**Next thin tracer:** not selected yet.

**Non-goals for this tracer:**
- none yet; to-tickets chooses the tracer and its non-goals.

## Drivers

- **D1 — A booking needs a yes that covers the exact terms of the held proposal: café, date, time, party size and name. A change to any of them after the yes voids it.** A bare "visitor said yes" flag would still read as a yes after the party size changes. Source: `rules.md R-03, R-04; claims.md C-08, C-09`
- **D2 — An unanswered call to the booking system is its own outcome.** An unanswered hold may have held the table, so nothing is proposed for it. An unanswered booking call is reported as neither booked nor not booked, and it is never sent again. An unanswered release blocks any new hold. The agent says "booked" only from a "booked" answer, with its confirmation id. Source: `rules.md R-01, R-05, R-06, R-09, R-11; claims.md C-02, C-04, C-05, C-06, C-13`
- **D3 — A conversation holds at most one table, and the old hold is released before a new one is placed.** Source: `rules.md R-04, R-06, R-07; claims.md C-12`
- **D4 — After a hold expires, the agent holds again once, and gives up after a second expiry.** The count must survive across turns of the conversation. Source: `rules.md R-10; claims.md C-03, C-10`
- **D5 — No hold is placed for a party of more than 8.** Source: `rules.md R-02; claims.md C-07`
- **D6 — The agent cannot change or cancel a reservation that exists.** It is given no means to. Source: `rules.md R-08; claims.md C-11`
- **D7 — The visitor talks to the agent instead of filling a reservation form.** This limits how many questions become a fixed set of choices. Source: `index.md` ("without knowing the café's booking rules"), `product-idea.md` ("should not need to ... fill out a traditional reservation form")

Judged to need no special structure:
- Many visitors at once compete for the same tables. The booking system decides that ("taken", C-01), and each conversation's record is its own (AD-1), so nothing more is needed.
- A visitor who leaves without withdrawing leaves a hold in place. It expires by itself after 10 minutes (C-03), so the agent needs no clean-up job.
- The visitor's name is personal data passed to the café's own system. Ordinary care in logging covers it.

Constraint: the booking system, owned by Sunrise Café, keeps every hold and reservation (claims.md, Systems table). The agent keeps no reservation book of its own.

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
  |
booking system (Sunrise Café)
```

- **Channel** shows the agent's messages and the yes button, and passes typed messages to the conversation agent. A button press goes straight to the booking record as a yes that names the proposal it was shown for, without the AI model reading it.
- **Conversation agent** asks for the details, reads typed changes and withdrawals, chooses which tool to call, and tells the visitor what each outcome means. It never reaches the booking system except through the booking tools.
- **Booking tools** are the only part that calls the booking system. They keep the conversation's booking record: the held table and its terms, the yes and the proposal it answers, the number of re-holds, and how each call ended (answered or unanswered). They refuse any call the rules forbid (AD-1).
- Every unanswered call comes back to the conversation agent as "unknown", separate from success and failure, and the tools never resend it.

## External systems

- **booking system** — reached only by the booking tools, which use hold a table, book the held table, and release a hold.

## Significant Decisions

### AD-1 — The booking tools check the rules before calling the booking system

**Decision:** We will give the conversation agent booking tools that check the rules themselves, not plain tools that pass every request on. The tools keep the conversation's booking record and refuse:
- a hold while another table is held, or for a party over 8 (R-02, R-06);
- a hold after a release went unanswered (rules.md, the last row of "What the agent does");
- a booking unless a yes on record covers exactly the held proposal's terms (R-03, R-04);
- a second booking call after one went unanswered (R-11);
- a third hold of the same table after expiries (R-10).

No tool changes or cancels a reservation that exists (R-08).

**Why / Trade-off:** D1 to D6 then hold even when the AI model misreads a message or retries on its own, and tests can check them against the tools alone, the same way every time. Without this decision, a Hold ticket and a Book ticket could put the same check in different places, one in the model's instructions and one in code. We accept one more piece of code between the model and the booking system, and some rules written twice: once in the instructions, so the model asks for the right call, and once in the tools, which have the final say. Tests of the tools prove nothing about how the agent words an outcome to the visitor (R-05, R-09). That needs conversation tests against the scenarios.

**Status:** Accepted. The user chose the checking tool in the first pass.

**Revisit when:** a second capability, such as changing a reservation, needs checks that do not fit one conversation's booking record, or the booking system turns out to enforce one of these rules itself (R1).

### AD-2 — The yes is a button; the other answers stay typed

**Decision:** We will make one of the agent's questions a closed choice and leave the rest as free text.
- **The yes to the proposal** is a button tied to the exact proposal shown. On a channel that shows buttons, only the button press counts as the yes. A typed "yes" books nothing, and the agent points the visitor to the button. On a channel that shows no buttons, a typed reply that only says yes to the proposal just shown counts as the yes. A yes that also changes something counts as a change, which needs a new proposal and a new yes (R-04). Each new proposal, including the one after an expired hold (R-10), gets a new button. A press of an older proposal's button is refused, as R-03 has it: a yes to an earlier proposal books nothing.
- **Typed:** date, time, party size (also when asked again after a party over 8), name, a change to the proposal, and withdrawing.

**Why / Trade-off:** On a channel with buttons, the yes reaches the booking record as an event that names its proposal, so D1 does not depend on the AI model reading a message right, and a yes can never carry a hidden change. Keeping everything else typed serves D7. Without this decision, a Propose ticket could show a button while a Book ticket reads the yes from the model's interpretation of text. We accept two ways of giving the yes, so the agent must know which kind of channel it is on, and each kind needs its own tests. On a channel without buttons the yes still depends on the model's reading, so a tracer on a button channel is no evidence for a text-only one. The spec says what the yes counts for (R-03: only the proposal the agent last showed); how the visitor gives it on each kind of channel stays here, on the user's ruling of 2026-11-24 that channels are how visitors interact.

**Status:** Accepted. The user chose the yes button, and decided that only the button counts where a button is shown and a typed yes counts elsewhere. On 2026-11-24 the user took the list of free tables out of this decision and out of the first version ("leave search out"); it is now R5.

**Revisit when:** conversation tests show visitors on a button channel stalling because their typed yes did not book, or the café chooses a channel that cannot show buttons (R3).

## Risks / Unknowns

- **R1 — The booking system's real calls and answers are unknown.** The Systems table lists no docs. C-01 and C-05 rest on the spec only.
  - **Why safe to defer:** only the booking tools call the booking system (AD-1), so every ticket maps its answers in the same place, and no ticket can map them differently from another.
  - **Resolve before:** the first tracer that calls the real booking system instead of a stand-in.
  - **Learn by:** ask the user
  - **Next evidence:** the café's documentation for the booking system, or recorded answers to a hold, a booking and a release, including one call that times out.

- **R2 — The booking record may be lost if the program restarts during a conversation.** A lost record of an unanswered booking call could let the agent book the same table again.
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
  - **Next evidence:** the user's choice to show free tables, and the booking system's answer to a search of free tables (R1).

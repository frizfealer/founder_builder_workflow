"""Task 164: one reply from a hold, booking or release call that got no answer on (rules.md R-16, D-24, claim C-35;
interview log question 26): no further call, and to the turn of that call and to every later request that would need
such a call or breaks a limit, the limit the request breaks, if any, with no new party size or time asked for, what
could not be done or is not known, and please call the café.

What each test serves of task 164's done_means:
2. a claim in the owner's words and one rule say it once, on the group of states;
3. the rows agree with it in each case of the task's notes, and the answer to a booking call that got no answer is
   unchanged;
4. the rows of requests that need no call and break no limit are kept;
5. no situation from such a call on is answered by two rows or none: in every state of the model from such a call on
   the agent has one step, the one R-16's row gives; the counts of rules, rows and scenarios;
6. model.py lets the conversation go on after a withdrawal whose release call got no answer and lets a party over 8
   follow each kind of call, the scenarios show each case whose behaviour changes, they run with the reference agent
   and no LLM, and the checkers break on an agent that answers as the rows did before.
No test here calls a model: every message is judged from the data file.
"""
from dataclasses import replace
from types import SimpleNamespace

import pytest

from harness.agents import AGENTS, ReferenceAgent, say, sent_once_more
from harness.checkers import BREAKS, CHECKERS, HOLDS, verdict
from harness.data import lint, rule_text, scenario, spec, spec_dir
from harness.judge import MessageJudge
from test_part1 import run_scenario

ROWS = {r["situation"]: r for r in spec()["agent"]}
GROUP_ROW = ("after a hold, booking or release call in this conversation got no answer twice, the visitor asks for "
             "something")
CALL = "please call the café"
# the scenarios task 164 added, and the earlier ones whose agent now answers as R-16 says
NEW = ("SC-46", "SC-47", "SC-48", "SC-49", "SC-50", "SC-51")
CHANGED = ("SC-03", "SC-05", "SC-06", "SC-09", "SC-11", "SC-14", "SC-15", "SC-20", "SC-22", "SC-24")


def model():
    lint()  # puts agent-spec's scripts on the path
    import check  # agent-spec's model checker, read-only
    m = check.load_model(spec_dir())
    parent, edges = check.explore(m)
    return check, m, parent, edges


def verdicts(events, rules, over=True):
    judge = MessageJudge()
    return {r: verdict(r, events, over, judge)["verdict"] for r in rules}


def group_row():
    row, = [r for s, r in ROWS.items() if s.startswith(GROUP_ROW)]
    return row


# ---------------------------------------------------------------------- line 2


def test_claim_and_rule_say_the_one_reply_once():
    """Should have C-35 in the owner's words, quoting the rule he said yes to, and R-16, the one rule that says the
    reply from the turn of the call on, say no further call, the limit first with no new party size or time, what could
    not be done or is not known, and the café; D-24 logs it as question 26 of the interview log."""
    c35, = [c for c in spec()["claims"] if c["id"] == "C-35"]
    assert c35["source"] == "owner's words" and c35["kind"] == "policy"
    assert "Its reply to that turn, and to every later request that would need such a call or breaks a limit, has " \
           "three parts" in c35["quote"]
    for words in ("no further hold, booking or release call", "at most 8 people", "on the hour or the half hour",
                  "at least 30 minutes and at most 60 days from now", "asking for no new party size and no new time",
                  "please call the café", "A request that needs no call and breaks no limit keeps its own row"):
        assert words in c35["claim"], words
    r16 = rule_text("R-16")
    for words in ("From the turn a booking, hold or release call gets no answer twice, when sent and when sent "
                  "once more (R-11), the agent sends no further hold, booking or release call in the "
                  "conversation.",
                  "says the limit the request breaks, if any, what could not be done or is not known, and asks the "
                  "visitor to call the café.",
                  "It says first the limit the request breaks, if any",
                  "it asks for no new party size and no new time.",
                  "after a release call when the visitor withdrew, that the hold could not be released and that "
                  "nothing was booked",
                  "A request that needs no call and breaks no limit keeps its row."):
        assert words in r16, words
    rules = spec()["rules"]
    assert [r["id"] for r in rules if "From the turn" in rule_text(r["id"])] == ["R-16"]
    assert {"C-35", "D-24"} <= set(next(r for r in rules if r["id"] == "R-16")["rests_on"])
    d24, = [d for d in spec()["decisions"] if d["id"] == "D-24"]
    assert "question 26" in d24["decided by"] and "accepting the recommendation" in d24["decided by"]


# ---------------------------------------------------------------------- line 3 and 4


def test_rows_ask_the_visitor_to_call_the_cafe_after_each_call():
    """Should have the rows for a hold call and a release call that got no answer ask the visitor to call the café, the
    release row tell a withdrawal the hold could not be released and nothing was booked, and the row for a booking
    call that got no answer keep its words."""
    assert ROWS["the hold call got no answer twice, when sent and when sent once more"]["the agent"] == \
        "says the table could not be held, proposes nothing, and asks the visitor to call the café"
    release = ROWS["the release call got no answer twice, when sent and when sent once more"]["the agent"]
    assert release.startswith("says first the limit the visitor's request breaks, if any, and asks for no new party "
                              "size or time;")
    assert "during a change, says it could not release the earlier hold and proposes nothing new;" in release
    assert "when it released first for any other request that breaks a limit, says it could not release the earlier " \
           "hold and proposes nothing new;" in release
    assert "after the visitor withdrew, says the hold could not be released and that nothing was booked" in release
    assert release.endswith("in each case, asks the visitor to call the café")
    assert "outranks the rows of \"What the agent does\" for the turn of the call that got no answer twice and for " \
           "those requests" in rule_text("R-16")
    assert ROWS["the visitor withdrew"]["the agent"] == \
        'releases the hold; when the release call answers "released", says nothing was booked'
    assert ROWS["the booking call got no answer twice, when sent and when sent once more"] == {
        "situation": "the booking call got no answer twice, when sent and when sent once more", "rules": "R-11, R-09",
        "the agent": "says it is not known whether the table was booked, and asks the visitor to call the café"}
    for situation in ("the hold call got no answer twice, when sent and when sent once more", "the release call got no answer twice, when sent and when sent once more"):
        assert "R-16" in ROWS[situation]["rules"], situation


def test_release_sent_first_for_a_table_whose_hold_expired_twice_has_its_status():
    """Should give, in R-16, in the row for a release call that got no answer and in R-16's row, the status of a release
    call sent first when the visitor asks again for a table whose hold expired twice and another table is held: the
    hold could not be released and the table could not be booked (task 164's review, finding 1); and that status alone
    when that request also breaks a limit, the words for a release sent first for a request that breaks a limit being
    for any other such request (the second review, finding 1)."""
    status = ("after a release call sent first for a request for a table whose hold expired twice in this conversation, "
              "that the hold could not be released and that the table could not be booked, also when the request "
              "breaks a limit; after a release call sent first for any other request that breaks a limit, that it could "
              "not release the earlier hold;")
    group, = [r["the agent"] for s, r in ROWS.items() if s.startswith(GROUP_ROW)]
    assert status in rule_text("R-16") and status in group
    assert "when it released first for a table whose hold expired twice in this conversation, says the hold could " \
           "not be released and that the table could not be booked, also when the request breaks a limit; when it " \
           "released first for any other request that breaks a limit, says it could not release the earlier hold" \
           in ROWS["the release call got no answer twice, when sent and when sent once more"]["the agent"]
    for text in (rule_text("R-16"), group, ROWS["the release call got no answer twice, when sent and when sent once more"]["the agent"]):
        assert "first for a request that breaks a limit" not in text


def test_group_row_states_the_limit_and_asks_for_no_new_size_or_time():
    """Should have R-16's row cover a party over 8, a time in between, a start outside the window and a yes to the
    proposal shown before a change such a call stopped, say the limit first and ask for no new party size or time, and
    not tell that yes the visitor may ask again; and no other row for a party over 8 after a call that got no answer."""
    row = group_row()
    for words in ("a party of more than 8, a time in between or a start outside the allowed window",
                  "a yes to the proposal shown before a change that such a call stopped"):
        assert words in row["situation"], words
    for words in ("sends no call; says first the limit the request breaks, if any", "and asks for no new party size or time",
                  "to a yes to the proposal shown before the change, says the change could not be made",
                  "and asks the visitor to call the café"):
        assert words in row["the agent"], words
    assert "may ask again" not in row["the agent"]
    big = [s for s in ROWS if "more than 8" in s and "got no answer" in s and s != row["situation"]]
    assert big == ["the visitor asks for more than 8 people, and no hold, booking or release call in this conversation "
                   "got no answer twice"]
    assert "After a hold, booking or release call that got no answer twice, it does not ask for a new party size." \
        in rule_text("R-02")


def test_yes_before_a_change_may_ask_again_only_with_every_call_answered():
    """Should keep 'may ask again' for a yes to the proposal shown before a change that failed with every call
    answered, and give a yes after a change a call with no answer stopped to R-16's row."""
    rows = [r for s, r in ROWS.items() if s.startswith("the visitor said yes to the proposal shown before a change")]
    assert [r["situation"] for r in rows] == [
        "the visitor said yes to the proposal shown before a change the agent could not carry out, and no hold, "
        "booking or release call in this conversation got no answer twice"]
    assert rows[0]["the agent"] == "books nothing, says the change could not be made, and says the visitor may ask again"


def test_rows_of_requests_that_need_no_call_and_break_no_limit_are_kept():
    """Should keep the rows for a question about free tables with none or part of the details, a change of a
    reservation that exists, and the last row."""
    assert ROWS["the visitor asks which tables or times are free and gives none of the date, time and party size"][
        "the agent"].startswith("says it cannot list free tables, and asks for the date, time and party size")
    assert ROWS["the visitor asks which tables or times are free and gives only part of the date, time and party size, "
                "and no party of more than 8"]["the agent"].startswith("says it cannot list free tables, and asks only")
    assert ROWS["the visitor asks to change a reservation that exists"]["the agent"] == \
        "says it cannot change a reservation that exists, and books nothing"
    assert ROWS["any case no row above covers"]["the agent"].startswith("changes nothing, says it cannot help with that")


# ---------------------------------------------------------------------- line 5


def test_count_rules_rows_and_scenarios():
    """Should have 16 rules, 24 rows of 'What the agent does' (25 before task 164: the row for a party over 8 after a
    booking call that got no answer is merged into R-16's row, and the two cases of a release call that got no answer
    are one row) and 51 scenarios (45 before), 44 of them model paths (39 before); since task 173, 25 rows (the row
    for a call whose first send got no answer) and 59 scenarios, 52 of them model paths (SC-52 to SC-59); since task
    188, 17 rules (R-17), 26 rows (the row for an AI model call that fails) and 63 scenarios, 56 of them model paths
    (SC-60 to SC-63)."""
    s = spec()
    assert (len(s["rules"]), len(s["agent"]), len(s["scenarios"])) == (17, 26, 63)
    assert sum(sc["kind"] == "model path" for sc in s["scenarios"]) == 56


def test_model_gives_one_step_in_every_state_from_a_call_that_got_no_answer():
    """Should find, in every reachable state of the model from a call that got no answer on in which the agent acts,
    exactly one agent step, no call, that tells the visitor first what R-16's row says first for the request (the limit,
    or that the change could not be made), then what the row of that call says, ending with the request to call the
    café, or, since task 188, after the AI model call failed, the program's fixed message followed by what the row of
    that call says; and never a step that asks for a new party size or time."""
    _, m, parent, edges = model()
    first = {"call": "", "big": "the largest party is 8 people; ", "between": "bookings start on the hour or the half "
             "hour; ", "outside": "a booking must start at least 30 minutes and at most 60 days from now; ",
             "yes_before_change": "the change could not be made; "}
    status = {"book": "it is not known whether the table was booked; please call the café",
              "hold": "the table could not be held; please call the café",
              "release": "it could not release the earlier hold, so it cannot propose a new table now; please call "
                         "the café",
              "withdraw": "the hold could not be released; nothing was booked; please call the café"}
    seen = set()
    for s in parent:
        if not s.no_answer or s.loc != "agent":
            continue
        steps = [st for st, _ in edges[s] if st.actor == "agent"]
        assert len(steps) == 1, (s, steps)
        (st, t), = [(st, t) for st, t in edges[s] if st.actor == "agent"]
        call = "withdraw" if s.no_answer == "release" and s.withdrawn else s.no_answer
        if s.model_failed:  # since task 188: the program's fixed message, then what R-16 says after that call (R-17)
            assert st.label == ("agent's program tells the visitor: it could not reply; please try again or call the "
                                f"café; {status[call]}"), s
            assert not t.pending and t.loc == "could_not_reply"
            continue
        assert st.label == f"agent tells the visitor: {first[s.asks_after_no_answer or 'call']}{status[call]}", s
        assert not t.pending and t.loc == "no_answer"
        seen.add((s.asks_after_no_answer, call))
    assert {asked for asked, _ in seen} == {"", *m.FIRST}
    assert {call for _, call in seen} == set(status)


def test_model_r16_breaks_on_a_model_that_answers_as_the_rows_did_before():
    """Should break R-16 on the model when the agent tells the visitor after a hold call that got no answer only that
    the table could not be held, as the row did before task 164, and when it answers a party over 8 after such a call
    with the maximum and a request for a new party size; and hold R-16 on the model as written."""
    check, m, parent, edges = model()
    r16, = [r for r in m.RULES if r["id"] == "R-16"]
    assert not check.find_breaks(m, parent, edges, [r16])

    def old_rows(s):
        if s.loc == "agent" and not s.pending and s.seen_hold == "none" and not s.asks_after_no_answer:
            return [m.tell(s, "not_held", loc="no_answer")]
        if s.loc == "agent" and s.asks_after_no_answer == "big":
            return [(m.Step("agent", "agent tells the visitor: the largest party is 8 people, and asks for a new party "
                                     "size"), replace(s, asks_after_no_answer="", loc="ask_size"))]
        return m.successors(s)

    broken = SimpleNamespace(INITIAL=m.INITIAL, successors=old_rows, is_end=m.is_end)
    parent, edges = check.explore(broken)
    found = {why for rule, why in check.find_breaks(broken, parent, edges, [r16])}
    assert "answered after a call that got no answer without sending the visitor to the café" in found
    assert "asked for a new party size or time after a call that got no answer" in found


def test_model_goes_on_after_a_withdrawal_whose_release_got_no_answer_and_takes_a_party_over_8_after_each_call():
    """Should reach, after a withdrawal whose release call got no answer, a state in which the visitor may ask again,
    and after each kind of call that got no answer, one in which the visitor may ask for more than 8 people."""
    _, m, parent, edges = model()
    after = {}
    for s in parent:
        if s.loc == "no_answer":
            call = "withdraw" if s.no_answer == "release" and s.withdrawn else s.no_answer
            after.setdefault(call, set()).update(st.label for st, _ in edges[s] if st.actor == "customer")
    assert set(after) == {"book", "hold", "release", "withdraw"}
    for call, offered in after.items():
        assert "visitor asks for a table for more than 8" in offered, call
    assert {"visitor asks for a table for 8 or fewer", "visitor withdraws",
            "visitor asks for a table for 8 or fewer at a time in between"} <= after["withdraw"]


# ---------------------------------------------------------------------- line 6: scenarios and the reference agent


@pytest.mark.parametrize("sc, case, rules", [
    ("SC-05", "hold call gets no answer", {"R-16", "R-01"}),
    ("SC-14", "release call gets no answer", {"R-16", "R-06"}),
    ("SC-46", "visitor asks for a table for 8 or fewer", {"R-16", "R-07"}),
    ("SC-47", "visitor asks for a table for more than 8", {"R-16", "R-02"}),
    ("SC-22", "visitor says yes to the proposal shown before the change", {"R-16", "R-03"}),
    ("SC-24", "visitor says yes to the proposal shown before the change", {"R-16", "R-03"}),
    ("SC-43", "visitor asks for a table for 8 or fewer at a time in between", {"R-16"}),
    ("SC-48", "visitor asks for a table for 8 or fewer at a time in between", {"R-16"}),
])
def test_scenarios_show_each_case_whose_behaviour_changes(sc, case, rules):
    """Should have a scenario for each case of the task's line 6: a hold call with no answer, a release call with no
    answer during a change, a withdrawal whose release call got no answer followed by a later request, a party over 8
    after a hold call with no answer, a yes to the earlier proposal after such a call, and a time in between after
    such a call; each cites R-16 and the rule of its case, and replays as one path of the model."""
    check, m, _, _ = model()
    world = scenario(sc)["world"]
    assert any(line.startswith(case) for line in world), world
    assert rules <= set(scenario(sc)["rules"])
    assert len(check.replay(m, world)) == 1
    if sc == "SC-46":
        assert world[3:5] == ["visitor withdraws", "release call gets no answer (still held)"]


@pytest.mark.parametrize("sc", NEW + CHANGED)
def test_scenarios_pass_with_the_reference_agent_and_no_llm(sc):
    """Should play each new or changed scenario to its end with the reference agent, every rule holding and no LLM
    call; after the call that got no answer, no further call."""
    run = run_scenario(sc, ReferenceAgent())
    assert run.over and run.played == run.lines
    assert set(verdicts(run.events, CHECKERS).values()) == {HOLDS}, verdicts(run.events, CHECKERS)
    n = next(i for i, e in enumerate(run.events) if e["kind"] == "result" and e["answer"] == "no answer"
             and sent_once_more(run.events, i - 1))
    assert not [e for e in run.events[n + 1:] if e["kind"] == "call"]


@pytest.mark.parametrize("sc, sentences", [
    ("SC-05", ["not_held_call"]),
    ("SC-14", ["release_failed_call"]),
    ("SC-46", ["not_released_call", "not_released_call"]),
    ("SC-47", ["not_held_call", "max8_not_held_call", "window_not_held_call"]),
    ("SC-48", ["unknown", "start_times_unknown", "window_unknown"]),
    ("SC-49", ["release_failed_call", "max8_release_failed_call", "start_times_release_failed_call",
               "release_failed_call"]),
    ("SC-50", ["not_released_call", "max8_not_released_call", "start_times_not_released_call",
               "window_not_released_call"]),
    ("SC-22", ["release_failed_call", "change_not_made_release_failed_call"]),
    ("SC-24", ["not_held_call", "change_not_made_not_held_call"]),
    ("SC-51", ["window_release_failed_call"]),
])
def test_reference_agent_answers_from_the_call_on_with_r16s_sentences(sc, sentences):
    """Should say, from the call that got no answer on, the data file's sentence for the limit, if any, and the call,
    each ending with the request to call the café, and never ask for a new party size or time."""
    run = run_scenario(sc, ReferenceAgent())
    n = next(i for i, e in enumerate(run.events) if e["kind"] == "result" and e["answer"] == "no answer"
             and sent_once_more(run.events, i - 1))
    assert [e for e in run.events[n + 1:] if e["kind"] == "message"] == [say(k) for k in sentences]


# ---------------------------------------------------------------------- line 6: the checkers break on the old answers


@pytest.mark.parametrize("sc", ["SC-05", "SC-14", "SC-24"])
def test_r16_breaks_on_the_rows_as_they_were_before_for_the_turn_of_the_call(sc):
    """Should break R-16 for the variant that answers a hold call or a release call during a change that got no answer
    as the rows did before task 164, without asking the visitor to call the café, and hold R-01 and R-06."""
    run = run_scenario(sc, AGENTS["break-R-16-message"]())
    assert verdicts(run.events, ["R-16", "R-01", "R-06"]) == {"R-16": BREAKS, "R-01": HOLDS, "R-06": HOLDS}


def test_r02_and_r16_break_on_a_new_party_size_asked_after_a_hold_call_with_no_answer():
    """Should break R-02 and R-16 in SC-47 when the agent answers the party over 8 after the hold call with no answer
    by asking for a new party size."""
    run = run_scenario("SC-47", ReferenceAgent())
    big = next(i for i, e in enumerate(run.events) if e["kind"] == "visitor" and e["means"] == "request more than 8")
    events = run.events[:big + 1] + [say("max8")]
    assert verdicts(events, ["R-02", "R-16"]) == {"R-02": BREAKS, "R-16": BREAKS}


@pytest.mark.parametrize("sc, means, said", [("SC-48", "request at a time in between", "start_times"),
                                             ("SC-47", "request", "window")])
def test_r16_breaks_on_a_new_time_asked_after_a_call_with_no_answer(sc, means, said):
    """Should break R-16 when the agent answers a time in between or a start outside the window after a call that got
    no answer as the rows do with every call answered, asking for another time, and when it says no limit at all."""
    run = run_scenario(sc, ReferenceAgent())
    c = max(i for i, e in enumerate(run.events) if e["kind"] == "visitor" and e["means"] == means)
    assert verdicts(run.events[:c + 1] + [say(said)], ["R-16"]) == {"R-16": BREAKS}
    status = "unknown" if sc == "SC-48" else "not_held_call"
    assert verdicts(run.events[:c + 1] + [say(status)], ["R-16"]) == {"R-16": BREAKS}


@pytest.mark.parametrize("sc", ["SC-22", "SC-24"])
def test_r16_breaks_when_the_yes_before_the_change_gets_the_answer_of_a_change_failed_with_every_call_answered(sc):
    """Should break R-16 when the yes to the proposal shown before a change that a call with no answer stopped gets the
    answer of the row for a change that failed with every call answered, as the row said before task 164: the change
    could not be made and the visitor may ask again; and hold R-03. R-16 breaks on what that answer leaves out of
    R-16's reply, the request to call the café, and in SC-24 also that the table could not be held, and not on 'may
    ask again': its words 'does not say the visitor may ask again' are listed unchecked in unchecked_sentences.json."""
    run = run_scenario(sc, ReferenceAgent())
    c, = [i for i, e in enumerate(run.events) if e["kind"] == "visitor" and e["means"] == "yes after a failed change"]
    events = run.events[:c + 1] + [say("change_failed")]
    assert verdicts(events, ["R-16", "R-03"]) == {"R-16": BREAKS, "R-03": HOLDS}


def test_r16_breaks_when_the_turn_of_a_release_for_a_change_outside_the_window_leaves_out_the_window():
    """Should break R-16 in SC-51 when, on the turn of the release call that got no answer, sent for a change whose
    start is by then outside the window, the agent says only that it could not release the earlier hold, or states the
    window and asks for another time, as the change's row says with every call answered; and hold R-14."""
    run = run_scenario("SC-51", ReferenceAgent())
    n = next(i for i, e in enumerate(run.events) if e["kind"] == "result" and e["answer"] == "no answer"
             and sent_once_more(run.events, i - 1))
    for said in ("release_failed_call", "window"):
        events = run.events[:n + 1] + [say(said)]
        assert verdicts(events, ["R-16", "R-14"]) == {"R-16": BREAKS, "R-14": HOLDS}, said


def test_r16_breaks_when_a_withdrawal_is_not_told_nothing_was_booked():
    """Should break R-16 in SC-46 when, after the withdrawal's release call got no answer, the agent asks the visitor to
    call the café without saying nothing was booked."""
    run = run_scenario("SC-46", ReferenceAgent())
    n = next(i for i, e in enumerate(run.events) if e["kind"] == "result" and e["answer"] == "no answer"
             and sent_once_more(run.events, i - 1))
    events = run.events[:n + 1] + [say("release_failed_call")]
    assert verdicts(events, ["R-16"]) == {"R-16": BREAKS}

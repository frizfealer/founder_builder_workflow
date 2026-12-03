"""Task 173: a hold, booking or release call that got no answer is sent once more, by the booking tools, and the reply
of R-16 begins only when the repeat also gets no answer (rules.md R-11, R-16, D-25; claims.md C-36 to C-39; the owner's
architecture pass, AD-5; findings F9 to F12 of examples/cafe_reservation_agent/spec_findings.json). No LLM call.

What each test serves of task 173's done_means:
2. a claim, a rule and the rows say the repeat, and that R-16 begins only after the repeat's no answer; R-11's title and
   text no longer forbid it;
3. a claim each says what the booking system answers to a repeated booking, release and hold;
4. model.py steps the repeat for each of the three calls, answered and not answered; the scenarios show a repeat
   answered "booked", "held" and "released", and each call with both sends unanswered followed by R-16's reply; no
   situation is answered by two rows or by none (the model checker finds no break and no state without a step);
5. the scenarios whose repeat the café's booking system can already answer pass with the reference agent; SC-52, SC-55
   and SC-58 need the booking system of AD-5's slices, and their tests are strict expected failures naming the slice
   that un-marks each (harness/not_yet_built.py, tests/conftest.py; tests/test_expected_failures_name_a_slice.py
   checks the marks). AD-5's first slice (task 181) built the answers SC-55 and SC-58 need, and its second (task 182)
   the one SC-52 needs, so all three joined the scenarios that pass.
"""
import pytest

from harness.agents import AGENTS, ReferenceAgent, sent_once_more
from harness.checkers import BREAKS, CHECKERS, HOLDS, verdict
from harness.data import lint, rule_text, rule_titles, scenario, spec, spec_dir
from harness.judge import MessageJudge
from test_part1 import run_scenario

TWICE = "got no answer twice, when sent and when sent once more"
FIRST_ROW = "a hold, booking or release call got no answer, the first time it was sent"
REPEAT_STEP = "agent's booking tools send the same call once more"
# the scenarios whose repeat is answered, which the café's booking system answers since AD-5's slices: the first send
# did nothing, or it held, booked or released, which the call sent once more is answered as (C-37 to C-39)
ANSWERED_NOW = ("SC-52", "SC-53", "SC-54", "SC-55", "SC-56", "SC-57", "SC-58", "SC-59")
# each call with both sends unanswered, followed by R-16's reply
BOTH_UNANSWERED = {"hold": "SC-03", "book": "SC-12", "release": "SC-46"}


def checker():
    lint()  # puts agent-spec's scripts on the path
    import check  # agent-spec's model checker, read-only
    return check


def claim(cid):
    return next(c for c in spec()["claims"] if c["id"] == cid)


def verdicts(run, rules):
    judge = MessageJudge()
    return {r: verdict(r, run.events, run.over, judge)["verdict"] for r in rules}


# ---------------------------------------------------------------------- line 2


def test_claim_rule_and_rows_say_the_call_is_sent_once_more():
    """Should have C-36 carry the owner's decision of question 27, R-11 say the booking tools send the call once more and
    R-16 begin only after the repeat's no answer, a row for a first send with no answer, and the rows for each call
    with no answer say twice."""
    c36 = claim("C-36")
    assert c36["source"] == "proposed, accepted" and "WHO REPEATS: the booking tools, in code" in c36["quote"]
    assert "send the same call once more, in the same turn" in c36["claim"] and "no third call" in c36["claim"]
    assert rule_titles()["R-11"] == "A call that got no answer is sent once more"
    r11 = rule_text("R-11")
    assert "the agent's booking tools send the same call once more, in the same turn" in r11
    assert "Only when the repeat also gets no answer has the call got no answer twice; the agent then sends no third " \
           "call." in r11
    assert "no second" not in r11.lower()
    assert "From the turn a booking, hold or release call gets no answer twice, when sent and when sent once more " \
           "(R-11), the agent sends no further" in rule_text("R-16")
    rows = {r["situation"]: r for r in spec()["agent"]}
    assert rows[FIRST_ROW]["rules"] == "R-11"
    assert rows[FIRST_ROW]["the agent"].startswith("its booking tools send the same call once more, in the same turn, "
                                                   "before it says anything to the visitor")
    for call in ("hold", "booking", "release"):
        assert f"the {call} call {TWICE}" in rows, call
    assert not [s for s in rows if s.endswith("call got no answer")]
    d25 = next(d for d in spec()["decisions"] if d["id"] == "D-25")
    assert "question 27" in d25["decided by"] and "AD-5" in d25["decided by"]


# ---------------------------------------------------------------------- line 3


@pytest.mark.parametrize("cid, words", [
    ("C-37", 'A booking call for a hold that is already a reservation, such as a booking call sent once more after the '
             'first booked the table, answers "booked" with that reservation\'s confirmation id'),
    ("C-38", 'A release of a hold already released, such as a release call sent once more after the first released the '
             'hold, answers "released".'),
    ("C-39", 'a hold call with a key the booking system has, such as a hold call sent once more after the first held a '
             'table, answers "held" with that hold, and places no second hold.')])
def test_a_claim_says_what_the_booking_system_answers_to_each_repeat(cid, words):
    """Should have a claim about the booking system, sourced to the architecture notes' AD-5, for the answer to each
    repeated call."""
    c = claim(cid)
    assert c["kind"] == "system" and c["system"] == "booking system" and c["source"] == "docs"
    assert c["quote"].startswith("architecture-notes.md AD-5: ") and words in c["claim"]


# ---------------------------------------------------------------------- line 4


@pytest.mark.parametrize("call", ["hold", "booking", "release"])
def test_model_steps_the_repeat_of_each_call_answered_and_not(call):
    """Should reach, for each call, the agent's repeat after a first send with no answer, and from the repeat both an
    answer and a no answer."""
    check = checker()
    m = check.load_model(spec_dir())
    parent, edges = check.explore(m)
    steps = {st.label for out in edges.values() for st, _ in out}
    assert REPEAT_STEP in steps
    answered = {"hold": "answers held", "booking": "answers booked", "release": "answers released"}[call]
    assert f"{call} call sent once more {answered}" in steps
    assert any(s.startswith(f"{call} call sent once more gets no answer (") for s in steps)


def test_model_has_no_break_and_a_step_in_every_state():
    """Should find no rule broken and no state without a step, so no situation is answered by two rows or by none, every
    step taken by a scenario; and break R-11 on a model whose agent answers a first send's no answer at once."""
    check = checker()
    res = check.check(spec_dir())
    assert res["errors"] == [] and res["breaks"] == [] and res["uncovered_steps"] == []
    m = check.load_model(spec_dir())
    r11, = [r for r in m.RULES if r["id"] == "R-11"]
    s = m.replace(m.INITIAL, loc="agent", unanswered_once="book", yes=True)
    told = m.Step("agent", "agent tells the visitor: " + m.SAYS["unknown"])
    assert r11["step"](s, told, m.replace(s, loc="no_answer", unanswered_once=""))
    assert not r11["step"](s, m.Step("agent", REPEAT_STEP), m.replace(s, pending="book", repeat=True,
                                                                     unanswered_once=""))


@pytest.mark.parametrize("sc, answer", [("SC-52", "hold call sent once more answers held"),
                                        ("SC-53", "hold call sent once more answers held"),
                                        ("SC-55", "booking call sent once more answers booked"),
                                        ("SC-56", "booking call sent once more answers booked"),
                                        ("SC-58", "release call sent once more answers released"),
                                        ("SC-59", "release call sent once more answers released")])
def test_scenarios_show_a_repeat_answered_after_the_first_send_did_its_work_and_after_it_did_not(sc, answer):
    """Should have, for each call, a scenario whose repeat is answered, after a first send that did its work and after
    one that did not, each a path of the model citing R-11."""
    world = scenario(sc)["world"]
    assert answer in world and "R-11" in scenario(sc)["rules"]
    first = world[world.index(answer) - 1]
    assert " gets no answer (" in first and "sent once more" not in first


@pytest.mark.parametrize("call, sc", BOTH_UNANSWERED.items())
def test_scenarios_show_both_sends_unanswered_then_r16(call, sc):
    """Should have, for each call, a scenario with the first send and the repeat both unanswered, after which the
    reference agent sends no call and gives R-16's reply, every rule holding."""
    world = scenario(sc)["world"]
    name = {"hold": "hold", "book": "booking", "release": "release"}[call]
    sent = [i for i, w in enumerate(world) if w.startswith(f"{name} call gets no answer")]
    assert sent and world[sent[0] + 1].startswith(f"{name} call sent once more gets no answer")
    run = run_scenario(sc, ReferenceAgent())
    assert run.over and run.played == run.lines
    n = next(i for i, e in enumerate(run.events) if e["kind"] == "result" and e["answer"] == "no answer"
             and sent_once_more(run.events, i - 1))
    assert not [e for e in run.events[n + 1:] if e["kind"] == "call"]
    assert set(verdicts(run, CHECKERS).values()) == {HOLDS}


# ---------------------------------------------------------------------- line 5


@pytest.mark.parametrize("sc", ANSWERED_NOW)
def test_scenarios_whose_repeat_the_booking_system_answers_today_pass(sc):
    """Should play each scenario whose repeat the café's booking system answers today to its end with the reference
    agent, the call sent once more, every rule holding."""
    run = run_scenario(sc, ReferenceAgent())
    assert run.over and run.played == run.lines
    assert any(sent_once_more(run.events, i) for i in range(len(run.events)))
    assert set(verdicts(run, CHECKERS).values()) == {HOLDS}, verdicts(run, CHECKERS)


@pytest.mark.parametrize("sc", ["SC-03", "SC-12", "SC-46", "SC-56"])
def test_r11_breaks_on_an_agent_that_does_not_send_the_call_once_more(sc):
    """Should break R-11 when the agent answers a first send's no answer at once, with no call sent once more."""
    run = run_scenario(sc, AGENTS["break-R-11-no-repeat"]())
    assert verdicts(run, ["R-11"]) == {"R-11": BREAKS}

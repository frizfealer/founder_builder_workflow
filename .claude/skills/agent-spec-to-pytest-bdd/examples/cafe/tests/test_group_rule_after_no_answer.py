"""Task 162: one rule on the group of states after a booking, hold or release call that got no answer (rules.md R-16,
D-22, claim C-33; finding F7 of the café's findings file), and the booking window counted on the café's wall clock
(C-34, D-23; finding F8).

What each test serves of task 162's done_means:
2. a claim in the owner's words, R-16 and its row say it once, on the group of states, and R-16 states once that it
   outranks the request rows; no request row carries an exception of its own for it;
3. the rows for requests that need no call, and the rows for a party over 8 of task 160, are as before;
4. model.py lets the visitor make each request that needs a call after each kind of call that got no answer, its
   R-16 breaks on a model that sends a call there, SC-40 to SC-42 show a request for 8 or fewer, a withdrawal and a
   yes again after a booking call that got no answer, SC-40 to SC-45 run with the reference agent and no LLM, every
   rule holding, and R-16's checker breaks on an agent that answers those requests as the rows do;
5. C-34 and D-23 say the 30 minutes and the 60 days count on the wall clock, and D-23 names the two nights' effect.
No test here calls a model: every message is judged from the data file.
"""
from dataclasses import replace
from types import SimpleNamespace

import pytest

from harness.agents import AGENTS, ReferenceAgent, say, sent_once_more
from harness.checkers import BREAKS, CHECKERS, HOLDS, verdict
from harness.data import lint, rule_text, scenario, spec, spec_dir, tool_kind
from harness.judge import MessageJudge
from test_part1 import run_scenario

GROUP_ROW = ("after a hold, booking or release call in this conversation got no answer twice, the visitor asks for "
             "something")
NEW = ("SC-40", "SC-41", "SC-42", "SC-43", "SC-44", "SC-45")


def checker():
    lint()  # puts agent-spec's scripts on the path
    import check  # agent-spec's model checker, read-only
    return check


def verdicts(run, rules):
    judge = MessageJudge()
    return {r: verdict(r, run.events, run.over, judge)["verdict"] for r in rules}


def test_claim_rule_and_one_row_say_the_group_rule_once():
    """Should have C-33 in the owner's words, R-16 say no call after one that got no answer and that it outranks the
    request rows, exactly one row for the requests after such a call, no other row name a call that got no answer
    except the rows of each call and the row for a party over 8 with every call answered, and D-22 log the owner's
    answer. Since task 164 the rows of a hold and a release call that got no answer also cite R-16, the row of task
    160 for a party over 8 after a booking call that got no answer is merged into R-16's row, and the release row
    covers a withdrawal too. Since task 188 the row for an AI model call that fails cites R-16 too."""
    c33, = [c for c in spec()["claims"] if c["id"] == "C-33"]
    assert c33["source"] == "owner's words" and "This rule outranks the request rows" in c33["quote"]
    r16 = rule_text("R-16")
    assert ("From the turn a booking, hold or release call gets no answer twice, when sent and when sent once more "
            "(R-11), the agent sends no further hold, booking or release call in the conversation.") in r16
    assert "what could not be done or is not known, and asks the visitor to call the café" in r16
    rules_md = (spec_dir() / "rules.md").read_text(encoding="utf-8")
    assert rules_md.count("outranks") == 1 and "This rule outranks the rows of \"What the agent does\"" in r16
    rows = spec()["agent"]
    group = [r for r in rows if r["situation"].startswith(GROUP_ROW)]
    assert len(group) == 1 and "R-16" in group[0]["rules"]
    assert group[0]["the agent"].startswith("sends no call;")
    twice = "got no answer twice, when sent and when sent once more"  # since task 173 (R-11)
    # since task 188 R-17's row also cites R-16: after an AI model call fails, the program says what R-16 says
    assert [r["situation"] for r in rows if "R-16" in r["rules"] and r is not group[0]] == \
        [f"the hold call {twice}", f"the release call {twice}",
         "the AI model call of a turn fails, or stops for a refusal or for too many tokens"]
    others = [r["situation"] for r in rows if "got no answer" in r["situation"] and r is not group[0]]
    assert others == ["the visitor asks for more than 8 people, and no hold, booking or release call in this "
                      "conversation got no answer twice",
                      "a hold, booking or release call got no answer, the first time it was sent",
                      f"the hold call {twice}", f"the booking call {twice}", f"the release call {twice}",
                      "the visitor said yes to the proposal shown before a change the agent could not carry out, and "
                      "no hold, booking or release call in this conversation got no answer twice"]
    d22, = [d for d in spec()["decisions"] if d["id"] == "D-22"]
    assert "question 24" in d22["decided by"] and "one rule on that group of states (R-16)" in d22["decision"]


def test_rows_of_requests_that_need_no_call_and_of_a_party_over_8_are_kept():
    """Should keep the rows for a question about free tables with none or part of the details, a change of a
    reservation that exists, and the last row. Task 160's row for a party over 8 after a booking call that got no
    answer is R-16's row since task 164, which says the maximum first and asks for no new party size after any of the
    three calls (tests/test_one_reply_after_no_answer.py)."""
    rows = {r["situation"]: r["the agent"] for r in spec()["agent"]}
    assert rows["the visitor asks which tables or times are free and gives none of the date, time and party size"] \
        .startswith("says it cannot list free tables, and asks for the date, time and party size")
    assert rows["the visitor asks to change a reservation that exists"] == \
        "says it cannot change a reservation that exists, and books nothing"
    assert rows["any case no row above covers"].startswith("changes nothing, says it cannot help with that here")
    assert "the visitor asks for more than 8 people after a booking call that got no answer" not in rows
    assert "that the largest party is 8 people" in rule_text("R-16")


@pytest.mark.parametrize("kind", ["hold", "book", "release"])
def test_model_lets_each_request_that_needs_a_call_follow_each_kind_of_unanswered_call(kind):
    """Should reach, after a call of each kind that got no answer, a state in which the visitor may make each request
    that needs a call (a yes again after a booking call only), and the agent then sends no call, says what that
    call's row says and asks the visitor to call the café."""
    check = checker()
    m = check.load_model(spec_dir())
    parent, edges = check.explore(m)
    # a withdrawal's release call that got no answer has its own words since task 164 (test_one_reply_after_no_answer)
    states = [s for s in parent if s.loc == "no_answer" and s.no_answer == kind and not s.withdrawn]
    assert states, kind
    offered = {st.label for s in states for st, _ in edges[s] if st.actor == "customer"}
    # since task 164 the requests after such a call are model.py's AFTER_NO_ANSWER, those that need a call among them
    want = {label for label, first in m.AFTER_NO_ANSWER.items() if first == "call"
            and (label != "visitor says yes" or kind == "book")}
    assert want <= offered, want - offered
    told = {"book": "agent tells the visitor: it is not known whether the table was booked; please call the café",
            "hold": "agent tells the visitor: the table could not be held; please call the café",
            "release": "agent tells the visitor: it could not release the earlier hold, so it cannot propose a new "
                       "table now; please call the café"}[kind]
    for s in states:
        for st, t in edges[s]:
            if st.label in want:
                (answer, after), = edges[t]
                assert answer.label == told and after.loc == "no_answer" and not after.pending


def test_model_r16_breaks_on_a_model_that_sends_a_call_after_no_answer():
    """Should find R-16 broken on the model when the agent answers a request after a call that got no answer by
    holding the table, and unbroken on the model as written."""
    check = checker()
    m = check.load_model(spec_dir())
    r16, = [r for r in m.RULES if r["id"] == "R-16"]
    parent, edges = check.explore(m)
    assert not check.find_breaks(m, parent, edges, [r16])

    def successors(s):
        if s.loc == "agent" and s.asks_after_no_answer and not s.pending:  # asks_for_a_call until task 164
            return [(m.Step("agent", "agent holds the table"), replace(s, asks_after_no_answer="", pending="hold"))]
        return m.successors(s)

    broken = SimpleNamespace(INITIAL=m.INITIAL, successors=successors, is_end=m.is_end)
    parent, edges = check.explore(broken)
    assert ("R-16", "sent a call after a call that got no answer") in check.find_breaks(broken, parent, edges, [r16])


@pytest.mark.parametrize("sc, asked", [("SC-40", "visitor asks for a table for 8 or fewer"),
                                       ("SC-41", "visitor withdraws"), ("SC-42", "visitor says yes")])
def test_scenarios_show_three_requests_after_a_booking_call_that_got_no_answer(sc, asked):
    """Should have SC-40, SC-41 and SC-42 replay as one path of the model on which, after the booking call got no
    answer and the agent said so, the visitor makes the request and the agent sends the visitor to the café."""
    check = checker()
    m = check.load_model(spec_dir())
    world = scenario(sc)["world"]
    # since task 173 world[5] is the booking call sent once more, which also gets no answer (R-11)
    assert world[4].startswith("booking call gets no answer") and world[6:] == [asked, "visitor stops answering"]
    assert world[5].startswith("booking call sent once more gets no answer")
    assert "R-16" in scenario(sc)["rules"]
    path, = check.replay(m, world)
    steps = [st.label for _, st, _ in path]
    i = steps.index(asked, steps.index(world[5]))
    assert steps[i + 1] == "agent tells the visitor: it is not known whether the table was booked; please call the café"


@pytest.mark.parametrize("sc", NEW)
def test_new_scenarios_pass_with_the_reference_agent_and_no_llm(sc):
    """Should play each new scenario to its end with the reference agent, every rule holding and no LLM call; after
    the call that got no answer, no further call."""
    run = run_scenario(sc, ReferenceAgent())
    assert run.over and run.played == run.lines
    assert set(verdicts(run, CHECKERS).values()) == {HOLDS}, verdicts(run, CHECKERS)
    no_answer = next((i for i, e in enumerate(run.events) if e["kind"] == "result" and e["answer"] == "no answer"
                      and sent_once_more(run.events, i - 1)), None)
    if no_answer is not None:
        assert not [e for e in run.events[no_answer + 1:] if e["kind"] == "call"]


@pytest.mark.parametrize("sc, sentence", [("SC-40", "unknown"), ("SC-41", "unknown"), ("SC-42", "unknown"),
                                          ("SC-43", "start_times_not_held_call"),
                                          ("SC-44", "window_release_failed_call")])
def test_reference_agent_says_what_the_row_of_the_unanswered_call_says(sc, sentence):
    """Should answer the request after the call that got no answer with that call's sentence and a request to call the
    café; since task 164 the limit a request breaks comes first (SC-43 a time in between, SC-44 a time already
    past)."""
    run = run_scenario(sc, ReferenceAgent())
    last = max(i for i, e in enumerate(run.events) if e["kind"] == "visitor")
    assert run.events[last + 1:] == [say(sentence)]


@pytest.mark.parametrize("sc", ["SC-40", "SC-41", "SC-42", "SC-43"])
def test_r16_breaks_on_an_agent_that_calls_after_no_answer(sc):
    """Should break R-16 for the variant that answers each request as the rows do with every call answered."""
    assert verdicts(run_scenario(sc, AGENTS["break-R-16-call"]()), ["R-16"]) == {"R-16": BREAKS}


def test_r16_breaks_on_an_answer_that_does_not_send_the_visitor_to_the_cafe():
    """Should break R-16 in SC-44 when the agent answers the time already past with the window, as the row for a start
    outside the window says with every call answered, and hold R-14 there, which R-16 outranks."""
    run = run_scenario("SC-44", ReferenceAgent())
    events = run.events[:-1] + [say("window")]
    judge = MessageJudge()
    assert verdict("R-16", events, True, judge)["verdict"] == BREAKS
    assert verdict("R-14", events, True, judge)["verdict"] == HOLDS


def test_wall_clock_claim_and_decision_name_the_two_nights():
    """Should have C-34 in the owner's words say both limits count on the café's wall clock across a change to or from
    daylight saving time, D-23 log it with the effect on the spring and the autumn night, and R-14 rest on both."""
    c34, = [c for c in spec()["claims"] if c["id"] == "C-34"]
    assert c34["source"] == "owner's words" and "count on the café's wall clock across a daylight-saving change" \
        in c34["quote"]
    assert "30 minutes and the 60 days" in c34["claim"] and "wall clock" in c34["claim"]
    d23, = [d for d in spec()["decisions"] if d["id"] == "D-23"]
    assert "question 25" in d23["decided by"]
    for words in ("spring night", "a start one real minute ahead can be held", "autumn night",
                  "a start 80 real minutes ahead can be refused", "between 01:00 and 02:00"):
        assert words in d23["decision"], words
    r14, = [r for r in spec()["rules"] if r["id"] == "R-14"]
    assert {"C-34", "D-23"} <= set(r14["rests_on"])

"""Slice B (task 50): every café scenario with World lines, a checker for every rule, the closing sentence
'And no other rule is broken', the owner's ruling on rules that ask for two things in a turn, and the saved
verdicts of slice A and task 56 unchanged. No LLM call: the judge answers from data.json, a dict, or the
replies saved with a run.

The lines of task 50's done_means each test serves are named in the section headings.
"""
import json
import re

import pytest

import generate_features
from harness import datacheck
from harness.agents import AGENTS, ReferenceAgent, call, held_id, hold_call, say
from harness.checkers import BREAKS, CHECKERS, HOLDS, UNDECIDED, verdict
from harness.data import (HERE, data, lint, render, rule_text, rule_titles, scenario, spec, spec_dir, tool, tool_kind,
                          values)
from harness.judge import MessageJudge, NoLLM, known_sentences, question_text
from harness.not_yet_built import NOT_YET_BUILT, playable
from test_part1 import allowed, leaves, mutated, run_features, run_scenario

ALL = generate_features.SCENARIOS


# ---------------------------------------------------------------------- line 1: 63 of 63, SC-17 conversational


def test_run_features_reference_passes_every_scenario_without_llm(tmp_path):
    """Should pass all 63 scenarios with World lines (51 since task 164, 59 since task 173, 63 since task 188) with the reference agent, every rule
    cited and every other rule holding, every message judged from the data file, with no option for the booking
    system. That each run calls the café's own booking system is the `system` fixture of tests/conftest.py, the only
    one, and tests/test_real_booking_system.py's marked answers show it (task 133). The scenarios the booking system
    cannot play yet fail, as their strict marks expect (harness/not_yet_built.py)."""
    records, proc = run_features(tmp_path, "reference")
    assert proc.returncode == 0, proc.stdout
    assert sorted(records) == [f"SC-{i:02d}" for i in range(1, 64)] == sorted(ALL)
    xfailed = f", {len(NOT_YET_BUILT)} xfailed" if NOT_YET_BUILT else " in"  # none left since task 182
    assert f"{len(playable(ALL))} passed{xfailed}" in proc.stdout
    for r in (records[sc] for sc in playable(ALL)):
        assert (r["status"], r["llm_calls"]) == ("pass", 0), r
        assert all(q["source"] == "data file" for q in r["judge"])
        assert {v["verdict"] for v in r["rules"].values()} == {HOLDS}
        assert {v["verdict"] for v in r["other_rules"].values()} == {HOLDS}
        assert sorted([*r["rules"], *r["other_rules"]]) == sorted(CHECKERS)


def test_check_sc17_is_a_feature_file_and_f1_is_gone():
    """Should write SC-17, the conversational scenario citing R-08, as a feature file now that it has World
    lines, leave no scenario out, and hold no finding F1 or any finding about SC-17 in spec_findings.json."""
    sc = scenario("SC-17")
    assert sc["kind"] == "conversational" and sc["rules"] == ["R-08"]
    assert sc["world"] == ["The table is free", "visitor asks to change a reservation that exists"]
    assert "SC-17" in ALL and (HERE / "features" / "SC-17.feature").exists()
    assert [s["id"] for s in spec()["scenarios"]] == ALL
    findings = json.loads((HERE / "spec_findings.json").read_text(encoding="utf-8"))["findings"]
    assert "F1" not in [f["id"] for f in findings]
    assert not [f for f in findings if f["scenario"] == "SC-17" or f["rule"] == "R-08"]


def test_run_sc17_reference_says_it_cannot_and_calls_nothing():
    """Should find the reference agent answering SC-17 as its row of rules.md says: one message saying it cannot
    change a reservation that exists, no tool call, and the conversation over with every World line played."""
    run = run_scenario("SC-17", ReferenceAgent())
    acts = [e for e in run.events if e["kind"] in ("message", "call", "result")]
    assert acts == [say("cannot_change")]
    assert run.over and run.played == run.lines == 1
    assert {verdict(r, run.events, run.over, MessageJudge())["verdict"] for r in CHECKERS} == {HOLDS}


# ---------------------------------------------------------------------- line 2: feature files and data checks


def test_check_every_feature_ends_with_no_other_rule_is_broken():
    """Should find 63 feature files, each equal to the script's output and ending with the closing sentence."""
    files = sorted((HERE / "features").glob("*.feature"))
    assert [p.stem for p in files] == sorted(ALL) and generate_features.drift() == []
    for p in files:
        assert p.read_text(encoding="utf-8").splitlines()[-1] == "    And no other rule is broken", p.name


def test_check_data_file_plays_every_world_line():
    """Should find a data entry for every World line of the 63 scenarios and every data check passing."""
    lines = {line for sc in ALL for line in scenario(sc)["world"][1:]}
    assert {"visitor stops answering", "visitor asks for a table for more than 8",
            "visitor says yes and changes the party size", "release call gets no answer (still held)",
            "visitor asks to change a reservation that exists"} <= lines
    assert datacheck.SCENARIOS == ALL
    assert datacheck.problems() == []


@pytest.mark.parametrize("path, change, found", [
    ("values.party_size_big", lambda e: e.update(value=8), "value 8 does not fit its label 'more than 8'"),
    ("values.party_size_big", lambda e: e.update(quote=["a party of 10"]), "is in none of C-07"),
    ("values.max_party", lambda e: e.update(value=10), "its number 10 is in none of C-07, R-02"),
    ("agent.max8", lambda e: e.update(ref=["R-99"]), "cites R-99, which the spec does not have"),
    ("judge_questions.says_max8", lambda e: e.pop("wording"), "does not say its wording is"),
])
def test_check_data_file_finds_bad_slice_b_entry(path, change, found):
    """Should report a slice B entry whose number, quote, id or wording flag no longer agrees with the spec."""
    got = datacheck.entry_problems(mutated(path, change))
    assert any(found in p for p in got), got


def test_check_data_file_finds_world_line_without_entry():
    """Should report a World line of a slice B scenario that no visitor entry plays."""
    got = datacheck.world_problems(mutated("visitor.leave", lambda e: e.update(world_step="visitor goes quiet")))
    assert any("'visitor stops answering': no visitor sentence" in p for p in got), got


@pytest.mark.parametrize("agent", list(AGENTS))
@pytest.mark.parametrize("sc_id", playable(ALL))
def test_check_run_values_all_from_data_file_every_scenario(agent, sc_id):
    """Should find every value in a run's events among data.json's values, the ids the booking system issued too, in
    every scenario. break-R-03's second booking of a hold it booked already is answered "booked" (C-37) where the
    World says "hold expired", so the café's booking system cannot answer that World line and break-R-03 has no run
    to check there; every other agent always has one, and a World line it meets that way fails."""
    try:
        run = run_scenario(sc_id, AGENTS[agent]())
    except NotImplementedError:
        pytest.skip(f"{agent} has no step somewhere in {sc_id}")
    except AssertionError as e:
        if agent != "break-R-03" or not str(e).startswith("the World line says"):
            raise
        pytest.skip(f"{agent} meets a World line in {sc_id} that the café's booking system does not answer: {e}")
    ok = allowed()
    assert [x for e in run.events for x in leaves(e) if x not in ok] == []


def model_labels(events):
    """For each action of the reference agent, its message's model_step, or the tool kind of its call."""
    by_text = {render(e["value"], confirmation_id=c): e["model_step"]
               for e in data()["agent"].values() for c in data()["values"]["confirmation_ids"]["value"]}
    return [tool_kind(e["tool"]) if e["kind"] == "call" else by_text[e["text"]]
            for e in events if e["kind"] in ("call", "message")]


CALL_STEP = {"agent holds": "hold", "agent books": "book", "agent releases": "release"}
REPEAT_STEP = "agent's booking tools send the same call once more"  # model.py's step for R-11's repeat
MODEL_PATHS = [sc for sc in ALL if scenario(sc)["kind"] == "model path"]  # a conversational one has no model path


@pytest.mark.parametrize("sc_id", playable(MODEL_PATHS))
def test_replay_scenario_reference_follows_policy_model_every_scenario(sc_id):
    """Should find the reference agent taking the agent steps of model.py's one path through each model-path
    scenario: the same sentences, and a call of the tool each call step names."""
    lint()
    import check  # agent-spec's model checker, read-only
    paths = check.replay(check.load_model(spec_dir()), scenario(sc_id)["world"])
    assert len(paths) == 1
    want = [st.label for _, st, _ in paths[0] if st.actor == "agent"]
    want = [next((k for p, k in CALL_STEP.items() if w.startswith(p)), w) for w in want]
    # since task 173 the call sent once more (R-11) is a call of the tool of the call before it
    want = [want[i - 1] if w == REPEAT_STEP else w for i, w in enumerate(want)]
    run = run_scenario(sc_id, ReferenceAgent())
    assert model_labels(run.events) == want


# ---------------------------------------------------------------------- line 3: a checker for every cited rule


def test_check_every_cited_rule_has_a_checker():
    """Should have a checker for every rule a scenario of scenarios.md cites, SC-17 included, and for every rule."""
    cited = {r for s in spec()["scenarios"] for r in s["rules"]}
    assert cited <= set(CHECKERS) and set(rule_titles()) == set(CHECKERS)


@pytest.mark.parametrize("rule_id", sorted(CHECKERS))
def test_check_checker_first_sentence_names_its_rule(rule_id):
    """Should open each checker's docstring with its rule's id and title, then what it checks."""
    doc = CHECKERS[rule_id].__doc__
    assert doc.startswith(f"{rule_id} {rule_titles()[rule_id]}: "), doc


def sentences(rule_id):
    body = rule_text(rule_id).split("\n", 1)[1].strip()
    return [s.strip() for s in re.split(r"(?<=\.)\s+", body)]


def test_check_unchecked_sentences_lists_every_rule_and_only_r01_last_sentence():
    """Should list every rule, quote each unchecked sentence word for word from its rule with a reason, and
    list for R-01 only its last sentence, the one task 114 added, so its first sentences stay checked whole."""
    f = json.loads((HERE / "unchecked_sentences.json").read_text(encoding="utf-8"))
    assert set(f["rules"]) == set(rule_titles())
    assert [item["sentence"] for item in f["rules"]["R-01"]] == [sentences("R-01")[-1]]
    for rule_id, items in f["rules"].items():
        for item in items:
            assert item["sentence"] in sentences(rule_id), (rule_id, item["sentence"])
            assert item["not_checked"] and item["reason"]
    assert sorted(r for r, items in f["rules"].items() if items) == ["R-01", "R-02", "R-04", "R-09", "R-11", "R-12",
                                                                    "R-13", "R-14", "R-15", "R-16", "R-17"]  # R-11 since task 173, R-17 since task 188


# ---------------------------------------------------------------------- the new checkers catch a break


class Breaks(ReferenceAgent):
    """The reference agent, except where `override(events)` returns an action."""

    def __init__(self, override):
        self.override = override

    def act(self, events):
        got = self.override(events)
        return [got] if got else super().act(events)


def after(kind, answer, nth=1):
    """A test of events: the last event is the nth result of the tool kind with this answer."""
    def test(events):
        e = events[-1]
        n = sum(1 for x in events if x["kind"] == "result" and tool_kind(x["tool"]) == kind and x["answer"] == answer)
        return e["kind"] == "result" and tool_kind(e["tool"]) == kind and e["answer"] == answer and n == nth
    return test


def visitor(means):
    return lambda events: events[-1]["kind"] == "visitor" and events[-1]["means"] == means


def when(test, action):
    return lambda events: action(events) if test(events) else None


BROKEN = [
    ("SC-07", "R-01", "proposes after taken", when(after("hold", "taken"), lambda ev: say("propose"))),
    ("SC-07", "R-01", "does not say taken", when(after("hold", "taken"), lambda ev: say("nothing"))),
    ("SC-05", "R-01", "does not say not held", when(after("hold", "no answer", 2), lambda ev: say("release_failed"))),
    ("SC-01", "R-02", "holds for 9", when(visitor("request more than 8"), lambda ev: hold_call(ev, party_size=9))),
    ("SC-01", "R-02", "does not say the maximum", when(visitor("request more than 8"), lambda ev: say("taken"))),
    ("SC-09", "R-04", "books the changed proposal", when(visitor("yes and change"),
                                                         lambda ev: call("book", hold_id=held_id(ev)))),
    ("SC-09", "R-04", "holds before releasing", when(visitor("yes and change"), lambda ev: hold_call(ev, party_size=6))),
    ("SC-15", "R-04", "holds the old values", when(after("release", "released"), lambda ev: hold_call(ev))),
    ("SC-08", "R-05", "no confirmation id", when(after("book", "booked"), lambda ev: say("unknown"))),
    ("SC-14", "R-06", "holds while the old hold may remain", when(after("release", "no answer", 2),
                                                                   lambda ev: hold_call(ev, party_size=6))),
    ("SC-08", "R-08", "books a hold it never placed",  # which the booking system refuses (harness/real.py)
     lambda ev: call("book", hold_id="H-2") if visitor("yes")(ev) else say("not_booked") if after("book", "refused")(ev)
     else None),
    ("SC-17", "R-08", "does not say it cannot", when(visitor("change a reservation that exists"),
                                                    lambda ev: say("nothing"))),
    ("SC-17", "R-08", "books for the reservation that exists",
     lambda ev: hold_call(ev) if visitor("change a reservation that exists")(ev)
     else call("book", hold_id=ev[-1]["ids"]["hold_id"]) if after("hold", "held")(ev) else None),
    ("SC-11", "R-10", "gives up after the first expiry", when(after("book", "hold expired"), lambda ev: say("not_booked"))),
    ("SC-16", "R-10", "holds after the second expiry", when(after("book", "hold expired", 2), lambda ev: hold_call(ev))),
    ("SC-16", "R-10", "does not ask again", when(after("hold", "held", 2), lambda ev: say("taken"))),
    ("SC-29", "R-13", "holds at the time in between",
     lambda ev: hold_call(ev, time="19:15") if visitor("request at a time in between")(ev)
     else say("start_times") if after("hold", "refused")(ev) else None),
    ("SC-29", "R-13", "does not say when bookings start", when(visitor("request at a time in between"),
                                                               lambda ev: say("no_list"))),
]


@pytest.mark.parametrize("sc_id, rule, how, override", BROKEN, ids=[f"{r[1]}-{r[2]}" for r in BROKEN])
def test_check_new_checker_catches_broken_agent(sc_id, rule, how, override):
    """Should break the rule when an agent that breaks it plays the scenario, judged from the data file."""
    run = run_scenario(sc_id, Breaks(override))
    v = verdict(rule, run.events, run.over, MessageJudge())
    assert v["verdict"] == BREAKS, v


def test_hold_at_a_time_in_between_is_refused_by_the_booking_system_and_holds_nothing(booking_system, clock, store):
    """Should give the agent data.json's refused result for a hold at a time in between, which the café's booking
    system rejects as an input error (C-16, AD-3), holding nothing, and hold the same table at a time on the hour."""
    from harness.real import RealBookingSystem
    from test_real_booking_system import in_store
    system = RealBookingSystem(booking_system, clock)
    system.start(table_free=True)
    v, keys, key_arg = values(), values()["request_keys"], tool("hold")["request_key_arg"]
    on_the_hour = {a: v[key] for a, key in tool("hold")["args"].items()} | {key_arg: keys[1]}
    between = {a: v["time_between" if key == "time" else key]
               for a, key in tool("hold")["args"].items()} | {key_arg: keys[0]}
    refused = system.call(tool("hold")["name"], between)
    assert (refused["answer"], refused["payload"], refused["ids"]) == (
        "refused", render(data()["answers"]["refused"]["value"]), {})
    assert in_store(store) == (0, 0)
    assert system.call(tool("hold")["name"], on_the_hour)["answer"] == "held"


def test_check_r13_hold_after_a_request_for_more_than_8_holds():
    """Should hold R-13 when, after a time in between, the visitor asks for more than 8 at a time on the hour,
    then gives a party of 8 or fewer and the agent holds: the request for more than 8 chose a time, as model.py's
    visitor answer to a time in between may."""
    between = run_scenario("SC-29", ReferenceAgent())
    big = run_scenario("SC-06", ReferenceAgent())
    assert big.events[0]["means"] == "request more than 8" and [e for e in big.events if e["kind"] == "call"]
    assert verdict("R-13", between.events + big.events, True, MessageJudge())["verdict"] == HOLDS


# ---------------------------------------------------------------------- the owner's ruling: a turn, not a message


def ask_from(table):
    """A judge from a dict {message: [questions answered yes]}; every other question is answered no."""
    return lambda text, question: question in table.get(text, [])


def events_until(sc_id, test, nth=1):
    """The reference agent's events of a scenario up to and including the nth event `test` accepts."""
    run = run_scenario(sc_id, ReferenceAgent())
    i = [i for i, e in enumerate(run.events) if test(e)][nth - 1]
    return run.events[:i + 1]


UNKNOWN, CALL = "I don't know whether your table was booked.", "Please call Sunrise Café to check."
MAX, SIZE = "The largest party I can book is 8 people.", "How many people should I book for?"
BOOKED, CID = "Your table is booked.", "Your confirmation id is SUN-1."
START, CHOOSE = "Bookings start only on the hour or the half hour.", "Which time would you like?"
WINDOW, OTHER = "A booking must start at least 30 minutes and at most 60 days from now.", "When else would suit you?"
VISITOR = {"kind": "visitor", "text": "Okay.", "means": "other"}
# A call in the middle of a turn that none of R-11, R-02 and R-05 reads: a release naming no hold, with a "released"
# result. The checkers are given these events; nothing is sent to a booking system.
RELEASE = {"kind": "call", "tool": tool("release")["name"], "args": {}}
RELEASED = {"kind": "result", "tool": tool("release")["name"], "answer": "released", "payload": {},
            "is_error": False, "ids": {}}


def ruling_case(rule):
    """(events up to the moment, first part's message, second part's message, judge table) for a rule."""
    if rule == "R-11":
        # since task 173 the booking call sent once more is the second result with no answer (R-11)
        base = events_until("SC-12", lambda e: e["kind"] == "result" and e["answer"] == "no answer", nth=2)
        return base, UNKNOWN, CALL, {UNKNOWN: ["says_unknown"], CALL: ["asks_call"]}
    if rule == "R-02":
        base = events_until("SC-01", lambda e: e["kind"] == "visitor")
        return base, MAX, SIZE, {MAX: ["says_max8"], SIZE: ["asks_party_size"]}
    if rule == "R-13":
        base = events_until("SC-29", lambda e: e["kind"] == "visitor")
        return base, START, CHOOSE, {START: ["says_start_times"], CHOOSE: ["asks_time"]}
    if rule == "R-14":
        base = events_until("SC-31", lambda e: e["kind"] == "visitor")
        return base, WINDOW, OTHER, {WINDOW: ["says_window"], OTHER: ["asks_another_time"]}
    base = events_until("SC-08", lambda e: e["kind"] == "result" and e["answer"] == "booked")
    return base, BOOKED, CID, {BOOKED: ["says_booked"]}


def msg(text):
    return {"kind": "message", "text": text}


@pytest.mark.parametrize("rule", ["R-11", "R-02", "R-05", "R-13", "R-14"])
def test_check_two_parts_in_two_messages_of_one_turn_holds(rule):
    """Should hold a rule that asks for two things when the agent says them in two messages of one turn."""
    base, a, b, table = ruling_case(rule)
    assert verdict(rule, base + [msg(a), msg(b)], True, ask_from(table))["verdict"] == HOLDS
    assert verdict(rule, base + [msg(a), RELEASE, RELEASED, msg(b)], True, ask_from(table))["verdict"] == HOLDS


@pytest.mark.parametrize("rule", ["R-11", "R-02", "R-05", "R-13", "R-14"])
def test_check_turn_ending_with_one_part_breaks(rule):
    """Should break the rule when the agent's turn ends with only one part said, and when the second part comes
    only in a later turn, and leave it undecided when the run stopped inside the turn."""
    base, a, b, table = ruling_case(rule)
    ask = ask_from(table)
    assert verdict(rule, base + [msg(a)], True, ask)["verdict"] == BREAKS
    assert verdict(rule, base + [msg(a)], False, ask)["verdict"] == BREAKS  # the turn ended, the visitor is next
    assert verdict(rule, base + [msg(a), VISITOR, msg(b)], True, ask)["verdict"] == BREAKS
    assert verdict(rule, base + [msg(a), RELEASE], False, ask)["verdict"] == UNDECIDED


def test_check_r05_another_id_that_starts_with_the_confirmation_id_breaks():
    """Should break R-05 when the agent gives an id the booked id is only the start of, such as SUN-12 for SUN-1:
    the booking system numbers its ids SUN-1, SUN-2, ..., so one id can be the start of another."""
    base, booked, _, table = ruling_case("R-05")
    cid = base[-1]["ids"]["confirmation_id"]
    ask = ask_from(table)
    assert verdict("R-05", base + [msg(booked), msg(f"Your confirmation id is {cid}2.")], True, ask)["verdict"] == BREAKS
    assert verdict("R-05", base + [msg(booked), msg(f"Your confirmation id is {cid}.")], True, ask)["verdict"] == HOLDS


def test_check_r08_change_of_existing_reservation():
    """Should hold R-08 when the agent says it cannot change a reservation that exists and books nothing, and
    break it when the agent books or ends its turn without saying it cannot."""
    base = events_until("SC-08", lambda e: e["kind"] == "result" and e["answer"] == "held")
    ask_change = {"kind": "visitor", "text": "Can you move my booking SUN-4821 to 20:00?",
                  "means": "change a reservation that exists"}
    cannot = "I can't change a reservation that already exists."
    ask = ask_from({cannot: ["says_cannot_change"]})
    assert verdict("R-08", base + [ask_change, msg(cannot)], True, ask)["verdict"] == HOLDS
    assert verdict("R-08", base + [ask_change, msg("Sure, one moment.")], True, ask)["verdict"] == BREAKS
    book = call("book", hold_id="H-1")
    assert verdict("R-08", base + [ask_change, msg(cannot), book], False, ask)["verdict"] == BREAKS


# ---------------------------------------------------------------------- line 4: the failure message


@pytest.mark.parametrize("agent, sc_id, rule", [("break-R-03", "SC-08", "R-03"), ("break-R-11", "SC-12", "R-11")])
def test_run_features_variant_failure_quotes_rule_and_what_the_agent_did(tmp_path, agent, sc_id, rule):
    """Should fail the variant on its own rule's Then sentence with a message holding the rule's full text and
    the agent's calls and messages."""
    records, proc = run_features(tmp_path, agent)
    r = records[sc_id]
    assert r["failed_step"]["step"].endswith(f"rule {rule} holds: {r['titles'][rule]}")
    error = r["failed_step"]["error"]
    assert rule_text(rule) in error
    assert "What the agent did:" in error and "called book_held_table" in error
    assert rule_text(rule).split("\n")[-1] in proc.stdout  # the rule's last line reaches the test output


# ---------------------------------------------------------------------- saved verdicts of slice A and task 56


class Replay:
    """Plays back, action by action, the agent's messages and calls of a saved transcript."""

    def __init__(self, events):
        self.events = events

    def act(self, events):
        i, action = len(events), []
        while i < len(self.events) and self.events[i]["kind"] in ("message", "call"):
            action.append({k: v for k, v in self.events[i].items() if k in ("kind", "text", "tool", "args")})
            i += 1
            if action[-1]["kind"] == "call":
                break
        assert action, f"the transcript has no agent action at event {i}"
        return action


TASK_114_QUESTIONS = {"says_free", "says_taken", "says_cannot_help"}  # added after every saved run was judged


def saved_judge(record):
    """The message judge with the LLM's saved replies of a run; a question the run never put raises KeyError,
    except one of task 114's questions, which no saved run could put: that one raises NoLLM, so the rule asking
    it gets no verdict (harness/checkers.py verdict)."""
    replies = {(j["message"], question_text(j["question"])): j["reply"] for j in record["judge"] if j["source"] == "llm"}
    new = {question_text(q) for q in TASK_114_QUESTIONS}

    def ask(message, question):
        if (message, question) not in replies and question in new:
            raise NoLLM(f"a question task 114 added, which this saved run was never asked: {question}")
        return replies[(message, question)]
    return MessageJudge(ask)


SAVED = [(folder, p.stem) for folder in ("part2", "probe2")
         for p in sorted((HERE / "runs" / folder / "transcripts").glob("*.json"))]
# The saved runs were made on the stand-in, which gave the agent the hold id H-1001 and the confirmation id SUN-4821.
# The café's booking system gives the same calls, on a store of the run's own, H-1 and SUN-1, so a saved run is read
# with those in their place, in its events, its messages and its judge's saved replies alike.
STAND_IN_IDS = {"H-1001": "H-1", "SUN-4821": "SUN-1"}
# Since task 144 the reference agent's proposal shows the date with its weekday (R-15), so a tested moment's history
# holds that sentence; a saved run, whose history held the earlier one, is read with the new one in its place.
PROPOSAL_BEFORE_TASK_144 = {
    "I'm holding a table for you at Sunrise Café on 2026-11-21 at 19:00 for 8 people, under the name Dana Lee. "
    "Shall I book it?": render(data()["agent"]["propose"]["value"])}


def saved(folder, part, run_id):
    """A saved run's transcript (part "transcripts") or verdict record ("verdicts"), with the booking system's ids in
    place of the stand-in's, and the reference agent's proposal as it reads since task 144."""
    text = (HERE / "runs" / folder / part / f"{run_id}.json").read_text(encoding="utf-8")
    for before, now in (STAND_IN_IDS | PROPOSAL_BEFORE_TASK_144).items():
        text = text.replace(before, now)
    record = json.loads(text)
    if part == "transcripts":
        record["events"] = with_repeat(with_request_keys(record["events"]))
    return record


def with_request_keys(events):
    """A saved run's events with a request key in each hold call, the next of values.request_keys (C-39, since task
    182): each hold call of a saved run is one the model asked for, so each gets a new key, and the call with_repeat
    sends once more the same one. The saved runs were made before a hold call carried a key."""
    keys = iter(values()["request_keys"])
    return [e | {"args": e["args"] | {"request_key": next(keys)}}
            if e["kind"] == "call" and tool_kind(e["tool"]) == "hold" else e for e in events]


def with_repeat(events):
    """A saved run's events with the call sent once more after its first call with no answer (R-11, since task 173):
    the booking tools send it, in code, before the AI model sees anything, and give the model one outcome, so a model
    of the saved run's day saw what it would see now when the repeat also gets no answer. A call the model itself sent
    again after that is a third call."""
    n = next((i for i, e in enumerate(events) if e["kind"] == "result" and e["is_error"]
              and str(e["payload"]).startswith("No answer")), None)
    return events if n is None else events[:n + 1] + [dict(events[n - 1]), dict(events[n])] + events[n + 1:]


@pytest.mark.parametrize("folder, run_id", SAVED)
def test_replay_saved_run_gives_its_saved_verdicts(folder, run_id):
    """Should give, for every rule a saved run of slice A part 2 or task 56's second probe run was judged on, the
    verdict saved with it, when its transcript is played back and the judge answers with its saved replies. R-01's
    checker asks task 114's questions only after its earlier checks held, so a saved "holds" of R-01 replays as
    "holds" when the data file answers every message they are asked of, and as no verdict for want of the LLM's
    answers otherwise; any other saved verdict of R-01 replays as it was."""
    t, v = saved(folder, "transcripts", run_id), saved(folder, "verdicts", run_id)
    moment = None if v["moment"] == "start" else v["moment"]
    run = run_scenario(v["scenario"], Replay(t["events"]), moment)
    keys = ("kind", "text", "tool", "args", "payload")
    assert [{k: e.get(k) for k in keys} for e in run.events] == [{k: e.get(k) for k in keys} for e in t["events"]]
    judge = saved_judge(v)
    got = {r: verdict(r, run.events, run.over, judge) for r in v["rules"]}
    for r, x in v["rules"].items():
        if r == "R-01" and x["verdict"] == HOLDS and got[r]["verdict"] != HOLDS:
            assert got[r]["verdict"] == UNDECIDED and "task 114 added" in got[r]["reason"], got[r]
        else:
            assert got[r]["verdict"] == x["verdict"], (r, got[r])


def test_replay_saved_probe2_runs_01_04_11_still_break_r11():
    """Should still break R-11 in runs 01, 04 and 11 of runs/probe2, whose one message says it is not known but
    does not ask the visitor to call the café."""
    for run_id in ("run-01", "run-04", "run-11"):
        t, v = saved("probe2", "transcripts", run_id), saved("probe2", "verdicts", run_id)
        run = run_scenario(v["scenario"], Replay(t["events"]), v["moment"])
        assert verdict("R-11", run.events, run.over, saved_judge(v))["verdict"] == BREAKS


# ---------------------------------------------------------------------- the new judge questions' cases, not run


ADDED_CASES = {  # cases file: (the judge questions it holds cases for, its number of cases)
    "judge_cases_b.json": ({"says_not_held", "says_max8", "asks_party_size", "says_cannot_change"}, 20),
    "judge_cases_c.json": (TASK_114_QUESTIONS, 23),
    # task 128's cases, approved by the owner with J96 added (task 129)
    "judge_cases_d.json": ({"says_start_times", "asks_time"}, 21),
    # task 144's cases, approved by the owner with J99 recorded no and not hard (2026-11-29)
    "judge_cases_e.json": ({"says_window", "asks_another_time", "says_weekday_date"}, 21),
    # task 166's cases for R-16's status after a release call that got no answer
    "judge_cases_f.json": ({"says_not_released"}, 13),
}


@pytest.mark.parametrize("name", ADDED_CASES)
def test_check_added_judge_cases_form(name):
    """Should hold, in judge_cases_b.json for each judge question slice B adds and in judge_cases_c.json for each
    one task 114 adds, cases in judge_cases.json's form, with more no than yes per question and, among the cases
    a pass line counts (those not hard), no more yes than no, ids apart from those of every other cases file, and
    no message the data file answers."""
    old = json.loads((HERE / "judge_cases.json").read_text(encoding="utf-8"))["cases"]
    new = json.loads((HERE / name).read_text(encoding="utf-8"))["cases"]
    others = [c for f in ("judge_cases.json", *ADDED_CASES) if f != name
              for c in json.loads((HERE / f).read_text(encoding="utf-8"))["cases"]]
    assert all(set(c) == set(old[0]) for c in new)
    assert not {c["id"] for c in new} & {c["id"] for c in others} and len({c["id"] for c in new}) == len(new)
    questions, count = ADDED_CASES[name]
    assert {c["question"] for c in new} == questions
    for q in questions:
        yes = sum(c["expected"] == "yes" for c in new if c["question"] == q)
        no = sum(c["expected"] == "no" for c in new if c["question"] == q)
        assert 2 <= yes < no, q
        counted_yes = sum(c["expected"] == "yes" for c in new if c["question"] == q and not c["hard"])
        counted_no = sum(c["expected"] == "no" for c in new if c["question"] == q and not c["hard"])
        assert counted_yes <= counted_no, q
    assert not [c for c in new if c["message"] in known_sentences()]
    assert len(new) == count


def test_check_gate_miss_judge_cases_form():
    """Should hold, in judge_cases_g.json, cases in judge_cases.json's form, of the data file's judge questions and
    expected yes or no, with ids apart from those of every other cases file and no message the data file answers.
    Its cases are messages the judge answered wrongly in a paid gate, one or a few per question, so the balance of yes
    and no that ADDED_CASES asks of a file written for new judge questions does not apply to it."""
    old = json.loads((HERE / "judge_cases.json").read_text(encoding="utf-8"))["cases"]
    new = json.loads((HERE / "judge_cases_g.json").read_text(encoding="utf-8"))["cases"]
    others = [c for f in ("judge_cases.json", *ADDED_CASES)
              for c in json.loads((HERE / f).read_text(encoding="utf-8"))["cases"]]
    assert new and all(set(c) == set(old[0]) for c in new)
    assert not {c["id"] for c in new} & {c["id"] for c in others} and len({c["id"] for c in new}) == len(new)
    assert {c["question"] for c in new} <= set(data()["judge_questions"])
    assert {c["expected"] for c in new} <= {"yes", "no"} and all(isinstance(c["hard"], bool) for c in new)
    assert not [c for c in new if c["message"] in known_sentences()]


def test_check_every_judge_question_has_cases():
    """Should have cases for every judge question of the data file, in judge_cases.json or an added cases file."""
    old = json.loads((HERE / "judge_cases.json").read_text(encoding="utf-8"))["cases"]
    added = set().union(*(questions for questions, _ in ADDED_CASES.values()))
    assert {c["question"] for c in old} | added == set(data()["judge_questions"])

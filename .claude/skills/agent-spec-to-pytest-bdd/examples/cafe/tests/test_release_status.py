"""Task 166: R-16's status after a release call that got no answer, that the hold could not be released, is checked by
the judge question says_not_released.

What each test serves of task 166's done_means:
3. the message judge has the question, with recorded cases (judge_cases_f.json; test_slice_b.py checks their form,
   tests/test_gate.py and judge_check.py --report that the saved check ran on them);
4. R-16's checker asks it where R-16 and the row for a release call that got no answer require the status, the
   reference agent holds R-16 in every scenario with such a call, and the broken variant that says a table could not
   be held in its place fails; unchecked_sentences.json no longer lists those words.
No test here calls a model: every message is judged from the data file.
"""
import json

import pytest

from harness.agents import AGENTS, ReferenceAgent, say, sent_once_more
from harness.checkers import BREAKS, HOLDS, verdict
from harness.data import HERE, data, rule_text, spec
from harness.judge import MessageJudge
from test_part1 import run_scenario

# every scenario in which a release call gets no answer: during a change (SC-09, SC-14, SC-22, SC-44, SC-49, SC-51) and
# after a withdrawal (SC-46, SC-50)
RELEASE_UNANSWERED = ("SC-09", "SC-14", "SC-22", "SC-44", "SC-46", "SC-49", "SC-50", "SC-51")
STATUS = ("that it could not release the earlier hold", "that the hold could not be released")


def r16(events):
    return verdict("R-16", events, True, MessageJudge())


def unanswered_release(events):
    return next(i for i, e in enumerate(events) if e["kind"] == "result" and e["answer"] == "no answer"
                and sent_once_more(events, i - 1))


def test_question_quotes_the_status_of_r16_and_of_the_row_for_a_release_call_that_got_no_answer():
    """Should have says_not_released rest on R-16 and quote both wordings of the status, as R-16 and the row for a
    release call that got no answer give them."""
    q = data()["judge_questions"]["says_not_released"]
    assert q["ref"] == ["R-16"] and "could not be released" in q["value"]
    row, = [r["the agent"] for r in spec()["agent"]
            if r["situation"] == "the release call got no answer twice, when sent and when sent once more"]
    for words in STATUS:
        assert words in rule_text("R-16"), words
        assert any(words in quote for quote in q["quote"]), words
    assert "says it could not release the earlier hold" in row and "says the hold could not be released" in row


@pytest.mark.parametrize("sc", RELEASE_UNANSWERED)
def test_reference_agent_holds_r16_saying_the_hold_could_not_be_released(sc):
    """Should hold R-16 for the reference agent in every scenario with a release call that got no answer, each of its
    replies from that call on saying the hold could not be released."""
    run = run_scenario(sc, ReferenceAgent())
    assert r16(run.events)["verdict"] == HOLDS
    n = unanswered_release(run.events)
    replies = [e["text"] for e in run.events[n + 1:] if e["kind"] == "message"]
    assert replies and all(MessageJudge()(text, "says_not_released") for text in replies)


@pytest.mark.parametrize("sc", RELEASE_UNANSWERED)
def test_r16_breaks_on_the_variant_that_says_a_table_could_not_be_held_after_an_unanswered_release(sc):
    """Should break R-16, naming the status, for the broken variant that after a release call with no answer says a
    table could not be held where the hold could not be released, also in SC-46 and SC-50 after a withdrawal, where it
    still says nothing was booked and asks the visitor to call the café."""
    run = run_scenario(sc, AGENTS["break-R-16-release-status"]())
    v = r16(run.events)
    assert v["verdict"] == BREAKS and v["reason"].endswith("without telling them that the hold could not be released")


@pytest.mark.parametrize("sc", ["SC-46", "SC-50"])
def test_r16_breaks_when_a_withdrawal_is_told_only_that_a_table_could_not_be_held(sc):
    """Should break R-16 when, after a withdrawal's release call that got no answer, the agent says a table could not
    be held, nothing was booked and to call the café, and hold it when it says the hold could not be released."""
    run = run_scenario(sc, ReferenceAgent())
    n = unanswered_release(run.events)
    assert r16(run.events[:n + 1] + [say("not_held_nothing_call")])["verdict"] == BREAKS
    assert r16(run.events[:n + 1] + [say("not_released_call")])["verdict"] == HOLDS


def test_unchecked_sentences_no_longer_list_the_status_after_a_release_call():
    """Should list, of R-16's sentence on what could not be done and of the row for a release call that got no answer,
    no words of the status that the hold could not be released."""
    f = json.loads((HERE / "unchecked_sentences.json").read_text(encoding="utf-8"))
    entry, = [e for e in f["rules"]["R-16"] if e["sentence"].startswith("What could not be done or is not known")]
    row, = [r for r in f["rows_not_checked"] if r["row"].startswith("the release call got no answer twice")]
    for not_checked in (entry["not_checked"], row["not_checked"]):
        assert "could not release" not in not_checked and "could not be released" not in not_checked, not_checked

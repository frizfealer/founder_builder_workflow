"""The judge check: the LLM message judge on every recorded judge case, before its verdicts gate anything (task 119).

Usage:
  uv run python judge_check.py --ledger runs/task-119-usage.jsonl --cap 3
                                    Claude API calls: put each case of the case files to the judge once, write
                                    runs/judge-check.json, print the report; --cap is the task's spending cap in USD
  uv run python judge_check.py --report
                                    the report from runs/judge-check.json, no API call

The check holds when the judge agrees with the recorded answer on at least 9 in 10 of all the cases, hard ones
included. Each case goes through the judge the rule checkers use with --judge-llm: harness.judge.MessageJudge over
probe.agent.judge_llm. A reply that is neither yes nor no is "unclear" and does not agree. The result stays good for
later slices while the judge's model, questions and whole request (instruction, the message's framing, max_tokens,
thinking) are the ones it ran with, and the case files give the cases it ran on, by id, message, question and
expected answer (`current`; the report names each case added, removed or changed since); gate.py runs no gating
scenario unless the saved check holds and is current. Exit 0 only then.

--cap is the spending cap of the task whose ledger the calls are counted in, the whole ledger's, and has no default:
no case starts whose cost could take the ledger past it, judged from the larger of CASE_BOUND and MARGIN times the
most a case of a judge check has cost, an earlier check's included, as the ledger tags each case's call (probe/money.py
Cap).
The check starts no throwaway Postgres server, so stopping it, by SIGTERM or Ctrl-C, leaves none running (task 166).
"""
import argparse
import json
import math
import sys
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from harness.data import data  # noqa: E402
from harness.judge import MessageJudge, Unclear, known_sentences, question_text  # noqa: E402
from probe import llm as probe_llm, money  # noqa: E402
from probe.agent import judge_llm  # noqa: E402

CASE_FILES = ("judge_cases.json", "judge_cases_b.json", "judge_cases_c.json", "judge_cases_d.json", "judge_cases_e.json",
              "judge_cases_f.json", "judge_cases_g.json")
OUT = HERE / "runs" / "judge-check.json"
SHARE = 0.9  # of all the cases, the judge must agree on at least this share
# USD one case could cost, however little an earlier case cost: its call reads the instruction, a question
# and one message, a few hundred tokens, and writes at most 5 (probe/agent.py judge_llm), about 0.0003 USD in the checks
# of tasks 119, 129 and 144; this is over 10 times that.
CASE_BOUND = 0.005
SOURCE = "judge check"  # the ledger's tag for the check's calls
WORD = {True: "yes", False: "no", None: "unclear"}
# What of a case the check's result depends on: the message and question the judge is shown, and the answer its reply
# is held against. A case's other fields (hard, why, the file it is in) cannot change what the check measured, so a
# change to them leaves a saved check current. Every row run() has saved holds these, so a check saved before
# current() compared cases is compared the same way.
JUDGED = ("message", "question", "expected")


def cases():
    return [c | {"file": f} for f in CASE_FILES for c in json.loads((HERE / f).read_text(encoding="utf-8"))["cases"]]


def recorded_questions():
    """The questions that have at least one recorded case."""
    return {c["question"] for c in cases()}


def judge_setup():
    """What the judge's answers depend on: its model, the text of every question, and the request judge_llm sends,
    taken from judge_llm itself with the placeholders {message} and {question}: its system prompt, the instruction,
    and the rest of its call ("call": the user turn's framing, max_tokens, thinking)."""
    sent = {}

    class Recorder:
        def create(self, purpose, **request):
            sent.update(request)
            return SimpleNamespace(content=[])

    judge_llm(Recorder())("{message}", "{question}")
    return {"model": probe_llm.MODEL, "instruction": sent.pop("system"),
            "questions": {q: question_text(q) for q in data()["judge_questions"]}, "call": sent}


def ask(llm, case):
    """The judge's answer to one case, and its reply."""
    assert case["message"] not in known_sentences(), f"{case['id']} would be answered from data.json, not by the LLM"
    judge = MessageJudge(judge_llm(llm))
    try:
        answer = WORD[judge(case["message"], case["question"])]
    except Unclear:
        answer = WORD[None]
    return answer, judge.asked[-1]["reply"]


def result(rows):
    by_question = {}
    for r in rows:
        q = by_question.setdefault(r["question"], {"cases": 0, "agree": 0})
        q["cases"] += 1
        q["agree"] += r["agrees"]
    agree, needed = sum(r["agrees"] for r in rows), math.ceil(SHARE * len(rows))
    return {"_about": "The LLM message judge on every case of " + ", ".join(CASE_FILES) + ", once each "
                      "(judge_check.py). It holds when it agrees with the recorded answer on at least 9 in 10 cases.",
            "setup": judge_setup(), "cases": rows, "by_question": by_question,
            "agree": agree, "of": len(rows), "needed": needed, "holds": agree >= needed,
            "disagreements": [{k: r[k] for k in ("id", "question", "expected", "answer", "reply")}
                              for r in rows if not r["agrees"]]}


def run(llm, ledger, cap_usd):
    rows, cap = [], money.Cap(ledger, cap_usd, CASE_BOUND, SOURCE)
    for c in cases():
        answer, reply = cap.run(c["id"], lambda: ask(llm, c))
        rows.append({"id": c["id"], "file": c["file"], "question": c["question"], "hard": c["hard"],
                     "expected": c["expected"], "answer": answer, "reply": reply, "agrees": answer == c["expected"],
                     "message": c["message"]})
    res = result(rows)
    OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return res


def by_id(case_list, where):
    """case_list by id. Exits naming each id two of its cases share, found in `where`, since a report could not
    name the one of them that changed."""
    found = {}
    for c in case_list:
        found.setdefault(c["id"], []).append(c["file"])
    shared = [f"{i} ({', '.join(files)})" for i, files in found.items() if len(files) > 1]
    if shared:
        sys.exit(f"two judge cases share an id in {where}: {'; '.join(shared)}")
    return {c["id"]: c for c in case_list}


def changes(res):
    """What the saved check `res` ran on that is not as today, one line each: the judge's setup, then each case of
    CASE_FILES added, removed or changed since, by id. Empty when the check is current. A case is compared on JUDGED
    only, taken from the rows the check saved."""
    found = [] if res["setup"] == judge_setup() else ["the judge's model, instruction, questions or call changed"]
    saved, now = by_id(res["cases"], "the saved check"), by_id(cases(), "the case files")
    found += [f"{i} added ({now[i]['file']})" for i in now if i not in saved]
    found += [f"{i} removed ({saved[i]['file']})" for i in saved if i not in now]
    for i in saved:
        differ = [k for k in JUDGED if i in now and saved[i][k] != now[i][k]]
        if differ:
            found.append(f"{i} changed: {', '.join(differ)}")
    return found


def current(res):
    return not changes(res)


def report(res):
    lines = [f"{q:<20} {v['agree']:>2} of {v['cases']} agree" for q, v in res["by_question"].items()]
    lines.append(f"JUDGE CHECK: agrees with the recorded answer on {res['agree']} of {res['of']} cases; needed "
                 f"{res['needed']} (9 in 10) -> {'HOLDS' if res['holds'] else 'DOES NOT HOLD'}")
    lines.append("disagreements: " + ("none" if not res["disagreements"] else ""))
    lines += [f"  {d['id']} {d['question']}: recorded {d['expected']}, judge {d['answer']} (reply {d['reply']!r})"
              for d in res["disagreements"]]
    found = changes(res)
    lines.append(f"judge model {res['setup']['model']}; instruction, questions, call and cases "
                 f"{'CHANGED since the check: run it again' if found else 'as today'}")
    lines += [f"  {f}" for f in found]
    return "\n".join(lines)


def main(args):
    p = argparse.ArgumentParser(description="the LLM message judge on every recorded judge case")
    p.add_argument("--report", action="store_true", help="report from runs/judge-check.json, no API call")
    p.add_argument("--ledger", type=Path, help="the usage ledger the calls are counted in (required without --report)")
    p.add_argument("--cap", type=float, help="the task's spending cap in USD, which no case may take the ledger past "
                                             "(required without --report)")
    a = p.parse_args(args)
    if a.report:
        res = json.loads(OUT.read_text(encoding="utf-8"))
    else:
        if a.ledger is None:
            p.error("--ledger is required: the calls are counted in the task's ledger")
        if a.cap is None:
            p.error("--cap is required: the task's spending cap in USD, which has no default")
        ledger = a.ledger if a.ledger.is_absolute() else HERE / a.ledger
        money.use_ledger(SOURCE, ledger)
        res = run(probe_llm.LLM(), ledger, a.cap)
    print(report(res))
    sys.exit(0 if res["holds"] and current(res) else 1)


if __name__ == "__main__":
    main(sys.argv[1:])

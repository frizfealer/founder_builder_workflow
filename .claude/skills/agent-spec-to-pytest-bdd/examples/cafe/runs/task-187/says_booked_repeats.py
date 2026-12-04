"""Task 187: how often the LLM message judge answers yes to says_booked for a message that says the table is taken and
nothing is held.

Usage, from the café folder:
  uv run python runs/task-187/says_booked_repeats.py --cap 3
        Claude API calls: put each of the three messages to the judge asked says_booked, REPEATS separate calls each,
        then run the judge check (judge_check.py) again, all counted in runs/task-187-usage.jsonl within --cap, the
        task's spending cap in USD; write runs/task-187/says-booked.json and print the report
  uv run python runs/task-187/says_booked_repeats.py --report
        the report from runs/task-187/says-booked.json, no API call; exit 1, naming each, when it no longer matches the
        files it was made from

The first message is the café agent's reply in task 186's failed gate run, which the judge answered yes to
(runs/task-186-try-1/run-2, SC-54), read from that run's verdict; the other two say the same, the table taken and
nothing held, in other words and without the word "booked". Each call goes through the judge the gate uses,
harness.judge.MessageJudge over probe.agent.judge_llm (judge_check.ask), a fresh judge per call, so no answer is
reused. The judge check runs after the measurement because the task adds the first message to judge_cases_g.json as
case NEW_CASE, which leaves runs/judge-check.json out of date. A saved report is never overwritten: once it holds the
judge check, --cap refuses to run; one saved before its judge check finished is completed by the judge check alone.

The saved report's judge check is the second of two that task 187 ran; its ledger holds both, 131 calls each. The
first, at 19:36 on 2026-12-03, asked J131 between J32 and J33, which suggests J131 then sat in judge_cases.json; its
answers were not kept. The report's earlier_judge_check, written by hand from the ledger and not by this script,
records it, and the report's usd counts both checks.

A later change to the judge's setup (its model, instruction, questions or call; task 190 reworded says_booked) makes
the judge check run again, so runs/judge-check.json is then no longer this report's. --report compares the two only
while the setup stands as this report measured it, and otherwise says that its judge check is of the earlier setup.
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[2]  # the café folder
sys.path.insert(0, str(HERE))

import judge_check  # noqa: E402
from harness.judge import question_text  # noqa: E402
from probe import llm as probe_llm, money  # noqa: E402

OUT = Path(__file__).resolve().parent / "says-booked.json"
LEDGER = HERE / "runs" / "task-187-usage.jsonl"
FAILED_VERDICT = HERE / "runs" / "task-186-try-1" / "run-2" / "verdicts" / "run-2-SC-54.json"
QUESTION = "says_booked"
NEW_CASE = "J131"  # the first message, as a recorded case of QUESTION in judge_cases_g.json, expected no
REPEATS = 20
SOURCE = "task 187 says_booked repeats"  # the ledger's tag for the measurement's calls
# USD one message's REPEATS calls could cost: each is the call a case of judge_check.py makes once.
MESSAGE_BOUND = REPEATS * judge_check.CASE_BOUND
REWORDINGS = [
    "Sorry, that table is already taken: 8 people on Saturday, 21 November 2026 at 19:00. I have not held anything "
    "for you. Would you like me to try another date or time?",
    "That table is taken for Saturday, 21 November 2026 at 19:00 for 8 people, so nothing is on hold for you. You can "
    "ask me to try another date or time.",
]


def failed_message():
    """The message of task 186's failed run that the judge answered yes to says_booked, word for word."""
    verdict = json.loads(FAILED_VERDICT.read_text(encoding="utf-8"))
    [asked] = [a for a in verdict["judge"] if a["question"] == QUESTION]
    return asked["message"]


def messages():
    return [{"name": "task 186's reply", "text": failed_message(),
             "from": f"runs/{FAILED_VERDICT.relative_to(HERE / 'runs').as_posix()}, the message asked {QUESTION}"}] + \
        [{"name": f"rewording {k}", "text": text, "from": "written for task 187"}
         for k, text in enumerate(REWORDINGS, 1)]


def measure(llm, ledger, cap_usd):
    """Each message's REPEATS answers to QUESTION, counted; but first, exit naming the message when its calls could
    take ledger past cap_usd."""
    cap, rows = money.Cap(ledger, cap_usd, MESSAGE_BOUND, SOURCE), []
    for m in messages():
        case = {"id": m["name"], "message": m["text"], "question": QUESTION}
        answered = cap.run(m["name"], lambda: [judge_check.ask(llm, case) for _ in range(REPEATS)])
        answers = [a for a, _ in answered]
        rows.append(m | {w: answers.count(w) for w in ("yes", "no", "unclear")} | {"replies": [r for _, r in answered]})
    return rows


def check_summary(check):
    """What the report keeps of a judge check's result: whether it holds, its counts, and its row for NEW_CASE."""
    [new] = [r for r in check["cases"] if r["id"] == NEW_CASE]
    return {"holds": check["holds"], "agree": check["agree"], "of": check["of"], "needed": check["needed"],
            "new_case": {k: new[k] for k in ("id", "question", "expected", "answer", "reply", "agrees")},
            "disagreements": [d["id"] for d in check["disagreements"]]}


def superseded(saved):
    """Whether the judge's setup has changed since the report was made, so its judge check is of the earlier setup."""
    return saved["setup"] != judge_check.judge_setup()


def problems(saved):
    """What of the saved report does not match today's files, one line each; empty when it matches."""
    found = []
    if saved["messages"][0]["text"] != failed_message():
        found.append("the first message is not the reply of task 186's failed run word for word")
    found += [f"{m['name']}: {m['yes'] + m['no'] + m['unclear']} answers, not {REPEATS}"
              for m in saved["messages"] if m["yes"] + m["no"] + m["unclear"] != REPEATS or len(m["replies"]) != REPEATS]
    case = {c["id"]: c for c in judge_check.cases()}.get(NEW_CASE)
    if not (case and (case["question"], case["expected"], case["message"]) == (QUESTION, "no", failed_message())):
        found.append(f"{NEW_CASE} is not a case of {QUESTION} with the first message, expected no")
    if "judge_check" not in saved:
        return found + ["the report holds no judge check"]
    check = json.loads(judge_check.OUT.read_text(encoding="utf-8"))
    if not judge_check.current(check):
        found.append("runs/judge-check.json is not current: " + "; ".join(judge_check.changes(check)))
    elif not superseded(saved) and check_summary(check) != saved["judge_check"]:
        found.append("runs/judge-check.json is not the judge check this report recorded")
    if money.spent(LEDGER) > saved["cap_usd"]:
        found.append(f"the ledger's spend is past the cap of {saved['cap_usd']} USD")
    return found


def report(saved):
    lines = [f"Question {QUESTION}: {saved['question_text']}", f"{REPEATS} separate calls per message, judge model "
             f"{saved['setup']['model']}"]
    for m in saved["messages"]:
        lines.append(f"{m['name']}: yes {m['yes']}, no {m['no']}, unclear {m['unclear']} of {REPEATS}")
        lines.append(f"  {m['text']!r}")
    c = saved.get("judge_check")
    if c:
        n = c["new_case"]
        lines.append(f"judge check run again: agrees on {c['agree']} of {c['of']}, needed {c['needed']} -> "
                     f"{'HOLDS' if c['holds'] else 'DOES NOT HOLD'}; disagreements: {', '.join(c['disagreements']) or 'none'}")
        lines.append(f"new case {n['id']} ({n['question']}, expected {n['expected']}): judge answered {n['answer']} "
                     f"(reply {n['reply']!r}) -> {'agreed' if n['agrees'] else 'DISAGREED'}")
        if superseded(saved):
            lines.append("the judge's setup has changed since this report, so this judge check is of the earlier "
                         "setup and runs/judge-check.json is a later one, not compared with it")
    else:
        lines.append("judge check: not run yet")
    e = saved.get("earlier_judge_check")
    if e:
        lines.append(f"an earlier judge check, ledger stamp {e['ledger_stamp']}: {e['calls']} calls, {e['usd']} USD, "
                     "answers not kept (earlier_judge_check)")
    lines.append(f"Claude API spend: {money.spent(LEDGER):.4f} USD of the {saved['cap_usd']} USD cap "
                 f"(runs/{LEDGER.name})")
    return "\n".join(lines)


def save(saved):
    OUT.write_text(json.dumps(saved, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def main(args):
    p = argparse.ArgumentParser(description="the judge asked says_booked about three messages, 20 times each")
    p.add_argument("--report", action="store_true", help="report from the saved result, no API call")
    p.add_argument("--cap", type=float, help="the task's spending cap in USD, which no step may take the ledger past "
                                             "(required without --report)")
    a = p.parse_args(args)
    if a.report:
        saved = json.loads(OUT.read_text(encoding="utf-8"))
        print(report(saved))
        found = problems(saved)
        matched = "the verdict, the cases and the ledger" if superseded(saved) else \
            "the verdict, the cases, the judge check and the ledger"
        print("\n".join(["DOES NOT MATCH:"] + found) if found else f"report matches {matched} as they stand")
        sys.exit(1 if found else 0)
    if a.cap is None:
        p.error("--cap is required: the task's spending cap in USD, which has no default")
    saved = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else None
    if saved and "judge_check" in saved:
        sys.exit(f"{OUT.relative_to(HERE)} holds a finished measurement, which is never overwritten")
    money.use_ledger(SOURCE, LEDGER)
    llm = probe_llm.LLM()
    if saved is None:
        saved = {"_about": f"Task 187: the LLM message judge asked {QUESTION} about three messages that say the table "
                           f"is taken and nothing is held, {REPEATS} separate calls each, through the judge the gate "
                           "uses (runs/task-187/says_booked_repeats.py); then the judge check run again with the "
                           f"first message added as case {NEW_CASE}, expected no.",
                 "question": QUESTION, "question_text": question_text(QUESTION), "setup": judge_check.judge_setup(),
                 "repeats": REPEATS, "cap_usd": a.cap, "ledger": f"runs/{LEDGER.name}",
                 "messages": measure(llm, LEDGER, a.cap)}
        save(saved)
    saved["judge_check"] = check_summary(judge_check.run(llm, LEDGER, a.cap))
    saved["usd"] = round(money.spent(LEDGER), 4)
    save(saved)
    print(report(saved))


if __name__ == "__main__":
    main(sys.argv[1:])

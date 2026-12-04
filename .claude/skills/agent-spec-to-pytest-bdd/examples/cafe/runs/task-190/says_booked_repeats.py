"""Task 190: the owner's new wording of the judge question says_booked, measured as task 187 measured the old one.

Usage, from the café folder:
  uv run python runs/task-190/says_booked_repeats.py --cap 1
        Claude API calls: put each message to the judge asked says_booked, REPEATS separate calls each, then, when
        every message got its expected answer in at least PASS of its calls, run the judge check (judge_check.py)
        again; all calls counted in runs/task-190-usage.jsonl within --cap, the task's spending cap in USD; write
        runs/task-190/says-booked.json and print the report
  uv run python runs/task-190/says_booked_repeats.py --report
        the report from runs/task-190/says-booked.json, no API call; exit 1, naming each, when the wording missed
        the pass mark, the judge check does not hold, a message's counts are not those of its replies or not
        backed by REPEATS calls of its own in the ledger, the ledger's spend is past TASK_CAP_USD, or the report
        no longer matches the files it was made from

The messages are task 187's three, read from its saved measurement (runs/task-187/says-booked.json), each expected
no, since each says the table is taken and nothing is held; and the recorded cases of says_booked J13 to J17, read
from judge_cases.json, each expected as recorded, so a wording that stops the yes to task 187's messages is shown
not to turn the yes cases to no. Each call goes through the judge the gate uses, harness.judge.MessageJudge over
probe.agent.judge_llm (judge_check.ask), a fresh judge per call, so no answer is reused. The judge check runs after
the measurement because the new wording leaves runs/judge-check.json out of date; it does not run when a message
missed the pass mark, since then the task stops with the numbers and the owner chooses again. A saved report is
never overwritten: once it holds the judge check, --cap refuses to run; one saved without its judge check is
completed by the judge check alone.
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[2]  # the café folder
sys.path.insert(0, str(HERE))

import judge_check  # noqa: E402
from harness.judge import first_word, question_text  # noqa: E402
from probe import llm as probe_llm, money  # noqa: E402

OUT = Path(__file__).resolve().parent / "says-booked.json"
LEDGER = HERE / "runs" / "task-190-usage.jsonl"
TASK_187 = HERE / "runs" / "task-187" / "says-booked.json"
QUESTION = "says_booked"
CASES = ("J13", "J14", "J15", "J16", "J17")  # the recorded cases of QUESTION before task 187 added J131
WATCHED_CASE = "J131"  # task 187's first message as a recorded case, expected no, which the old wording got wrong
REPEATS = 20
PASS = 19  # of REPEATS calls, each message's expected answer in at least this many (task 190's done_means, line 3)
SOURCE = "task 190 says_booked repeats"  # the ledger's tag for the measurement's calls
TASK_CAP_USD = 1.0  # the most the whole task may spend on Claude API calls (task 190's done_means, line 5)
# USD one message's REPEATS calls could cost: each is the call a case of judge_check.py makes once.
MESSAGE_BOUND = REPEATS * judge_check.CASE_BOUND


def messages():
    """Each message measured: its name, text, the answer it should get, and where it comes from."""
    earlier = json.loads(TASK_187.read_text(encoding="utf-8"))["messages"]
    recorded = {c["id"]: c for c in judge_check.cases()}
    assert all(recorded[i]["question"] == QUESTION for i in CASES), f"{CASES} are not all cases of {QUESTION}"
    return [{"name": m["name"], "text": m["text"], "expected": "no", "from": f"runs/task-187/says-booked.json, {m['name']}"}
            for m in earlier] + \
        [{"name": i, "text": recorded[i]["message"], "expected": recorded[i]["expected"], "from": recorded[i]["file"]}
         for i in CASES]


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


def answer(reply):
    """The answer a reply counts as, read as the judge reads it (harness.judge.MessageJudge, judge_check.ask): yes or
    no by its first word, else unclear."""
    return {"yes": "yes", "no": "no"}.get(first_word(reply), "unclear")


def ledger_problems(saved):
    """Where the ledger does not back the saved counts, one line each: each message's calls, tagged by money.Cap
    `<SOURCE>, <message's name>, <when>`, are REPEATS, and the measurement made no other call."""
    tags = [c["source"] or "" for c in money.calls(LEDGER)]
    tags = [t for t in tags if t.startswith(f"{SOURCE}, ")]
    found = [f"{m['name']}: {n} calls in the ledger, not {REPEATS}" for m in saved["messages"]
             if (n := sum(t.startswith(f"{SOURCE}, {m['name']}, ") for t in tags)) != REPEATS]
    if len(tags) != REPEATS * len(saved["messages"]):
        found.append(f"the ledger holds {len(tags)} calls tagged {SOURCE!r}, not {REPEATS * len(saved['messages'])}")
    return found


def missed(saved):
    """The messages that got their expected answer in fewer than PASS of their calls, one line each."""
    return [f"{m['name']}: expected {m['expected']} in {m[m['expected']]} of {REPEATS}, under {PASS}"
            for m in saved["messages"] if m[m["expected"]] < PASS]


def check_summary(check):
    """What the report keeps of a judge check's result: whether it holds, its counts, and its row for WATCHED_CASE."""
    [watched] = [r for r in check["cases"] if r["id"] == WATCHED_CASE]
    return {"holds": check["holds"], "agree": check["agree"], "of": check["of"], "needed": check["needed"],
            "watched_case": {k: watched[k] for k in ("id", "question", "expected", "answer", "reply", "agrees")},
            "disagreements": [d["id"] for d in check["disagreements"]]}


def problems(saved):
    """Why the saved report does not show task 190's done_means as the files stand, one line each; empty when it
    does."""
    found = []
    if saved["setup"] != judge_check.judge_setup():
        found.append("the judge's model, instruction, questions or call changed since the measurement")
    now = messages()
    if [(m["name"], m["text"], m["expected"]) for m in saved["messages"]] != \
            [(m["name"], m["text"], m["expected"]) for m in now]:
        found.append("the messages measured are not task 187's three and the cases " + ", ".join(CASES) + " as today")
    found += [f"{m['name']}: {m['yes'] + m['no'] + m['unclear']} answers, not {REPEATS}"
              for m in saved["messages"] if m["yes"] + m["no"] + m["unclear"] != REPEATS or len(m["replies"]) != REPEATS]
    for m in saved["messages"]:
        counted = {w: m[w] for w in ("yes", "no", "unclear")}
        read = {w: [answer(r) for r in m["replies"]].count(w) for w in counted}
        if counted != read:
            found.append(f"{m['name']}: counts {counted}, but its replies read {read}")
    found += ledger_problems(saved)
    found += missed(saved)
    if "judge_check" not in saved:
        found.append("the report holds no judge check")
    else:
        check = json.loads(judge_check.OUT.read_text(encoding="utf-8"))
        if not judge_check.current(check):
            found.append("runs/judge-check.json is not current: " + "; ".join(judge_check.changes(check)))
        elif check_summary(check) != saved["judge_check"]:
            found.append("runs/judge-check.json is not the judge check this report recorded")
        elif not check["holds"]:
            found.append("the judge check does not hold")
    if money.spent(LEDGER) > TASK_CAP_USD:
        found.append(f"the ledger's spend, {money.spent(LEDGER):.4f} USD, is past the task's cap of {TASK_CAP_USD} USD")
    return found


def report(saved):
    lines = [f"Question {QUESTION}: {saved['question_text']}",
             f"{REPEATS} separate calls per message, judge model {saved['setup']['model']}; pass mark: the expected "
             f"answer in at least {PASS} of {REPEATS}"]
    for m in saved["messages"]:
        lines.append(f"{m['name']} (expected {m['expected']}): yes {m['yes']}, no {m['no']}, unclear {m['unclear']} "
                     f"of {REPEATS} -> {'passes' if m[m['expected']] >= PASS else 'MISSES'}")
        lines.append(f"  {m['text']!r}")
    c = saved.get("judge_check")
    if c:
        w = c["watched_case"]
        lines.append(f"judge check run again: agrees on {c['agree']} of {c['of']}, needed {c['needed']} -> "
                     f"{'HOLDS' if c['holds'] else 'DOES NOT HOLD'}; disagreements: {', '.join(c['disagreements']) or 'none'}")
        lines.append(f"{w['id']} ({w['question']}, expected {w['expected']}): judge answered {w['answer']} "
                     f"(reply {w['reply']!r}) -> {'agreed' if w['agrees'] else 'DISAGREED'}")
    else:
        lines.append("judge check: not run" + (", since a message missed the pass mark" if missed(saved) else " yet"))
    lines.append(f"Claude API spend: {money.spent(LEDGER):.4f} USD of the {saved['cap_usd']} USD cap "
                 f"(runs/{LEDGER.name})")
    return "\n".join(lines)


def save(saved):
    OUT.write_text(json.dumps(saved, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def main(args):
    p = argparse.ArgumentParser(description="the judge asked says_booked in its new wording about eight messages, "
                                            "20 times each, then the judge check")
    p.add_argument("--report", action="store_true", help="report from the saved result, no API call")
    p.add_argument("--cap", type=float, help="the task's spending cap in USD, which no step may take the ledger past "
                                             "(required without --report)")
    a = p.parse_args(args)
    if a.report:
        saved = json.loads(OUT.read_text(encoding="utf-8"))
        print(report(saved))
        found = problems(saved)
        print("\n".join(["DOES NOT HOLD:"] + found) if found else "report holds and matches the question, the "
                                                                  "messages, the judge check and the ledger as they stand")
        sys.exit(1 if found else 0)
    if a.cap is None:
        p.error("--cap is required: the task's spending cap in USD, which has no default")
    saved = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else None
    if saved and "judge_check" in saved:
        sys.exit(f"{OUT.relative_to(HERE)} holds a finished measurement, which is never overwritten")
    money.use_ledger(SOURCE, LEDGER)
    llm = probe_llm.LLM()
    if saved is None:
        saved = {"_about": f"Task 190: the LLM message judge asked {QUESTION} in the owner's wording of 2026-12-03 "
                           f"about task 187's three messages and the recorded cases {', '.join(CASES)}, {REPEATS} "
                           "separate calls each, through the judge the gate uses "
                           "(runs/task-190/says_booked_repeats.py); then the judge check run again.",
                 "question": QUESTION, "question_text": question_text(QUESTION), "setup": judge_check.judge_setup(),
                 "repeats": REPEATS, "pass": PASS, "cap_usd": a.cap, "ledger": f"runs/{LEDGER.name}",
                 "messages": measure(llm, LEDGER, a.cap)}
        saved["usd"] = round(money.spent(LEDGER), 4)
        save(saved)
    if missed(saved):
        print(report(saved))
        sys.exit("a message missed the pass mark: the judge check is not run, and the wording goes back to the owner")
    saved["judge_check"] = check_summary(judge_check.run(llm, LEDGER, a.cap))
    saved["usd"] = round(money.spent(LEDGER), 4)
    save(saved)
    print(report(saved))


if __name__ == "__main__":
    main(sys.argv[1:])

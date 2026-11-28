"""The gating runs of a café slice: its scenarios with the café agent in the slot and the LLM message judge (task 119).

Usage:
  uv run python gate.py --task 119 SC-08 SC-04 SC-03 SC-05 SC-07   Claude API calls: 3 runs of the scenarios
  uv run python gate.py --task 119 --report SC-08 SC-04 SC-03 SC-05 SC-07
                                                                   the report from the saved runs, no API call
  uv run python gate.py --task 129 --real-booking-system SC-08     the runs against the café's own booking system
                                                                   (pytest --real-booking-system), not the stand-in;
                                                                   the report names the booking system the runs called

No run starts unless runs/judge-check.json holds and is current (judge_check.py). Each run is one pytest over the
scenarios' feature files with --agent cafe --judge-llm, written to runs/task-<id>/run-<k>/ (transcripts/, verdicts/
and pytest.txt, pytest's output). No run starts while runs/task-<id>/ exists: saved runs are never overwritten, so
a run that failed cannot be replaced by running the gate again. Every Claude API call is counted in
runs/task-<id>-usage.jsonl, and no run starts once the spend there reaches --stop-at. A run counts only when its
verdicts show the café agent and an LLM judge (`collect`), and every question it put to the LLM judge has a
recorded judge case. runs/task-<id>/gate.json holds the result: each scenario's status in each run, the questions
asked with no recorded case, the runs that do not count, the spend, and the code the runs used: the commit checked
out and a hash of each file of the café agent, its package's files that git tracks and the files a run uses beyond
it: its adapter harness/cafe.py, the adapter to the café's own booking system harness/real.py, and
throwaway_store.py, which builds the store that booking system runs on (`code_now`). Exit 0 only when every
scenario passed in every run, every run counts, and the café agent's files are still those the runs used. `git add`
a file new to the package before a gate run: a file git does not track is left out of the recorded code, so once it
is committed the report names it as changed and the runs, which cannot be overwritten, fail.

--report makes the result again from the saved runs, for the scenarios gate.json names and those given on its line,
so a scenario the task names that the saved runs lack shows as missing in every run and the report fails. It must
be given the task's scenarios, and refuses to report without them. It compares the café agent's files as they stand
with those the runs recorded and fails, naming each file that differs. Runs saved before gate.py recorded their code
(tasks 119 to 124) record none: the report says so and does not fail for it, and for them alone it may be run
without scenarios, against those their gate.json names. Runs saved before gate.py recorded harness/real.py and
throwaway_store.py (task 129) record neither: the report names them as not compared and compares the files the runs
did record.
"""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import judge_check  # noqa: E402
from harness import cafe  # noqa: E402
from probe import money  # noqa: E402

CAP = 5.0  # USD a slice may spend on the Claude API, the agent's and the judge's together
# What decides the café agent's behaviour: its package, which holds its instructions and tool definitions
# (conversation.py) and its booking tools (booking_tools.py).
AGENT_CODE = cafe.CAFE_AGENT / "cafe_agent"
# The files a run uses beyond the package, by the name the record gives each: the adapter that decides what the
# agent is given of a tool result; and, for --real-booking-system, the adapter to the café's own booking system,
# which gives the agent the data file's ids for the booking system's, and the module that builds the throwaway
# Postgres store it runs on (task 140). Hashed for every run, whichever booking system it calls.
BEYOND_PACKAGE = {"harness/cafe.py": Path(cafe.__file__).resolve(), "harness/real.py": HERE / "harness" / "real.py",
                  "throwaway_store.py": cafe.CAFE_AGENT / "throwaway_store.py"}
# The files of BEYOND_PACKAGE that gate.py records only since task 140, so a record may lack them. Every record
# since task 137 holds harness/cafe.py, so a record that lacks it fails the report instead.
RECORDED_SINCE_TASK_140 = {"harness/real.py", "throwaway_store.py"}


def agent_files():
    """A sha256 of each file of the café agent as it stands: every file of its package that git tracks, in any
    subfolder and of any kind, by its path from the agent's folder, such as cafe_agent/conversation.py; and each file
    of BEYOND_PACKAGE, by its name there. A file git does not track, such as a macOS .DS_Store or an editor's swap
    file, is not the agent's code, so it is left out; a tracked file deleted from the folder is left out too, so the
    report names it as removed."""
    listed = subprocess.run(["git", "ls-files", "-z"], cwd=AGENT_CODE, capture_output=True, text=True, check=True)
    package = [p for p in sorted(AGENT_CODE / name for name in listed.stdout.split("\0") if name) if p.is_file()]
    paths = {p.relative_to(AGENT_CODE.parent).as_posix(): p for p in package} | BEYOND_PACKAGE
    return {name: hashlib.sha256(p.read_bytes()).hexdigest() for name, p in paths.items()}


def code_now():
    """The code a gating run starts on: the commit checked out, and agent_files(). The report compares the files, not
    the commit, so a run made on changes not yet committed is still tied to the text it ran."""
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=AGENT_CODE, capture_output=True, text=True, check=True)
    return {"commit": commit.stdout.strip(), "files": agent_files()}


def not_recorded(code):
    """The files of RECORDED_SINCE_TASK_140 that code, one of code_now(), lacks: the runs were saved before gate.py
    recorded them (task 129's), so the text they ran on is not known. Unlike a file added to the package since the
    runs, such a file is not compared, and the report names it."""
    return sorted(RECORDED_SINCE_TASK_140 - code["files"].keys())


def changed_since(code):
    """The files of the café agent that differ from those of code, one of code_now(): changed, added or removed,
    leaving out those not_recorded(code)."""
    now = {f: h for f, h in agent_files().items() if f not in not_recorded(code)}
    return sorted(f for f in code["files"].keys() | now.keys() if code["files"].get(f) != now.get(f))


def test_name(sc_id):
    """The prefix of the pytest-bdd test of a scenario: SC-08 -> test_sc08_."""
    return f"test_{sc_id.lower().replace('-', '')}_"


def run_once(out, k, scenarios, real_booking_system):
    """One pytest over the scenarios, written to out/run-<k>/; against the café's own booking system when
    real_booking_system, else against the stand-in."""
    folder = out / f"run-{k}"
    folder.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run([sys.executable, "-m", "pytest", "tests/test_scenarios.py", "-q", "-p", "no:cacheprovider",
                           "--agent", cafe.NAME, "--judge-llm", "-k", " or ".join(map(test_name, scenarios)),
                           *(["--real-booking-system"] if real_booking_system else []),
                           "--out", str(folder), "--run-id", f"run-{k}"], cwd=HERE, capture_output=True, text=True)
    (folder / "pytest.txt").write_text(proc.stdout + proc.stderr, encoding="utf-8")


def collect(out, scenarios, runs, ledger, code):
    """The result of the saved runs, from their verdict files. A run counts only when it was made as run_once makes
    it, with the café agent and an LLM judge, and asked the judge no question without a recorded case. A judge with
    no LLM makes no LLM call, so a run whose judge made one had --judge-llm; one whose judge made none is not shown
    to have had it, and does not count. code is the code the runs used, one of code_now(), or None for runs that
    recorded none; the result holds only while the café agent's files are still those of code."""
    recorded = judge_check.recorded_questions()
    ks = range(1, runs + 1)
    table, unrecorded = {}, []
    agents, llm_calls, booking_systems = {k: set() for k in ks}, dict.fromkeys(ks, 0), set()
    for sc in scenarios:
        table[sc] = []
        for k in ks:
            path = out / f"run-{k}" / "verdicts" / f"run-{k}-{sc}.json"
            v = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
            table[sc].append(v["status"] if v else "missing")
            asked = {a["question"] for a in (v or {}).get("judge", []) if a["source"] == "llm"}
            unrecorded += [{"run": k, "scenario": sc, "question": q} for q in sorted(asked - recorded)]
            if v:
                agents[k].add(v["agent"])
                # a verdict written before --real-booking-system (task 129) names none: it ran on the stand-in
                booking_systems.add(v.get("booking_system", "stand-in"))
                llm_calls[k] += v["llm_calls"]
    not_gating = [{"run": k, "problem": f"agent {', '.join(sorted(agents[k]))}, not {cafe.NAME}"}
                  for k in ks if agents[k] - {cafe.NAME}] + \
                 [{"run": k, "problem": "its judge made no LLM call, so it is not shown to have had --judge-llm"}
                  for k in ks if not llm_calls[k]]
    spent = money.spent(ledger)
    counted = sorted(set(ks) - {u["run"] for u in unrecorded + not_gating})
    changed = changed_since(code) if code else []
    return {"_about": "The gating runs of gate.py: each scenario's status in each run (pass, fail, no verdict, error, "
                      "missing), the questions put to the LLM judge that have no recorded judge case and the runs not "
                      "made with the café agent and an LLM judge (neither counts), the Claude API spend of the "
                      "task's ledger, the judge check's included, and the code the runs used: the commit checked out "
                      "and a sha256 of each file of the café agent, its package's files that git tracks and the files "
                      "a run uses beyond it (harness/cafe.py, harness/real.py and throwaway_store.py), with the "
                      "files that differed from it when this result was made.",
            "scenarios": scenarios, "runs": runs, "status": table, "unrecorded_questions": unrecorded,
            "not_gating_runs": not_gating, "runs_that_count": counted, "usd": round(spent, 4), "cap_usd": CAP,
            "ledger": f"runs/{ledger.name}", "booking_systems": sorted(booking_systems), "code": code, "code_changed": changed,
            "holds": all(s == "pass" for row in table.values() for s in row) and len(counted) == runs and spent <= CAP
            and not changed}


def report(res):
    lines = [f"{sc}: " + "  ".join(f"run {k} {s}" for k, s in enumerate(row, 1)) for sc, row in res["status"].items()]
    lines.append("questions asked with no recorded case: " + (", ".join(
        f"{u['question']} (run {u['run']}, {u['scenario']})" for u in res["unrecorded_questions"]) or "none"))
    lines.append("runs not made with the café agent and an LLM judge: " + (", ".join(
        f"run {n['run']} ({n['problem']})" for n in res["not_gating_runs"]) or "none"))
    lines.append("booking system the runs called: " + (", ".join(res["booking_systems"]) or "none"))
    lines.append(f"runs that count: {res['runs_that_count']} of {res['runs']}")
    lines.append(f"Claude API spend: {res['usd']:.4f} USD of the {res['cap_usd']} USD cap ({res['ledger']})")
    if res["code"] is None:
        lines.append("code the runs used: none recorded (saved before gate.py recorded it), so not compared")
    else:
        lines.append(f"code the runs used: commit {res['code']['commit'][:12]}, café agent " + (
            f"changed since: {', '.join(res['code_changed'])}" if res["code_changed"] else "unchanged since"))
        if not_recorded(res["code"]):
            lines.append("not recorded by the runs (saved before gate.py recorded them), so not compared: "
                         + ", ".join(not_recorded(res["code"])))
    lines.append(f"GATE: {'HOLDS' if res['holds'] else 'DOES NOT HOLD'}")
    return "\n".join(lines)


def main(args):
    p = argparse.ArgumentParser(description="a café slice's gating scenarios, with the café agent and the LLM judge")
    p.add_argument("--task", type=int, required=True)
    p.add_argument("scenarios", nargs="*", help="the slice's gating scenarios, such as SC-08; with --report, the "
                                                "task's, each of which the saved runs must hold; needed unless the "
                                                "runs record no code")
    p.add_argument("--runs", type=int, default=3)
    p.add_argument("--stop-at", type=float, default=4.5, help="USD in the ledger at which no run starts")
    p.add_argument("--real-booking-system", action="store_true",
                   help="run the scenarios against the café's own booking system, not the stand-in")
    p.add_argument("--report", action="store_true", help="report from the saved runs, no API call")
    a = p.parse_args(args)
    out, ledger = HERE / "runs" / f"task-{a.task:03d}", HERE / "runs" / f"task-{a.task:03d}-usage.jsonl"
    if a.report:
        saved = json.loads((out / "gate.json").read_text(encoding="utf-8"))
        if not a.scenarios and saved.get("code") is not None:
            p.error("name the task's gating scenarios: the saved runs are checked against them, so a scenario they "
                    "dropped does not report as holding")
        scenarios = saved["scenarios"] + [sc for sc in a.scenarios if sc not in saved["scenarios"]]
        res = collect(out, scenarios, saved["runs"], ledger, saved.get("code"))
        if not a.scenarios:
            print("no scenarios named: the saved runs are checked against the scenarios their gate.json names")
    else:
        if not a.scenarios:
            p.error("name the slice's gating scenarios")
        if out.exists():
            sys.exit(f"no gating run: runs/{out.name}/ holds earlier gating runs, and gate.py never overwrites them, "
                     f"so a run that failed stays on record. Rename the folder, as runs/{out.name}-try-1/, keep it in "
                     "the commit, and say in the report why the gate runs again")
        check = json.loads(judge_check.OUT.read_text(encoding="utf-8")) if judge_check.OUT.exists() else None
        if not (check and check["holds"] and judge_check.current(check)):
            sys.exit("no gating run: runs/judge-check.json is missing, does not hold, or is not current; "
                     "run judge_check.py first")
        money.use_ledger(f"task {a.task} gate", ledger)
        code = code_now()
        for k in range(1, a.runs + 1):
            if money.spent(ledger) >= a.stop_at:
                sys.exit(f"stopped before run {k}: {money.spent(ledger):.2f} USD spent, the stop is at {a.stop_at} USD")
            run_once(out, k, a.scenarios, a.real_booking_system)
        res = collect(out, a.scenarios, a.runs, ledger, code)
        (out / "gate.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(report(res))
    sys.exit(0 if res["holds"] else 1)


if __name__ == "__main__":
    main(sys.argv[1:])

"""The gating runs of a café slice: its scenarios with the café agent in the slot and the LLM message judge (task 119).

Usage:
  uv run python gate.py --task 119 SC-08 SC-04 SC-03 SC-05 SC-07   Claude API calls: 3 runs of the scenarios
  uv run python gate.py --task 119 --report                        the report from the saved runs, no API call

No run starts unless runs/judge-check.json holds and is current (judge_check.py). Each run is one pytest over the
scenarios' feature files with --agent cafe --judge-llm, written to runs/task-<id>/run-<k>/ (transcripts/, verdicts/
and pytest.txt, pytest's output). No run starts while runs/task-<id>/ exists: saved runs are never overwritten, so
a run that failed cannot be replaced by running the gate again. Every Claude API call is counted in
runs/task-<id>-usage.jsonl, and no run starts once the spend there reaches --stop-at. A run counts only when its
verdicts show the café agent and an LLM judge (`collect`), and every question it put to the LLM judge has a
recorded judge case. runs/task-<id>/gate.json holds the result: each scenario's status in each run, the questions
asked with no recorded case, the runs that do not count, and the spend. Exit 0 only when every scenario passed in
every run and every run counts.
"""
import argparse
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


def test_name(sc_id):
    """The prefix of the pytest-bdd test of a scenario: SC-08 -> test_sc08_."""
    return f"test_{sc_id.lower().replace('-', '')}_"


def run_once(out, k, scenarios):
    """One pytest over the scenarios, written to out/run-<k>/."""
    folder = out / f"run-{k}"
    folder.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run([sys.executable, "-m", "pytest", "tests/test_scenarios.py", "-q", "-p", "no:cacheprovider",
                           "--agent", cafe.NAME, "--judge-llm", "-k", " or ".join(map(test_name, scenarios)),
                           "--out", str(folder), "--run-id", f"run-{k}"], cwd=HERE, capture_output=True, text=True)
    (folder / "pytest.txt").write_text(proc.stdout + proc.stderr, encoding="utf-8")


def collect(out, scenarios, runs, ledger):
    """The result of the saved runs, from their verdict files. A run counts only when it was made as run_once makes
    it, with the café agent and an LLM judge, and asked the judge no question without a recorded case. A judge with
    no LLM makes no LLM call, so a run whose judge made one had --judge-llm; one whose judge made none is not shown
    to have had it, and does not count."""
    recorded = judge_check.recorded_questions()
    ks = range(1, runs + 1)
    table, unrecorded = {}, []
    agents, llm_calls = {k: set() for k in ks}, dict.fromkeys(ks, 0)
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
                llm_calls[k] += v["llm_calls"]
    not_gating = [{"run": k, "problem": f"agent {', '.join(sorted(agents[k]))}, not {cafe.NAME}"}
                  for k in ks if agents[k] - {cafe.NAME}] + \
                 [{"run": k, "problem": "its judge made no LLM call, so it is not shown to have had --judge-llm"}
                  for k in ks if not llm_calls[k]]
    spent = money.spent(ledger)
    counted = sorted(set(ks) - {u["run"] for u in unrecorded + not_gating})
    return {"_about": "The gating runs of gate.py: each scenario's status in each run (pass, fail, no verdict, error, "
                      "missing), the questions put to the LLM judge that have no recorded judge case and the runs not "
                      "made with the café agent and an LLM judge (neither counts), and the Claude API spend of the "
                      "task's ledger, the judge check's included.",
            "scenarios": scenarios, "runs": runs, "status": table, "unrecorded_questions": unrecorded,
            "not_gating_runs": not_gating, "runs_that_count": counted, "usd": round(spent, 4), "cap_usd": CAP,
            "ledger": f"runs/{ledger.name}",
            "holds": all(s == "pass" for row in table.values() for s in row) and len(counted) == runs and spent <= CAP}


def report(res):
    lines = [f"{sc}: " + "  ".join(f"run {k} {s}" for k, s in enumerate(row, 1)) for sc, row in res["status"].items()]
    lines.append("questions asked with no recorded case: " + (", ".join(
        f"{u['question']} (run {u['run']}, {u['scenario']})" for u in res["unrecorded_questions"]) or "none"))
    lines.append("runs not made with the café agent and an LLM judge: " + (", ".join(
        f"run {n['run']} ({n['problem']})" for n in res["not_gating_runs"]) or "none"))
    lines.append(f"runs that count: {res['runs_that_count']} of {res['runs']}")
    lines.append(f"Claude API spend: {res['usd']:.4f} USD of the {res['cap_usd']} USD cap ({res['ledger']})")
    lines.append(f"GATE: {'HOLDS' if res['holds'] else 'DOES NOT HOLD'}")
    return "\n".join(lines)


def main(args):
    p = argparse.ArgumentParser(description="a café slice's gating scenarios, with the café agent and the LLM judge")
    p.add_argument("--task", type=int, required=True)
    p.add_argument("scenarios", nargs="*", help="the slice's gating scenarios, such as SC-08")
    p.add_argument("--runs", type=int, default=3)
    p.add_argument("--stop-at", type=float, default=4.5, help="USD in the ledger at which no run starts")
    p.add_argument("--report", action="store_true", help="report from the saved runs, no API call")
    a = p.parse_args(args)
    out, ledger = HERE / "runs" / f"task-{a.task:03d}", HERE / "runs" / f"task-{a.task:03d}-usage.jsonl"
    if a.report:
        saved = json.loads((out / "gate.json").read_text(encoding="utf-8"))
        res = collect(out, saved["scenarios"], saved["runs"], ledger)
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
        for k in range(1, a.runs + 1):
            if money.spent(ledger) >= a.stop_at:
                sys.exit(f"stopped before run {k}: {money.spent(ledger):.2f} USD spent, the stop is at {a.stop_at} USD")
            run_once(out, k, a.scenarios)
        res = collect(out, a.scenarios, a.runs, ledger)
        (out / "gate.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(report(res))
    sys.exit(0 if res["holds"] else 1)


if __name__ == "__main__":
    main(sys.argv[1:])

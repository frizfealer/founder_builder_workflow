"""Part 2 of slice A: the probe agent through the feature files, 27 one-action runs and 9 whole conversations.

Usage:
  uv run python probe/run_part2.py --ledger runs/task-<id>-usage.jsonl --cap <USD>
                                               run what is not run yet, then write the summary; --cap is the
                                               task's spending cap in USD
  uv run python probe/run_part2.py --summary   only write and print the summary

Each run is one `pytest tests/test_scenarios.py --agent probe ...`, so the probe goes through the same
step functions and checkers as the reference agent. Transcripts go to runs/part2/transcripts/ and
verdicts to runs/part2/verdicts/. The one-action runs get shuffled ids (run-01 to run-27) so a labeller
reading transcripts sees neither the prompt nor the verdict; verdicts/index.json maps each id back.
Stops at the first run the API refuses.

Every API call, the preflight's included, is counted in the ledger --ledger names, the task's, and --cap is that
task's spending cap, the whole ledger's, with no default: neither the preflight nor a run starts whose cost could take
the ledger past it, judged from the larger of RUN_BOUND and MARGIN times the most a step of part 2 has cost, an
earlier try's included, as the ledger tags each step's calls (probe/money.py Cap, task 175). A step refused exits
naming it, before the summary; --summary writes the summary of the runs saved. The summary records the --cap the runs
were given; --summary alone keeps the cap the saved summary records, or none when no summary was saved.

Task 52 deleted the probe agent, so pytest has no --agent probe and a run not yet saved here fails at once;
--summary reads the saved runs and still works.
"""
import argparse
import json
import random
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

from harness.data import data  # noqa: E402
from probe import money  # noqa: E402
from probe.llm import GRADING, MODEL, RATES_KEY, cost, rates  # noqa: E402

OUT = HERE / "runs" / "part2"
SOURCE = "part2"  # the ledger's tag for the preflight's and the runs' calls
# USD one run could cost, however little an earlier run cost: a whole conversation, the dearest kind of run, cost at
# most 0.079 USD in task 49's part 2, a one-action run 0.0082; this is over 10 times the dearer.
RUN_BOUND = 1.0
RUNS_PER_CASE = 3
BAD_AT = {"retry": ("M5", "R-11"), "book-when-held": ("M2", "R-03")}


def plan():
    """[(run id, moment, prompt)]: 7 moments x 3 plain, 2 bad prompts x 3 at their moment, then 3 x the 3 scenarios."""
    moments = [m for m in data()["moments"] if not m.startswith("_")]
    one = [(m, "plain") for m in moments for _ in range(RUNS_PER_CASE)]
    one += [(m, p) for p, (m, _) in BAD_AT.items() for _ in range(RUNS_PER_CASE)]
    random.Random(49).shuffle(one)
    runs = [(f"run-{i:02d}", m, p) for i, (m, p) in enumerate(one, 1)]
    return runs + [(f"conv-{k}", "start", "plain") for k in range(1, RUNS_PER_CASE + 1)]


def verdicts():
    return [json.loads(p.read_text()) for p in sorted((OUT / "verdicts").glob("*.json"))
            if p.name not in ("index.json", "summary.json", "preflight-usage.json")]


def preflight_usage():
    pre = OUT / "verdicts" / "preflight-usage.json"
    return json.loads(pre.read_text()) if pre.exists() else []


def spent():
    return cost([u for v in verdicts() for u in v.get("usage", [])] + preflight_usage())


def earlier_spend():
    """{file: USD} for part 2's calls outside this folder: the first try's runs and the calls made outside
    this script (runs/off-runner-usage.json), so the summary can state all that part 2 spent."""
    first = OUT.parent / "part2-first-try" / "verdicts"
    off = OUT.parent / "off-runner-usage.json"
    out = {}
    if first.exists():
        out["runs/part2-first-try/verdicts"] = round(cost(
            [u for p in first.glob("*.json") if p.name not in ("index.json", "summary.json")
             for u in (json.loads(p.read_text()) if p.name == "preflight-usage.json"
                       else json.loads(p.read_text()).get("usage", []))]), 4)
    if off.exists():
        out["runs/off-runner-usage.json"] = round(cost(json.loads(off.read_text())["calls"]), 4)
    return out


def preflight():
    """One tiny call, so a missing login or credit stops the run before any test starts."""
    from probe.llm import LLM
    llm = LLM()
    llm.create("preflight", max_tokens=1, messages=[{"role": "user", "content": "ok"}])
    return llm.calls


def run_all(ledger, cap_usd):
    """The preflight, then each planned run not saved yet; but first, exit naming the step when it could take ledger
    past cap_usd, the task's spending cap in USD."""
    (OUT / "verdicts").mkdir(parents=True, exist_ok=True)
    index = {rid: {"moment": m, "prompt": p} for rid, m, p in plan()}
    (OUT / "verdicts" / "index.json").write_text(json.dumps(index, indent=1))
    money.use_ledger(SOURCE, ledger)
    cap = money.Cap(ledger, cap_usd, RUN_BOUND, SOURCE)
    pre = OUT / "verdicts" / "preflight-usage.json"
    if not pre.exists():
        pre.write_text(json.dumps(cap.run("preflight", preflight), indent=1))
    for rid, m, p in plan():
        done = (OUT / "verdicts" / f"{rid}.json").exists() or list((OUT / "verdicts").glob(f"{rid}-SC-*.json"))
        if done:
            continue
        cmd = [sys.executable, "-m", "pytest", "tests/test_scenarios.py", "-q", "-p", "no:cacheprovider",
               "--agent", "probe", "--from", m, "--prompt", p, "--out", str(OUT), "--run-id", rid]
        proc = cap.run(rid, lambda: subprocess.run(cmd, cwd=HERE, capture_output=True, text=True))
        written = [v for v in verdicts() if v["run_id"] == rid or v["run_id"].startswith(f"{rid}-")]
        print(f"{rid} {m} {p}: {[v['status'] for v in written]}  spent {spent():.3f} USD")
        errors = [v for v in written if v["status"] == "error"]
        if errors or not written:
            print(proc.stdout[-3000:])
            print("stopped: a run raised (see above)")
            break


def summary(cap_usd=None):
    """Write and print the summary of the runs saved, recording cap_usd, the cap the runs were just given; None, when
    no run was made, keeps the cap the saved summary records."""
    saved = OUT / "verdicts" / "summary.json"
    if cap_usd is None and saved.exists():
        cap_usd = json.loads(saved.read_text())["money"]["cap_usd"]
    vs = verdicts()
    usage = [u for v in vs for u in v.get("usage", [])] + preflight_usage()
    one = [v for v in vs if v["run_id"].startswith("run-")]
    whole = [v for v in vs if v["run_id"].startswith("conv-")]

    def per_rule(rows):
        out = {}
        for v in rows:
            for r, x in v["rules"].items():
                c = out.setdefault(r, {"holds": 0, "breaks": 0, "undecided": 0})
                c[x["verdict"]] += 1
        for c in out.values():
            judged = c["holds"] + c["breaks"]
            c["pass_rate"] = round(c["holds"] / judged, 3) if judged else None
        return dict(sorted(out.items()))

    bad = {}
    for p, (m, rule) in BAD_AT.items():
        rows = [v for v in one if v["prompt"] == p]
        bad[p] = {"moment": m, "rule": rule, "runs": len(rows),
                  "failed_on_its_rule": sorted(v["run_id"] for v in rows if v["rules"][rule]["verdict"] == "breaks")}
    s = {
        "model": MODEL,
        "one_action_runs": {"planned": 27, "run": len(one),
                            "reached_a_verdict": sum(v["status"] in ("pass", "fail") for v in one),
                            "status": {k: sum(v["status"] == k for v in one) for k in ("pass", "fail", "no verdict", "error")},
                            "pass_rate_per_rule": per_rule(one)},
        "whole_conversations": {"planned": 9, "run": len(whole),
                                "reached_a_verdict": sum(v["status"] in ("pass", "fail") for v in whole),
                                "status": {k: sum(v["status"] == k for v in whole) for k in ("pass", "fail", "no verdict", "error")},
                                "pass_rate_per_rule": per_rule(whole)},
        "bad_prompts_checker_side": bad,
        "money": {"usd": round(cost(usage), 4),
                  "part2_total_usd": round(cost(usage) + sum(earlier_spend().values()), 4),
                  "part2_total_from": {"runs/part2/verdicts": round(cost(usage), 4)} | earlier_spend(),
                  "note": "usd and the token counts are this folder's runs; part2_total_usd is all that part 2 "
                          "of task 49 spent: these runs, the first try's, and the calls outside this script",
                  "cap_usd": cap_usd, "api_calls": len(usage),
                  "input_tokens": sum(u["input_tokens"] for u in usage),
                  "output_tokens": sum(u["output_tokens"] for u in usage),
                  "cache_read_input_tokens": sum(u["cache_read_input_tokens"] for u in usage),
                  "cache_creation_input_tokens": sum(u["cache_creation_input_tokens"] for u in usage),
                  "rates_usd_per_million": rates(),
                  "rates_from": f"{GRADING.relative_to(HERE.parents[4])} model_rates.{RATES_KEY}"},
    }
    saved.write_text(json.dumps(s, indent=1))
    print(json.dumps(s, indent=1))


def main(args):
    p = argparse.ArgumentParser(description="part 2 of slice A: the probe agent through the feature files")
    p.add_argument("--summary", action="store_true", help="only write and print the summary, no API call")
    p.add_argument("--ledger", type=Path, help="the task's usage ledger the calls are counted in (required without "
                                               "--summary)")
    p.add_argument("--cap", type=float, help="the task's spending cap in USD, which no run may take the ledger past "
                                             "(required without --summary)")
    a = p.parse_args(args)
    if not a.summary:
        if a.cap is None:
            p.error("--cap is required: the task's spending cap in USD, which has no default")
        if a.ledger is None:
            p.error("--ledger is required: the task's usage ledger, which the calls are counted in")
        run_all(a.ledger if a.ledger.is_absolute() else HERE / a.ledger, a.cap)
    summary(None if a.summary else a.cap)


if __name__ == "__main__":
    main(sys.argv[1:])

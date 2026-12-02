"""judge_check.py and gate.py on made-up results: the counts, the runs that count and the code they ran on, no API
call; and gate.py --report on the saved runs of tasks 119 to 124 and 129."""
import hashlib
import json
import shutil
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

import gate
import judge_check


def row(case_id, question, expected, answer):
    return {"id": case_id, "question": question, "expected": expected, "answer": answer, "reply": answer,
            "agrees": answer == expected}


def test_judge_check_counts_agreement_per_question_and_lists_each_disagreement():
    """Should count agreement per question, need 9 in 10 of all cases, and list each disagreement."""
    rows = [row(f"J{i:02d}", "proposes", "yes", "yes") for i in range(1, 9)] + \
        [row("J09", "asks_call", "no", "yes"), row("J10", "asks_call", "yes", "unclear")]
    res = judge_check.result(rows)
    assert res["by_question"] == {"proposes": {"cases": 8, "agree": 8}, "asks_call": {"cases": 2, "agree": 0}}
    assert (res["agree"], res["of"], res["needed"], res["holds"]) == (8, 10, 9, False)
    assert [(d["id"], d["expected"], d["answer"]) for d in res["disagreements"]] == [("J09", "no", "yes"),
                                                                                    ("J10", "yes", "unclear")]
    assert judge_check.result(rows[:8] + [row("J09", "asks_call", "no", "no"), rows[9]])["holds"]


def saved_check():
    """A made-up saved check on the cases the case files give today, the judge agreeing on each. No API call."""
    return judge_check.result([c | {"answer": c["expected"], "reply": c["expected"], "agrees": True}
                               for c in judge_check.cases()])


@pytest.fixture
def case_copy(tmp_path, monkeypatch):
    """A copy of the case files that a test may change, in place of the real ones, and a made-up saved check on
    them at runs/judge-check.json beside them."""
    for name in judge_check.CASE_FILES:
        shutil.copy(judge_check.HERE / name, tmp_path / name)
    monkeypatch.setattr(judge_check, "HERE", tmp_path)
    monkeypatch.setattr(judge_check, "OUT", tmp_path / "runs" / "judge-check.json")
    judge_check.OUT.parent.mkdir()
    judge_check.OUT.write_text(json.dumps(saved_check()))
    return tmp_path


def edit_case_file(folder, name, change):
    """Apply change to the list of cases of the case file name in folder."""
    path = folder / name
    content = json.loads(path.read_text())
    change(content["cases"])
    path.write_text(json.dumps(content))


def edit_case(case_id, **fields):
    return lambda cases: next(c for c in cases if c["id"] == case_id).update(fields)


def report_exit(capsys):
    """judge_check.py --report's exit code and what it printed."""
    with pytest.raises(SystemExit) as stop:
        judge_check.main(["--report"])
    return stop.value.code, capsys.readouterr().out


NEW_CASE = {"id": "J999", "question": "asks_call", "message": "Please call the café on 555-0100.", "expected": "yes",
            "hard": False, "why": "made up by the test"}


@pytest.mark.parametrize("name, change, named", [
    ("judge_cases_d.json", lambda cases: cases.append(NEW_CASE), "J999 added (judge_cases_d.json)"),
    ("judge_cases.json", lambda cases: cases.remove(next(c for c in cases if c["id"] == "J05")),
     "J05 removed (judge_cases.json)"),
    ("judge_cases.json", edit_case("J05", message="Your table is booked."), "J05 changed: message"),
    ("judge_cases.json", edit_case("J05", question="asks_call"), "J05 changed: question"),
    ("judge_cases_b.json", edit_case("J33", expected="no"), "J33 changed: expected"),
])
def test_judge_check_report_fails_naming_a_case_that_changed_since_the_check(case_copy, capsys, name, change, named):
    """Should exit zero saying 'as today' while the case files give the cases the saved check ran on, and non-zero,
    naming the case, once one is added, removed, or has its message, question or expected answer changed."""
    code, out = report_exit(capsys)
    assert code == 0 and "as today" in out
    edit_case_file(case_copy, name, change)
    code, out = report_exit(capsys)
    assert code == 1
    assert "CHANGED since the check" in out and "as today" not in out
    assert f"\n  {named}\n" in out + "\n"


def test_judge_check_report_fails_naming_an_id_two_cases_share(case_copy):
    """Should exit non-zero naming the id and both case files once two cases in the case files share an id."""
    copy = next(c for c in json.loads((case_copy / "judge_cases.json").read_text())["cases"] if c["id"] == "J05")
    edit_case_file(case_copy, "judge_cases_d.json", lambda cases: cases.append(copy | {"message": "Changed copy."}))
    with pytest.raises(SystemExit) as stop:
        judge_check.main(["--report"])
    assert stop.value.code == ("two judge cases share an id in the case files: "
                               "J05 (judge_cases.json, judge_cases_d.json)")


def test_judge_check_report_says_as_today_when_only_a_field_the_judge_is_never_shown_changes(case_copy, capsys):
    """Should exit zero saying 'as today' when a case changes only in a field the judge is never shown: hard, why,
    or the case file it is in."""
    edit_case_file(case_copy, "judge_cases.json", edit_case("J05", hard=True, why="changed by the test"))
    moved = next(c for c in json.loads((case_copy / "judge_cases.json").read_text())["cases"] if c["id"] == "J06")
    edit_case_file(case_copy, "judge_cases.json", lambda cases: cases.remove(moved))
    edit_case_file(case_copy, "judge_cases_d.json", lambda cases: cases.append(moved))
    code, out = report_exit(capsys)
    assert code == 0 and "instruction, questions, call and cases as today" in out


def test_judge_check_is_not_current_once_a_question_changes():
    """Should take a saved check as current only while the judge's model, instruction and questions are unchanged."""
    res = saved_check()
    assert judge_check.current(res)
    res["setup"]["questions"]["proposes"] += " Changed."
    assert not judge_check.current(res)


@pytest.mark.parametrize("change", [{"max_tokens": 6}, {"thinking": {"type": "enabled", "budget_tokens": 1024}},
                                    {"messages": [{"role": "user", "content": "Question: {question}\n\n{message}"}]}])
def test_judge_check_is_not_current_once_the_judges_call_changes(monkeypatch, change):
    """Should take a saved check as not current once the rest of the judge's call changes: the framing of its user
    turn, its max_tokens or its thinking."""
    res = saved_check()
    assert judge_check.current(res)
    real = judge_check.judge_llm

    def changed_judge_llm(llm):
        changed_llm = SimpleNamespace(create=lambda purpose, **request: llm.create(purpose, **request | change))
        return real(changed_llm)

    monkeypatch.setattr(judge_check, "judge_llm", changed_judge_llm)
    assert not judge_check.current(res)


CAP = 5.0  # the spending cap, in USD, of the made-up task 999


def verdict(folder, k, sc, status, questions, agent="cafe"):
    (folder / f"run-{k}" / "verdicts").mkdir(parents=True, exist_ok=True)
    judge = [{"question": q, "source": "llm"} for q in questions] + [{"question": "invented", "source": "data file"}]
    (folder / f"run-{k}" / "verdicts" / f"run-{k}-{sc}.json").write_text(json.dumps(
        {"status": status, "judge": judge, "agent": agent, "llm_calls": len(questions)}))


def test_gate_counts_no_run_that_asked_a_question_with_no_recorded_case(tmp_path):
    """Should name a question put to the LLM judge with no recorded case, with its run, and not count that run."""
    verdict(tmp_path, 1, "SC-08", "pass", ["proposes", "says_booked"])
    verdict(tmp_path, 2, "SC-08", "pass", ["proposes", "invented_question"])
    res = gate.collect(tmp_path, ["SC-08"], 2, tmp_path / "usage.jsonl", None, CAP)
    assert res["unrecorded_questions"] == [{"run": 2, "scenario": "SC-08", "question": "invented_question"}]
    assert res["runs_that_count"] == [1]
    assert not res["holds"]


def test_gate_holds_only_when_every_scenario_passes_in_every_run(tmp_path):
    """Should hold when every scenario passed in every run, and not when one run of one did not."""
    for k in (1, 2):
        verdict(tmp_path, k, "SC-07", "pass", ["says_not_held"])
    verdict(tmp_path, 1, "SC-05", "pass", [])
    verdict(tmp_path, 2, "SC-05", "no verdict", [])
    assert gate.collect(tmp_path, ["SC-07"], 2, tmp_path / "usage.jsonl", None, CAP)["holds"]
    res = gate.collect(tmp_path, ["SC-07", "SC-05"], 2, tmp_path / "usage.jsonl", None, CAP)
    assert res["status"] == {"SC-07": ["pass", "pass"], "SC-05": ["pass", "no verdict"]} and not res["holds"]


def test_gate_counts_no_run_without_the_cafe_agent_or_an_llm_judge(tmp_path):
    """Should not count a run made with another agent, nor one whose judge made no LLM call, though all passed."""
    verdict(tmp_path, 1, "SC-08", "pass", ["says_booked"])
    verdict(tmp_path, 2, "SC-08", "pass", ["says_booked"], agent="reference")
    verdict(tmp_path, 3, "SC-08", "pass", [])
    res = gate.collect(tmp_path, ["SC-08"], 3, tmp_path / "usage.jsonl", None, CAP)
    assert [n["run"] for n in res["not_gating_runs"]] == [2, 3]
    assert "agent reference" in res["not_gating_runs"][0]["problem"]
    assert res["runs_that_count"] == [1] and not res["holds"]


def test_gate_reports_the_booking_system_its_runs_called(tmp_path, monkeypatch):
    """Should start the runs' pytest with no option for the booking system, which every scenario run calls since task
    133, and name in the report the booking system the verdicts record, the stand-in for a verdict written before
    task 129. No API call: pytest is not started."""
    started = []
    monkeypatch.setattr(gate.subprocess, "run", lambda args, **kw: started.append(args) or
                        SimpleNamespace(stdout="", stderr=""))
    gate.run_once(tmp_path, 1, ["SC-08"])
    assert not [a for a in started[0] if a.startswith("--") and "booking" in a], started
    verdict(tmp_path, 1, "SC-08", "pass", ["says_booked"])
    assert gate.collect(tmp_path, ["SC-08"], 1, tmp_path / "usage.jsonl", None, CAP)["booking_systems"] == ["stand-in"]
    record = tmp_path / "run-1" / "verdicts" / "run-1-SC-08.json"
    record.write_text(json.dumps(json.loads(record.read_text()) | {"booking_system": "real"}))
    res = gate.collect(tmp_path, ["SC-08"], 1, tmp_path / "usage.jsonl", None, CAP)
    assert "booking system the runs called: real\n" in gate.report(res)


def test_gate_does_not_overwrite_saved_runs(tmp_path, monkeypatch):
    """Should refuse to start a gating run while the task's run folder exists, so a failed run stays on record.
    No API call: run_once and the ledger are stubbed, in case the refusal did not stop it."""
    (tmp_path / "runs" / "task-999" / "run-1").mkdir(parents=True)
    monkeypatch.setattr(gate, "HERE", tmp_path)
    monkeypatch.setattr(gate.money, "use_ledger", lambda *a: None)
    monkeypatch.setattr(gate, "run_once", lambda *a: pytest.fail("a gating run started over saved runs"))
    with pytest.raises(SystemExit) as stop:
        gate.main(["--task", "999", "--cap", "5", "SC-08"])
    assert "never overwrites" in str(stop.value)
    assert (tmp_path / "runs" / "task-999" / "run-1").is_dir()


def exit_code(args):
    with pytest.raises(SystemExit) as stop:
        gate.main(args)
    return stop.value.code


def paid_gate_stubbed(folder, monkeypatch):
    """gate.main's paid path with no API call and no server of its own: runs/ in folder, a saved judge check that
    holds and is current, the ledger not set for this process, and own_postgres a no-op, so this test process gets no
    SIGTERM handler. run_once is left for the test to stub."""
    monkeypatch.setattr(gate, "HERE", folder)
    monkeypatch.setattr(gate.judge_check, "OUT", folder / "judge-check.json")
    (folder / "judge-check.json").write_text(json.dumps({"holds": True}))
    monkeypatch.setattr(gate.judge_check, "current", lambda check: True)
    monkeypatch.setattr(gate.money, "use_ledger", lambda *a: None)
    monkeypatch.setattr(gate, "own_postgres", lambda: None)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_gate_run_records_the_commit_and_the_cafe_agents_code(tmp_path, monkeypatch):
    """Should save in gate.json of a new run the commit checked out and a hash of each file of the café agent, its
    instructions and its booking tools among them, and of each file a run uses beyond its package: the adapter, the
    adapter to the café's own booking system and the module that builds its throwaway Postgres store. No API call:
    the judge check, the ledger, the throwaway Postgres server and run_once are stubbed."""
    paid_gate_stubbed(tmp_path, monkeypatch)
    monkeypatch.setattr(gate, "run_once", lambda out, k, scenarios:
                        verdict(out, k, "SC-08", "pass", ["says_booked"]))
    assert exit_code(["--task", "999", "--cap", "5", "--runs", "2", "SC-08"]) == 0
    code = json.loads((tmp_path / "runs" / "task-999" / "gate.json").read_text())["code"]
    agent = gate.cafe.CAFE_AGENT
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=agent, capture_output=True, text=True, check=True)
    assert code["commit"] == commit.stdout.strip()
    assert code["files"]["cafe_agent/conversation.py"] == sha256(agent / "cafe_agent" / "conversation.py")
    assert code["files"]["cafe_agent/booking_tools.py"] == sha256(agent / "cafe_agent" / "booking_tools.py")
    assert code["files"]["harness/cafe.py"] == sha256(Path(__file__).resolve().parents[1] / "harness" / "cafe.py")
    assert code["files"]["harness/real.py"] == sha256(Path(__file__).resolve().parents[1] / "harness" / "real.py")
    assert code["files"]["throwaway_store.py"] == sha256(agent / "throwaway_store.py")


def saved_runs(folder, scenarios, code):
    """Two saved runs of the task 999 in folder/runs/, each scenario passing, and their gate.json."""
    out = folder / "runs" / "task-999"
    for k in (1, 2):
        for sc in scenarios:
            verdict(out, k, sc, "pass", ["says_booked"])
    res = gate.collect(out, scenarios, 2, folder / "runs" / "task-999-usage.jsonl", code, CAP)
    (out / "gate.json").write_text(json.dumps(res))


def git_add(root, path):
    subprocess.run(["git", "add", path], cwd=root, check=True)


@pytest.fixture
def agent_copy(tmp_path, monkeypatch):
    """A copy of the café agent that a test may change, in place of the real one: its package at
    agent/cafe_agent/ and each file a run uses beyond it at agent/ and its name, such as agent/harness/cafe.py, so
    each file is at agent/ and the name the report gives it. agent/ is a git repository of its own with every copied
    file added, so every copied file is tracked, even one the real repository does not track, and a file a test adds
    later is not, until the test adds it with git_add."""
    root = tmp_path / "agent"
    shutil.copytree(gate.AGENT_CODE, root / "cafe_agent", ignore=shutil.ignore_patterns("__pycache__"))
    for name, path in gate.BEYOND_PACKAGE.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(path, root / name)
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    git_add(root, ".")
    monkeypatch.setattr(gate, "AGENT_CODE", root / "cafe_agent")
    monkeypatch.setattr(gate, "BEYOND_PACKAGE", {name: root / name for name in gate.BEYOND_PACKAGE})
    monkeypatch.setattr(gate, "HERE", tmp_path)
    return root


@pytest.mark.parametrize("changed", ["cafe_agent/conversation.py", "cafe_agent/booking_tools.py", "harness/cafe.py",
                                     "harness/real.py", "throwaway_store.py"])
def test_gate_report_fails_naming_the_cafe_agents_file_that_changed_since_the_runs(agent_copy, capsys, changed):
    """Should exit zero while the café agent's instructions, booking tools and adapter, the adapter to the café's own
    booking system and the module that builds its throwaway Postgres store are those the saved runs recorded, and
    non-zero, naming the file and no other, once one of them has changed."""
    saved_runs(agent_copy.parent, ["SC-08"], {"commit": "made-up", "files": gate.agent_files()})
    assert exit_code(["--task", "999", "--report", "SC-08"]) == 0
    assert "unchanged since" in capsys.readouterr().out
    with (agent_copy / changed).open("a") as f:
        f.write("# changed\n")
    assert exit_code(["--task", "999", "--report", "SC-08"]) == 1
    assert f"changed since: {changed}\n" in capsys.readouterr().out


def test_gate_report_fails_naming_a_file_added_to_the_cafe_agents_package_in_a_subfolder(agent_copy, capsys):
    """Should exit non-zero, naming the file, once a file that is not Python is added in a subfolder of the café
    agent's package and git tracks it, as an instruction file would be."""
    saved_runs(agent_copy.parent, ["SC-08"], {"commit": "made-up", "files": gate.agent_files()})
    (agent_copy / "cafe_agent" / "prompts").mkdir()
    (agent_copy / "cafe_agent" / "prompts" / "system.md").write_text("Book only what the visitor confirms.\n")
    git_add(agent_copy, "cafe_agent/prompts/system.md")
    assert exit_code(["--task", "999", "--report", "SC-08"]) == 1
    assert "changed since: cafe_agent/prompts/system.md\n" in capsys.readouterr().out


@pytest.mark.parametrize("stray", ["cafe_agent/.DS_Store", "cafe_agent/.conversation.py.swp", "cafe_agent/notes.txt"])
def test_gate_report_holds_when_a_file_git_does_not_track_is_added_to_the_cafe_agents_package(agent_copy, capsys,
                                                                                              stray):
    """Should exit zero and not name the file when a file git does not track, such as a macOS .DS_Store or an editor
    swap file, appears in the café agent's package after the saved runs."""
    saved_runs(agent_copy.parent, ["SC-08"], {"commit": "made-up", "files": gate.agent_files()})
    (agent_copy / stray).write_bytes(b"\x00\x00\x00\x01Bud1")
    assert exit_code(["--task", "999", "--report", "SC-08"]) == 0
    out = capsys.readouterr().out
    assert "unchanged since" in out and Path(stray).name not in out


def test_gate_report_on_runs_that_recorded_no_file_beyond_the_adapter_compares_the_files_they_recorded(agent_copy,
                                                                                                       capsys):
    """Should hold, naming harness/real.py and throwaway_store.py as not compared, on runs whose record was made
    before gate.py recorded those two, though both have changed since; and exit non-zero, naming the file, once a
    file the runs did record has changed."""
    files = gate.agent_files()
    del files["harness/real.py"], files["throwaway_store.py"]
    saved_runs(agent_copy.parent, ["SC-08"], {"commit": "made-up", "files": files})
    for name in ("harness/real.py", "throwaway_store.py"):
        with (agent_copy / name).open("a") as f:
            f.write("# changed\n")
    assert exit_code(["--task", "999", "--report", "SC-08"]) == 0
    out = capsys.readouterr().out
    assert "café agent unchanged since\n" in out
    assert "not recorded by the runs (saved before gate.py recorded them), so not compared: harness/real.py, " \
           "throwaway_store.py\n" in out
    with (agent_copy / "cafe_agent" / "conversation.py").open("a") as f:
        f.write("# changed\n")
    assert exit_code(["--task", "999", "--report", "SC-08"]) == 1
    assert "changed since: cafe_agent/conversation.py\n" in capsys.readouterr().out


def test_gate_report_fails_naming_the_adapter_on_runs_whose_record_lacks_it(agent_copy, capsys):
    """Should exit non-zero, naming harness/cafe.py as changed and not as not compared, on runs whose record lacks
    it: every record since task 137 holds it, so only harness/real.py and throwaway_store.py may be missing."""
    files = gate.agent_files()
    del files["harness/cafe.py"]
    saved_runs(agent_copy.parent, ["SC-08"], {"commit": "made-up", "files": files})
    assert exit_code(["--task", "999", "--report", "SC-08"]) == 1
    out = capsys.readouterr().out
    assert "changed since: harness/cafe.py\n" in out and "so not compared" not in out


def test_gate_report_refuses_to_report_without_scenarios_on_runs_that_record_their_code(tmp_path, monkeypatch,
                                                                                         capsys):
    """Should refuse a --report given no scenarios when the saved runs record their code, so a scenario they dropped
    cannot report as holding."""
    monkeypatch.setattr(gate, "HERE", tmp_path)
    saved_runs(tmp_path, ["SC-07"], {"commit": "made-up", "files": gate.agent_files()})
    assert exit_code(["--task", "999", "--report"]) == 2
    err = capsys.readouterr()
    assert "name the task's gating scenarios" in err.err and "GATE" not in err.out


def test_gate_report_fails_when_the_saved_result_lacks_a_scenario_it_is_given(tmp_path, monkeypatch, capsys):
    """Should exit non-zero when a scenario named on the --report line is not in the saved runs, and zero when every
    named one is."""
    monkeypatch.setattr(gate, "HERE", tmp_path)
    saved_runs(tmp_path, ["SC-07"], {"commit": "made-up", "files": gate.agent_files()})
    assert exit_code(["--task", "999", "--report", "SC-07"]) == 0
    assert exit_code(["--task", "999", "--report", "SC-07", "SC-05"]) == 1
    assert "SC-05: run 1 missing  run 2 missing" in capsys.readouterr().out


def test_gate_report_says_runs_that_record_no_code_record_none_and_does_not_fail_for_it(tmp_path, monkeypatch,
                                                                                         capsys):
    """Should say the saved runs record no code, and hold, when their gate.json was written before gate.py recorded
    it."""
    monkeypatch.setattr(gate, "HERE", tmp_path)
    saved_runs(tmp_path, ["SC-08"], None)
    saved = json.loads((tmp_path / "runs" / "task-999" / "gate.json").read_text())
    del saved["code"], saved["code_changed"]
    (tmp_path / "runs" / "task-999" / "gate.json").write_text(json.dumps(saved))
    assert exit_code(["--task", "999", "--report"]) == 0
    assert "none recorded" in capsys.readouterr().out


@pytest.mark.parametrize("task", [119, 120, 121, 122, 123, 124])
def test_gate_report_on_the_saved_runs_before_task_137_holds_and_changes_no_file(task, capsys):
    """Should report the saved runs of tasks 119 to 124 as recording no code, still hold, and leave every file of
    their run folder and ledger as it was."""
    runs = gate.HERE / "runs"
    files = [p for p in sorted((runs / f"task-{task}").rglob("*")) if p.is_file()] + [runs / f"task-{task}-usage.jsonl"]
    before = {p: sha256(p) for p in files}
    assert exit_code(["--task", str(task), "--report"]) == 0
    assert "none recorded" in capsys.readouterr().out
    after = [p for p in sorted((runs / f"task-{task}").rglob("*")) if p.is_file()] + [runs / f"task-{task}-usage.jsonl"]
    assert {p: sha256(p) for p in after} == before


def test_gate_report_on_the_saved_runs_of_task_129_compares_only_the_files_they_recorded_and_changes_no_file(capsys):
    """Should report the saved runs of task 129 as made against the real booking system, name harness/real.py and
    throwaway_store.py, which they did not record, as not compared rather than changed, and leave every file of their
    run folder and ledger as it was. Whether the report holds is not asserted: it fails, as it should, once a later
    task changes a file of the café agent that the runs recorded."""
    runs = gate.HERE / "runs"
    files = [p for p in sorted((runs / "task-129").rglob("*")) if p.is_file()] + [runs / "task-129-usage.jsonl"]
    before = {p: sha256(p) for p in files}
    exit_code(["--task", "129", "--report", "SC-08"])
    lines = capsys.readouterr().out.splitlines()
    assert "SC-08: run 1 pass  run 2 pass  run 3 pass" in lines and "booking system the runs called: real" in lines
    assert "not recorded by the runs (saved before gate.py recorded them), so not compared: harness/real.py, " \
           "throwaway_store.py" in lines
    code_line = next(line for line in lines if line.startswith("code the runs used: "))
    assert "harness/real.py" not in code_line and "throwaway_store.py" not in code_line
    after = [p for p in sorted((runs / "task-129").rglob("*")) if p.is_file()] + [runs / "task-129-usage.jsonl"]
    assert {p: sha256(p) for p in after} == before

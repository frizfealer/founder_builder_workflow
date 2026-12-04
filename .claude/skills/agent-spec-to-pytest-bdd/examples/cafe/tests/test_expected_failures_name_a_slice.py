"""Every expected-failure mark in the café folders is strict and names the slice that un-marks it (task 173, on the
owner's answer of 2026-12-02 to its park). The café folders are the two that hold the café's tests: this one, the café
spec's scenario tests, and examples/cafe_reservation_agent, the café agent and its booking system. A mark is read as
pytest collects it (tests/plugins/xfail_marks.py), so one set by a collection hook, as tests/conftest.py sets those of
harness/not_yet_built.py, is checked as a decorator's is; the scenario tests are collected twice, as a run of the
reference agent and as one of the café agent (--agent cafe), whose marks conftest.py adds only then. It runs only with this folder's suite, which checks.py verify
does not run for a change to the café agent alone (harness/not_yet_built.py says why). No LLM call."""
import json
import os
import re
import subprocess
import sys

import pytest

from harness.cafe import CAFE_AGENT
from harness.data import HERE

PLUGINS = HERE / "tests" / "plugins"
# A slice is named by its number, as in "AD-5 slice 1 (book and release) un-marks it", or, before the task that cuts it
# gives it one, by what it builds, as in "the deployment slice that builds AD-7's model-failure reply un-marks it"
# (task 188; harness/not_yet_built.py)
SLICE = re.compile(r"\bslice (\d+\b|that builds \w)")
# each café folder, with the pytest its verify.txt runs; the scenario tests also as a run of the café agent
# (--agent cafe), whose marks tests/conftest.py adds only then. Collecting makes no Claude API call.
CAFE_FOLDERS = {"scenario tests": (HERE, [sys.executable, "-m", "pytest"]),
                "scenario tests, café agent": (HERE, [sys.executable, "-m", "pytest", "--agent", "cafe"]),
                "café agent": (CAFE_AGENT, ["uv", "run", "pytest"])}


def xfail_marks(folder, pytest_cmd, out):
    """Every expected-failure mark on a test pytest collects in folder: [{test, reason, strict}]. --agent cafe refuses
    to start without a ledger (tests/conftest.py), so one is named in out's folder; the collection spends nothing, and
    the Claude API's address points nowhere in case it ever tried."""
    env = os.environ | {"PYTHONPATH": os.pathsep.join(filter(None, [str(PLUGINS), os.environ.get("PYTHONPATH")])),
                        "CAFE_XFAIL_MARKS": str(out), "CAFE_USAGE_LEDGER": str(out.parent / "ledger.jsonl"),
                        "ANTHROPIC_BASE_URL": "http://127.0.0.1:9"}
    proc = subprocess.run([*pytest_cmd, "--collect-only", "-q", "-p", "no:cacheprovider", "-p", "xfail_marks"],
                          cwd=folder, env=env, capture_output=True, text=True)
    assert proc.returncode == 0, proc.stdout[-2000:] + proc.stderr[-2000:]
    return json.loads(out.read_text(encoding="utf-8"))


def naming_no_slice(marks):
    """The marks that are not strict or name no slice."""
    return [m for m in marks if not (m["strict"] and SLICE.search(m["reason"]))]


@pytest.mark.parametrize("folder", CAFE_FOLDERS)
def test_check_every_expected_failure_in_cafe_folder_is_strict_and_names_a_slice(folder, tmp_path):
    """Should find every expected-failure mark of the folder's tests strict, and naming the slice that un-marks it."""
    marks = xfail_marks(*CAFE_FOLDERS[folder], tmp_path / "marks.json")
    assert naming_no_slice(marks) == []


def test_check_mark_naming_no_slice_or_not_strict_is_found(tmp_path):
    """Should find, in a folder of tests marked five ways, the mark that names no slice, the one that names a slice by
    neither its number nor what it builds, and the one not strict, and pass the strict ones that name their slice by
    its number or by what it builds."""
    (tmp_path / "test_marked.py").write_text(
        "import pytest\n\n\n"
        "@pytest.mark.xfail(strict=True, reason='the booking system cannot answer this yet')\n"
        "def test_no_slice():\n    assert False\n\n\n"
        "@pytest.mark.xfail(strict=True, reason='a slice of the deployment un-marks it')\n"
        "def test_vague_slice():\n    assert False\n\n\n"
        "@pytest.mark.xfail(reason='AD-5 slice 1 (book and release) un-marks it')\n"
        "def test_not_strict():\n    assert False\n\n\n"
        "@pytest.mark.xfail(strict=True, reason=\"the deployment slice that builds AD-7's model-failure reply un-marks "
        "it\")\n"
        "def test_named_by_what_it_builds():\n    assert False\n\n\n"
        "@pytest.mark.parametrize('x', [pytest.param(1, marks=pytest.mark.xfail(strict=True, "
        "reason='AD-5 slice 2 (hold) un-marks it'))])\n"
        "def test_named(x):\n    assert False\n", encoding="utf-8")
    marks = xfail_marks(tmp_path, [sys.executable, "-m", "pytest"], tmp_path / "marks.json")
    assert len(marks) == 5
    assert sorted(m["test"].split("::")[1] for m in naming_no_slice(marks)) == ["test_no_slice", "test_not_strict",
                                                                               "test_vague_slice"]


def test_check_cafe_agent_run_marks_the_scenarios_it_cannot_pass_yet(tmp_path):
    """Should mark, in a run of the café agent, the tests of SC-60 to SC-63 and only those, each strict and naming the
    deployment slice that builds AD-7's model-failure reply; and none in a run of the reference agent."""
    cafe = xfail_marks(*CAFE_FOLDERS["scenario tests, café agent"], tmp_path / "cafe.json")
    assert sorted(re.search(r"test_sc(\d+)_", m["test"]).group(1) for m in cafe) == ["60", "61", "62", "63"]
    assert all(m["strict"] and "the deployment slice that builds AD-7's model-failure reply" in m["reason"]
               for m in cafe)
    assert xfail_marks(*CAFE_FOLDERS["scenario tests"], tmp_path / "reference.json") == []

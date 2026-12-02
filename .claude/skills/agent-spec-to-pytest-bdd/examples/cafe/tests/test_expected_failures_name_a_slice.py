"""Every expected-failure mark in the café folders is strict and names the slice that un-marks it (task 173, on the
owner's answer of 2026-12-02 to its park). The café folders are the two that hold the café's tests: this one, the café
spec's scenario tests, and examples/cafe_reservation_agent, the café agent and its booking system. A mark is read as
pytest collects it (tests/plugins/xfail_marks.py), so one set by a collection hook, as tests/conftest.py sets those of
harness/not_yet_built.py, is checked as a decorator's is. It runs only with this folder's suite, which checks.py verify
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
SLICE = re.compile(r"\bslice \d+\b")  # as in "AD-5 slice 1 (book and release) un-marks it"
# each café folder, with the pytest its verify.txt runs
CAFE_FOLDERS = {"scenario tests": (HERE, [sys.executable, "-m", "pytest"]),
                "café agent": (CAFE_AGENT, ["uv", "run", "pytest"])}


def xfail_marks(folder, pytest_cmd, out):
    """Every expected-failure mark on a test pytest collects in folder: [{test, reason, strict}]."""
    env = os.environ | {"PYTHONPATH": os.pathsep.join(filter(None, [str(PLUGINS), os.environ.get("PYTHONPATH")])),
                        "CAFE_XFAIL_MARKS": str(out)}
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
    """Should find, in a folder of tests marked three ways, the mark that names no slice and the one not strict, and
    pass the strict one that names its slice."""
    (tmp_path / "test_marked.py").write_text(
        "import pytest\n\n\n"
        "@pytest.mark.xfail(strict=True, reason='the booking system cannot answer this yet')\n"
        "def test_no_slice():\n    assert False\n\n\n"
        "@pytest.mark.xfail(reason='AD-5 slice 1 (book and release) un-marks it')\n"
        "def test_not_strict():\n    assert False\n\n\n"
        "@pytest.mark.parametrize('x', [pytest.param(1, marks=pytest.mark.xfail(strict=True, "
        "reason='AD-5 slice 2 (hold) un-marks it'))])\n"
        "def test_named(x):\n    assert False\n", encoding="utf-8")
    marks = xfail_marks(tmp_path, [sys.executable, "-m", "pytest"], tmp_path / "marks.json")
    assert len(marks) == 3
    assert sorted(m["test"].split("::")[1] for m in naming_no_slice(marks)) == ["test_no_slice", "test_not_strict"]

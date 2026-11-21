"""Step 11 of the skill: each command of its verify step, run in this folder, exits 0; and the run left the spec
folder as it was. No LLM call."""
import re
import subprocess

import pytest

from harness.data import HERE, REPO, spec_dir

SKILL = REPO / ".claude" / "skills" / "agent-spec-to-pytest-bdd" / "SKILL.md"
WHOLE_SUITE = "uv run pytest"


def verify_commands():
    """Every command line of the bash blocks of SKILL.md's Verify step, in order."""
    text = SKILL.read_text(encoding="utf-8")
    section = re.search(r"^## \d+\. Verify\n(.*?)(?=^## )", text, re.S | re.M).group(1)
    return [line.strip() for block in re.findall(r"```bash\n(.*?)```", section, re.S)
            for line in block.splitlines() if line.strip()]


@pytest.fixture(scope="module")
def verify_runs():
    """{command: finished process} for each command of the verify step but the whole suite (the run these tests are
    in), run once each, as written, in this folder."""
    return {cmd: subprocess.run(cmd.split(), cwd=HERE, capture_output=True, text=True)
            for cmd in verify_commands() if cmd != WHOLE_SUITE}


def test_check_skill_verify_step_names_four_commands_in_order():
    """Should name the drift and data-file check, the reference agent over the feature files, the mutation test,
    then the whole suite, as SKILL.md step 11 does."""
    assert verify_commands() == ["uv run python generate_features.py --check", "uv run pytest tests/test_scenarios.py",
                                 "uv run python variant_results.py --check", WHOLE_SUITE]


@pytest.mark.parametrize("cmd", [c for c in verify_commands() if c != WHOLE_SUITE])
def test_run_skill_verify_command_exits_0(verify_runs, cmd):
    """Should exit 0 for each command of the verify step run in this folder, with the output step 11 asks for."""
    proc = verify_runs[cmd]
    assert proc.returncode == 0, proc.stdout + proc.stderr
    if "generate_features" in cmd:
        assert proc.stdout.splitlines() == ["feature files equal the script's output", "data.json agrees with the spec"]
    if "variant_results" in cmd:
        assert proc.stdout.strip() == "variant_results.json equals a rerun"


def test_run_reference_agent_passes_all_58_feature_files(verify_runs):
    """Should pass each of the 58 feature files with the reference agent, the default of --agent."""
    assert len(list((HERE / "features").glob("*.feature"))) == 58
    proc = verify_runs["uv run pytest tests/test_scenarios.py"]
    assert re.search(r"\b58 passed\b", proc.stdout), proc.stdout


def test_check_spec_folder_has_no_change_in_the_worktree():
    """Should find no change, staged or not, to the spec folder's files: the spec is read-only."""
    proc = subprocess.run(["git", "status", "--porcelain", "--", str(spec_dir())], cwd=REPO, capture_output=True, text=True)
    assert proc.returncode == 0 and proc.stdout == ""

"""scripts/check_systems.py against the café spec of agent-spec, whose Systems table has two rows:
"booking system" and "AI model"."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "check_systems.py"
CAFE_SPEC = ROOT.parent / "agent-spec" / "examples" / "cafe" / "spec"


def run(tmp_path, notes_text):
    notes = tmp_path / "architecture-notes.md"
    notes.write_text(notes_text, encoding="utf-8")
    return subprocess.run([sys.executable, str(SCRIPT), str(notes), str(CAFE_SPEC)],
                          capture_output=True, text=True)


def notes_with(*lines):
    return "\n".join(["# Architecture Notes", "", "## Scope", "", "x", "", "## External systems", "",
                      *lines, "", "## Significant Decisions", ""])


def test_check_systems_same_systems(tmp_path):
    """Should exit 0 when the section names exactly the systems of the Systems table."""
    result = run(tmp_path, notes_with("- **booking system** — reached by the Booking Executor: hold, book, release, search.",
                                      "- **AI model** — called by the agent's program for each reply."))
    assert result.returncode == 0, result.stdout + result.stderr


def test_check_systems_table_system_missing_from_section(tmp_path):
    """Should exit 1 and name the system that is in the Systems table and not in the section."""
    result = run(tmp_path, notes_with("- **payment provider** — charges the deposit."))
    assert result.returncode == 1
    assert "not in External systems: booking system" in result.stdout


def test_check_systems_section_system_missing_from_table(tmp_path):
    """Should exit 1 and name the system that is in the section and not in the Systems table."""
    result = run(tmp_path, notes_with("- **booking system** — holds and books.",
                                      "- **AI model** — writes each reply.",
                                      "- **payment provider** — charges the deposit."))
    assert result.returncode == 1
    assert "not in the Systems table of claims.md: payment provider" in result.stdout
    assert "booking system" not in result.stdout
    assert "AI model" not in result.stdout


def test_check_systems_system_listed_twice(tmp_path):
    """Should exit 1 and name the system that the section lists more than once."""
    result = run(tmp_path, notes_with("- **booking system** — holds and books.",
                                      "- **booking system** — releases holds.",
                                      "- **AI model** — writes each reply."))
    assert result.returncode == 1
    assert "External systems: listed more than once: booking system" in result.stdout
    assert "AI model" not in result.stdout


def test_check_systems_no_section(tmp_path):
    """Should exit 1 when the notes have no External systems section."""
    result = run(tmp_path, "# Architecture Notes\n\n## Scope\n\nx\n\n## Architecture Vision\n\n- **booking system**\n")
    assert result.returncode == 1
    assert "no '## External systems' section" in result.stdout


def test_check_systems_imports_agent_spec_parser():
    """Should read the Systems table through agent-spec's lint.py and define no table parser of its own."""
    text = SCRIPT.read_text(encoding="utf-8")
    assert "import lint" in text
    for own_parser in ["def table", "def cells", "def section", "def parse"]:
        assert own_parser not in text

#!/usr/bin/env python3
"""Check that the External systems section of Architecture Notes names the same systems as the
Systems table of an Agent Spec folder (claims.md). Standard library only.

Usage:
  check_systems.py <notes file> <spec folder>

Each top-level line of the section is "- **<system>** — <...>", with the system's name exactly as
its row of the Systems table has it. The spec is read with agent-spec's own parser
(.claude/skills/agent-spec/scripts/lint.py), so the two skills cannot read the table differently.
Exit 0 when the two lists are equal and the section names each system once; exit 1, naming each
difference, otherwise.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "agent-spec" / "scripts"))
import lint  # noqa: E402

HEADING = "External systems"
TABLE = "the Systems table of claims.md"


def problems(notes_path, spec_dir):
    section = lint.section(Path(notes_path).read_text(encoding="utf-8"), HEADING)
    if section is None:
        return [f"{notes_path}: no '## {HEADING}' section"]
    spec = lint.parse(spec_dir)
    if spec["systems_head"] is None:
        return [f"{spec_dir}: claims.md has no Systems table"]
    out, listed = [], []
    for line in section.splitlines():
        if not line.startswith("- "):
            continue
        name = re.match(r"- \*\*(.+?)\*\*", line)
        if name:
            listed.append(name.group(1).strip())
        else:
            out.append(f"{HEADING}: line does not start with a system name in bold: {line}")
    table = [row["system"] for row in spec["systems"]]
    out += [f"{HEADING}: listed more than once: {s}"
            for s in dict.fromkeys(listed) if listed.count(s) > 1]
    out += [f"in {TABLE}, not in {HEADING}: {s}" for s in table if s not in listed]
    out += [f"in {HEADING}, not in {TABLE}: {s}" for s in listed if s not in table]
    return out


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    found = problems(sys.argv[1], sys.argv[2])
    if found:
        print(f"{len(found)} difference(s)")
        for p in found:
            print("  " + p)
        sys.exit(1)
    print(f"{HEADING} names the same systems as {TABLE}")


if __name__ == "__main__":
    main()

"""How the skill reads today's Agent Spec folder and what it writes back about it."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAFE_RULES = ROOT.parent / "agent-spec" / "examples" / "cafe" / "spec" / "rules.md"
# Built from two parts so that this file does not name the id itself.
OLD_RULE_ID = "C" + "R-"
FINDING_FIELDS = {"id", "class", "severity", "where", "quote", "evidence", "pattern", "needs_owner"}


def rule_body(rule_id):
    text = CAFE_RULES.read_text(encoding="utf-8")
    return text.split(f"\n## {rule_id} ", 1)[1].split("\n## ", 1)[0]


def test_skill_quotes_cafe_rules_word_for_word():
    """Should quote each café rule SKILL.md cites word for word from that rule in rules.md."""
    text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    quotes = re.findall(r"`(R-\d+)` \(rules\.md: \"([^\"]+)\"\)", text)
    assert quotes, "SKILL.md quotes no café rule"
    for rule_id, quote in quotes:
        assert quote in rule_body(rule_id), (rule_id, quote)


def test_skill_files_name_no_old_rule_id():
    """Should name no rule id of the old one-file spec in any file outside examples/."""
    for path in ROOT.rglob("*"):
        parts = path.relative_to(ROOT).parts
        if path.is_file() and "examples" not in parts and "__pycache__" not in parts:
            assert OLD_RULE_ID not in path.read_text(encoding="utf-8"), path


def test_findings_template_has_exactly_the_finding_fields():
    """Should give each finding of the findings template exactly the fields the skill writes."""
    template = json.loads((ROOT / "assets" / "spec_findings.template.json").read_text(encoding="utf-8"))
    assert template["findings"], "the template shows no finding"
    for finding in template["findings"]:
        assert set(finding) == FINDING_FIELDS

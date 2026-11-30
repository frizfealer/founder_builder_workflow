"""Task 84: a builder may start helper agents, and the reviewer and the advisor may not. The tools
lines are read from the agent files' frontmatter, which is what Claude Code reads; the rules are
string checks, which show the sentence is there, not that a builder follows it."""
import json
import re

import pytest

from conftest import SKILL

SETTINGS = SKILL.parents[1] / "settings.json"
AGENT_TOOL = "Agent"  # the tool that starts an agent; named Task before Claude Code 2.1.63


def tools(raw):
    """The names on the frontmatter's `tools:` line, in order."""
    front = raw.split("---")[1]
    line = re.search(r"^tools:(.*)$", front, re.M)
    assert line, "no tools line in the frontmatter"
    return [t.strip() for t in line.group(1).split(",")]


def text(doc):
    return " ".join((SKILL / doc).read_text().split())


def test_tools_reads_the_frontmatter_line():
    """Should read each tool of the tools line and miss one that is not there, so the checks below can fail."""
    with_it = "---\nname: x\ntools: Read, Bash, Agent\n---\nbody names Agent\n"
    without = "---\nname: x\ntools: Read, Bash\n---\nbody names Agent\n"
    assert AGENT_TOOL in tools(with_it)
    assert AGENT_TOOL not in tools(without)


def test_builder_tools_line_names_the_agent_tool():
    """Should give the builder the tool that starts an agent, beside the tools it had."""
    assert tools((SKILL / "agents/builder.md").read_text()) == [
        "Read", "Edit", "Write", "Grep", "Glob", "Bash", "Skill", AGENT_TOOL]


@pytest.mark.parametrize("doc", ["agents/reviewer.md", "agents/advisor.md"])
def test_reviewer_and_advisor_tools_lines_are_unchanged(doc):
    """Should keep the reviewer and the advisor read-only, with no tool that starts an agent."""
    assert tools((SKILL / doc).read_text()) == ["Read", "Grep", "Glob"]


@pytest.mark.parametrize("sentence", [
    # when a builder may start one
    "Start a helper agent with the Agent tool only when a step of a skill you follow says to dispatch "
    "an agent, or the task's `done_means` or `notes` say so; never to split your own work.",
    # the model set explicitly: the step's, then the agent definition's, then opus (task 89)
    "On each Agent call set `model`: the model the skill's step names; when the step names none and "
    "the agent definition of the `subagent_type` you start has a `model:` line, that model; otherwise "
    "`opus`. A helper never inherits yours (owner's standing rule).",
    # the rules passed on
    "every Bash command starts `cd <worktree> &&` and every file path is under it; it runs no "
    "command that spends money; it writes file text with Write or Edit, not a Bash heredoc;",
    # no helper starting an agent
    "and it starts no agent of its own.",
    # the level limit
    "The manager's session is level 0, you are level 1, a helper is level 2, and nothing goes deeper:",
    # the stop under Blocked
    "When a helper is needed and you cannot start it, stop and name it under **Blocked**; do not do "
    "the helper's job yourself.",
    # the report listing each helper
    "- **Helpers:** each helper you started: its job, its model, what it was allowed to read, and its "
    "tokens",
])
def test_builder_states_the_helper_rules(sentence):
    """Should state in builder.md each rule a builder follows for a helper."""
    assert sentence in text("agents/builder.md")


# Task 152: a builder started Docker Desktop on the owner's machine and so restarted a container of
# his; these are the rules that stop it, one entry per part of the task's done_means.
DOCKER_RULES = [
    # (1) no app or service started, quit or restarted
    "You never start, quit or restart Docker Desktop or another app or system service on the machine.",
    # (2) when Docker may be used, and what the builder does otherwise
    "You use Docker only when the task's notes allow a container run and `docker info` answers within "
    "10 seconds; otherwise you do without it and record that under **Decided**.",
    # (3) nothing touched that the builder did not create, and nothing that acts on all of them
    "You never run a command against a container, image, volume or network you did not create in this "
    "task, by name or by id, nor one that acts on all of them, such as a prune.",
    # (3) what it created is removed
    "You remove every container, image, volume and network you created before you return.",
    # (4) the same for a helper, in its own paragraph and in the rules a helper's brief holds
    "The same rules hold for a helper.",
    "it writes file text with Write or Edit, not a Bash heredoc; it keeps the rules below on apps and "
    "Docker; and it starts no agent of its own.",
]


def docker_rules_missing(t):
    """The sentences of DOCKER_RULES that the folded text t does not hold."""
    return [s for s in DOCKER_RULES if s not in t]


def test_builder_states_the_docker_rules():
    """Should state in builder.md each rule on apps and Docker, for the builder and for its helpers."""
    assert docker_rules_missing(text("agents/builder.md")) == []


@pytest.mark.parametrize("sentence", DOCKER_RULES)
def test_docker_rules_check_fails_when_a_sentence_is_removed(sentence):
    """Should name a rule as missing once its sentence is removed from builder.md, so the check above can fail."""
    t = text("agents/builder.md")
    assert docker_rules_missing(t.replace(sentence, "")) == [sentence]


def test_manage_counts_a_helpers_tokens_and_says_when_it_cannot():
    """Should have the manager count each helper's tokens on its task and the run report say when a count leaves one out."""
    t = text("commands/manage.md")
    assert ("A builder's report lists each helper it started with its tokens: count each on the task with "
            "`checks.py tokens <id> <n>` too.") in t
    assert "the task's Tokens line in the run report says the count leaves that helper out" in t
    report = (SKILL / "commands/manage.md").read_text().split("```markdown")[1].split("```")[0]
    assert "- task <id>: <n>, leaves out helper <job>: its tokens were not reported" in report


def test_settings_cap_nesting_at_two():
    """Should cap agent nesting at two layers below the session."""
    s = json.loads(SETTINGS.read_text())
    assert s["env"]["CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH"] == "2"


# A sentence that says a builder cannot start or dispatch an agent.
NO_DISPATCH = re.compile(r"\bbuilders?\b[^.]*\b(cannot|can't|can not|may not|never|does not|has no)\b[^.]*"
                         r"\b(dispatch\w*|start\w*|spawn\w*|Agent tool)\b[^.]*\bagents?\b", re.IGNORECASE)


@pytest.mark.parametrize("sample", ["The builder cannot dispatch an agent.",
                                    "A builder has no Agent tool, so it never starts an agent.",
                                    "Builders may not spawn agents of their own."])
def test_no_dispatch_check_catches_the_old_claim(sample):
    """Should flag a sentence saying a builder cannot start an agent, so the folder check below can fail."""
    assert NO_DISPATCH.search(sample)


def test_no_file_of_the_skill_folder_says_a_builder_cannot_dispatch_an_agent():
    """Should leave no file under the skill folder, tests aside, saying a builder cannot start an agent."""
    found = {}
    for p in sorted(SKILL.rglob("*")):
        if p.is_file() and "tests" not in p.relative_to(SKILL).parts:
            t = " ".join(p.read_text(errors="replace").split())
            found[str(p.relative_to(SKILL))] = [m.group(0) for m in NO_DISPATCH.finditer(t)]
    assert {k: v for k, v in found.items() if v} == {}

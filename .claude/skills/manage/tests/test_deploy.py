"""Task 275: the deploy builder. Its tools, the script that picks it for a task, the check before a
deploy, the one push the hook allows it, and the sentences the pages hold about it. Nothing here
reaches Render or pushes anything."""
import json
import os
import subprocess
import sys

import pytest

import checks
import deploy
import tasks
from conftest import BASE, SKILL, TAGS, task
from test_helpers import tools

REPO = SKILL.parents[2]
RENDER = "mcp__plugin_render_render__"
SIX = [RENDER + t for t in ["trigger_deploy", "get_deploy", "list_deploys", "get_service", "list_services", "list_logs"]]
PUSH = f"git push origin {BASE}"


def folded(path):
    return " ".join(path.read_text().split())


# --- (2) the tools each builder holds ------------------------------------------------------------

def test_deployer_holds_exactly_six_tools_of_renders():
    assert tools((SKILL / "agents/deployer.md").read_text()) == ["Read", "Edit", "Write", "Grep", "Glob", "Bash", *SIX]


@pytest.mark.parametrize("agent", ["builder", "reviewer", "advisor"])
def test_no_other_agent_holds_a_tool_of_renders(agent):
    """Should refuse a tool of any MCP server, not only Render's: none of the three needs one."""
    assert [t for t in tools((SKILL / f"agents/{agent}.md").read_text()) if t.startswith("mcp__")] == []


def test_deployer_is_linked_named_and_protected():
    link = REPO / checks.DEPLOYER_FILE
    assert link.is_symlink() and os.readlink(link) == "../skills/manage/agents/deployer.md"
    assert f"name: {checks.DEPLOYER}\n" in (SKILL / "agents/deployer.md").read_text()
    rules = checks.parse_list((SKILL / "protected-paths.txt").read_text())
    assert [r for r, p in rules if checks.matches(p, checks.DEPLOYER_FILE)] == ["named"]


# --- (3) which agent builds a task ---------------------------------------------------------------

SHOP = "examples/shop"
BY_HAND = "# Deploying\n\nBlueprint sync: manual.\n\n"  # how the shop's guide starts


def deploy_task(task_id=1, **fields):
    return task(task_id, status="In progress") | {"deploys": SHOP} | fields


@pytest.fixture
def shop(repo):
    """The working branch with the deploy builder's definition, a product shop whose guide records its one
    variable as entered and its Blueprint as synced by hand, and task 1, a deploy task in progress. live is
    the commit Render would name."""
    repo.write(".gitignore", "build/\n")
    repo.write(checks.DEPLOYER_FILE, "the definition\n")
    repo.write(f"{SHOP}/DEPLOY.md", f"{BY_HAND}Entered in Render: `SHOP_KEY`, by you.\n\nThen `OTHER_KEY`.\n")
    repo.write(f"{SHOP}/web/render.yaml", "services:\n  - envVars:\n      - key: SHOP_KEY\n        sync: false\n")
    repo.write(f"{SHOP}/web/migrations/1_start.sql", "CREATE TABLE items (id int);\n")
    repo.write_task(deploy_task())
    repo.commit("a shop that is live")
    repo.live = repo.git("rev-parse", BASE).strip()
    return repo


@pytest.fixture
def run(shop):
    assert checks.run_start(shop.path, base=BASE)[0]
    return shop


def test_builder_is_picked_from_the_deploys_field(shop):
    """Should name the deploy builder for a task with deploys and the ordinary builder for one without, whatever its tags and notes say."""
    shop.write_task(task(2) | {"notes": "Deploy it on Render.", "tags": ["deployment"], "title": "Deploy the shop"})
    shop.commit("task 2 only speaks of a deploy")
    assert checks.check_builder(shop.path, 1, BASE) == (True, "manager-deployer")
    assert checks.check_builder(shop.path, 2, BASE) == (True, "manager-builder")


@pytest.mark.parametrize("soft", [False, True])
@pytest.mark.parametrize("status", ["Ready", "In progress", "Needs you", "Dropped"])
def test_deploy_waits_for_every_dependency(shop, status, soft):
    """Should refuse a deploy task, and leave it out of the batch, while any task it depends on, softly too, is not Done; and name the deploy builder once it is."""
    t = deploy_task(status="Ready", depends_on=[{"id": 2, "soft": soft}])
    shop.write_task(t)
    for s, ok in [(status, False), ("Done", True)]:
        shop.write_task(task(2, status=s))
        shop.commit(f"task 2 is {s}")
        said = checks.check_builder(shop.path, 1, BASE)
        assert said[0] is ok and (ok or "depends on task 2, not Done" in said[1])
        taken, _ = tasks.pick_batch(tasks.load_all(shop.path), 3, [], 10, {})
        assert (1 in [x["id"] for x in taken]) is ok


def test_soft_dependency_still_holds_no_other_task_back():
    files = {"001.json": task(1, status="In progress"), "002.json": task(2, depends_on=[{"id": 1, "soft": True}])}
    assert [t["id"] for t in tasks.pick_batch(files, 3, [], 10, {})[0]] == [2]


def test_why_no_task_is_taken_is_true_of_a_soft_dependency():
    """Should not blame a hard dependency when the only Ready task is a deploy task waiting on a soft one."""
    files = {"001.json": task(1, status="In progress"),
             "002.json": deploy_task(2, status="Ready", depends_on=[{"id": 1, "soft": True}])}
    assert tasks.pick_next(files) == (None, "every Ready task waits on a task that is not Done: task 2 waits on 1")


def test_deploy_task_waits_for_a_run_started_after_the_definition(shop):
    """Should refuse a deploy task, and leave it Ready outside the batch with the reason, in a run that started before the definition was on the working branch, and take it in the next run."""
    (shop.path / checks.DEPLOYER_FILE).unlink()
    shop.write_task(deploy_task(status="Ready"))
    shop.write("tasks/tags.txt", "\n".join(TAGS) + "\n")
    shop.commit("before the definition")
    checks.run_start(shop.path, base=BASE)
    shop.write(checks.DEPLOYER_FILE, "the definition\n")
    shop.commit("the definition merges during the run")

    def batch():
        r = subprocess.run([sys.executable, str(SKILL / "scripts/tasks.py"), "batch", "--root", str(shop.path),
                            "--base", BASE], capture_output=True, text=True)
        return r.stdout

    ok, why = checks.check_builder(shop.path, 1, BASE)
    assert not ok and "was not on work when this run started" in why
    assert "task 1: Task 1" not in batch() and f"task 1: {checks.DEPLOYER_FILE} was not on" in batch()
    checks.run_end(shop.path)
    checks.run_start(shop.path, base=BASE)
    assert checks.check_builder(shop.path, 1, BASE) == (True, "manager-deployer")
    assert "task 1: Task 1" in batch()


@pytest.mark.parametrize("fields, says", [
    ({"deploys": "examples/shop/"}, "deploys must be the folder"), ({"deploys": True}, "deploys must be the folder"),
    ({"deploys": ".claude/skills"}, "deploys must be the folder"),
    ({"runs_as": "you"}, "must run as build"), ({"runs_as": "iterate"}, "must run as build")])
def test_lint_of_deploys(fields, says):
    """Should pass a deploy task that runs as build and names a product folder, and fail any other form."""
    assert tasks.lint_task("001.json", deploy_task(), TAGS) == []
    assert says in " ".join(tasks.lint_task("001.json", deploy_task() | fields, TAGS))


def test_ready_check_lets_a_deploy_task_use_renders_server():
    """Should pass a Ready deploy task whose done_means goes through Render's MCP server, which any other builder lacks."""
    line = {"status": "Ready", "done_means": "(1) The service runs the tip, deployed through Render's MCP server."}
    assert tasks.lint_task("001.json", deploy_task() | line, TAGS) == []
    assert "needs an MCP server" in " ".join(tasks.lint_task("001.json", task(1) | line, TAGS))


# --- (5) the check before a deploy ---------------------------------------------------------------

def up(sql):
    return f"-- Up Migration\n\n{sql}\n\n-- Down Migration\n\nDROP TABLE habits;\n"


@pytest.mark.parametrize("sql", [
    "CREATE TABLE habits (id uuid PRIMARY KEY, name text CHECK (name <> ''), UNIQUE (id, name));",
    'create table if not exists public."my habits" (id int)',
    "CREATE INDEX a ON habits (name); CREATE UNIQUE INDEX CONCURRENTLY b ON habits (id) WHERE name = 'x;y';",
    # the next three are the habit tracker's own: sign-in, archived habits, chosen habits
    'ALTER TABLE accounts ADD COLUMN user_id text UNIQUE REFERENCES auth_users ("id") ON DELETE CASCADE;',
    "ALTER TABLE habits ADD COLUMN archived boolean NOT NULL DEFAULT false;",
    "ALTER TABLE accounts ADD COLUMN chosen_habits uuid[];",
    "ALTER TABLE habits\n  ADD COLUMN colour numeric(10, 2), -- DROP TABLE habits;\n  ADD icon text;",
    "/* UPDATE habits; */ CREATE TABLE t (a text DEFAULT 'DROP TABLE habits;');",
])
def test_migration_that_only_adds_passes(sql):
    """Should find no fault in a migration that only creates tables, adds columns or adds indexes, its Down part, its comments and its strings left out."""
    assert deploy.migration_faults("m/1.sql", up(sql)) == []


@pytest.mark.parametrize("sql", [
    "DROP TABLE habits;", "ALTER TABLE habits DROP COLUMN name;", "DELETE FROM habits;", "TRUNCATE habits;",
    "UPDATE habits SET name = 'x';", "INSERT INTO habits (name) VALUES ('Read');", "SELECT wipe();",
    "ALTER TABLE habits ALTER COLUMN name SET NOT NULL;", "ALTER TABLE habits RENAME COLUMN name TO title;",
    "ALTER TABLE habits ADD COLUMN a int, DROP COLUMN name;",
    "ALTER TABLE habits ADD CONSTRAINT one UNIQUE (id);", "ALTER TABLE habits ADD CHECK (id > 0);",
    "CREATE TABLE copy (id) AS SELECT wipe();", "CREATE TABLE t (id int); DROP TABLE habits;",
    "DO $$ BEGIN DELETE FROM habits; END $$;", "CREATE TRIGGER t AFTER INSERT ON habits EXECUTE FUNCTION f();",
    "CREATE TABLE t (a text DEFAULT E'\\''); DROP TABLE habits; --'",
    "/* /* */ ' */ DROP TABLE habits; --'", "CREATE TABLE t (a text DEFAULT 'x);",
])
def test_migration_that_does_anything_else_is_a_fault(sql):
    """Should find a fault in a migration that changes or removes stored data, does anything beside the three additions, or cannot be read to its end."""
    assert deploy.migration_faults("m/1.sql", up(sql))


def test_migration_file_parts_and_kinds():
    """Should judge a file with no "Up" comment whole, as node-pg-migrate runs it, and refuse a migration that is not an .sql file."""
    assert deploy.migration_faults("m/1.sql", "CREATE TABLE t (id int);\n-- Down Migration\nDROP TABLE t;\n")
    assert deploy.migration_faults("m/1.sql", "-- down migration\nDROP TABLE t;\n-- up migration\nCREATE TABLE t (id int);\n") == []
    assert "not an .sql file" in deploy.migration_faults("m/1.js", "exports.up = () => {}")[0]


def verdict(shop, live=None):
    return checks.before_deploy(shop.path, 1, live or shop.live, BASE)


def test_before_deploy_passes(run):
    """Should pass, naming the commit and the push, when the migrations added only add, every variable is recorded and no other product's Blueprint changed; a migration the live commit already holds is not judged."""
    run.write(f"{SHOP}/web/migrations/2_more.sql", up("ALTER TABLE items ADD COLUMN name text;"))
    run.commit("a column")
    ok, msg = verdict(run)
    tip = run.git("rev-parse", BASE).strip()
    assert ok and f"from {run.live} to {tip}" in msg and PUSH in msg
    assert ("deploy", f"1 {tip} passed") in checks.run_state(run.path)


def test_before_deploy_refuses_a_migration_that_changes_stored_data(run):
    """Should refuse, as permission, naming the file and the statement, a migration added since the live commit that removes stored data, and pass it once it is live."""
    run.write(f"{SHOP}/web/migrations/2_less.sql", up("ALTER TABLE items DROP COLUMN id;"))
    run.commit("a column less")
    ok, msg = verdict(run)
    assert not ok and "park the task (reason permission)" in msg
    assert f"{SHOP}/web/migrations/2_less.sql: alter table items drop column id" in msg
    assert verdict(run, run.git("rev-parse", BASE).strip())[0]


@pytest.mark.parametrize("line", ["- key: NEW_KEY", '- {"key": "NEW_KEY", sync: false}', "- fromGroup: NEW_KEY",
                                  "- key: OTHER_KEY"])
def test_before_deploy_refuses_a_variable_not_recorded_as_entered(run, line):
    """Should refuse, as your-action, a variable render.yaml names and the guide's record does not, one the guide names only elsewhere included, and pass once it is recorded."""
    name = "OTHER_KEY" if "OTHER" in line else "NEW_KEY"
    run.write(f"{SHOP}/web/render.yaml", f"services:\n  - envVars:\n      - key: SHOP_KEY  # key: NO_KEY\n      {line}\n")
    run.commit("a new variable")
    ok, msg = verdict(run)
    assert not ok and "park the task (reason your-action)" in msg
    assert f"{SHOP}/web/render.yaml names {name}, which {SHOP}/DEPLOY.md does not record as entered" in msg
    run.write(f"{SHOP}/DEPLOY.md", f"{BY_HAND}Entered in Render: `SHOP_KEY`, by you, and\n`{name}`, by you.\n")
    run.commit("the owner entered it")
    assert verdict(run)[0]


def test_before_deploy_names_every_refusal_under_permission(run):
    """Should name both refusals when both hold, and park under permission, as checks.py consult does."""
    run.write(f"{SHOP}/web/migrations/2.sql", "DELETE FROM items;")
    run.write(f"{SHOP}/web/render.yaml", "envVars:\n  - key: NEW_KEY\n")
    run.commit("both")
    _, msg = verdict(run)
    assert "reason permission" in msg and "delete from items" in msg and "NEW_KEY" in msg


def test_before_deploy_refuses_a_push_that_changes_another_products_services(run):
    """Should refuse, as permission, while the push would carry a change to another product's render.yaml, and pass once origin holds it."""
    run.write("examples/cafe/render.yaml", "services: []\n")
    run.commit("the café's services change")
    ok, msg = verdict(run)
    assert not ok and "reason permission" in msg and "examples/cafe/render.yaml" in msg
    run.git("update-ref", f"refs/remotes/origin/{BASE}", BASE)
    assert verdict(run)[0]


def test_before_deploy_refuses_the_products_own_blueprint_change_unless_it_syncs_by_hand(run):
    """Should refuse, as permission, while the push would carry a change to the product's own render.yaml and its guide does not record a sync by hand, a mention inside a line included, and pass once the guide records it or origin holds the change."""
    run.write(f"{SHOP}/web/render.yaml", "services:\n  - plan: pro\n    envVars:\n      - key: SHOP_KEY\n")
    run.commit("a dearer plan")
    assert verdict(run)[0]
    run.write(f"{SHOP}/DEPLOY.md", "Entered in Render: `SHOP_KEY`.\n\nNot so: Blueprint sync: manual.\n")
    run.commit("the guide records no sync by hand")
    ok, msg = verdict(run)
    assert not ok and "reason permission" in msg and f"a change to {SHOP}/web/render.yaml" in msg
    run.git("update-ref", f"refs/remotes/origin/{BASE}", BASE)
    assert verdict(run)[0]


def test_before_deploy_cannot_tell(run):
    """Should raise, and record nothing, for a live commit that is no full id or not on the working branch, for a task that is no deploy task or not in progress, and for a product with no guide."""
    run.git("switch", "-q", "-c", "aside", BASE)
    run.write("aside.txt", "x\n")
    run.commit("not on the working branch")
    aside = run.git("rev-parse", "HEAD").strip()
    run.git("switch", "-q", BASE)
    for live in [BASE, run.live[:7], aside, "0" * 40]:
        with pytest.raises(ValueError, match="is not the full id of a commit work holds"):
            verdict(run, live)
    with pytest.raises(ValueError, match="no deploy task"):
        checks.before_deploy(run.path, 2, run.live, BASE)
    for fields, says in [({"status": "Ready"}, "not In progress"), ({"deploys": "examples/none"}, "has no DEPLOY.md")]:
        run.write_task(deploy_task(**fields))
        run.commit("task 1 changes")
        with pytest.raises(ValueError, match=says):
            verdict(run)
    assert all(k != "deploy" for k, _ in checks.run_state(run.path))


def test_before_deploy_command(run):
    """Should exit 0 on a pass, 1 on a refusal and 2 when it cannot tell, from the command line."""
    def code(*args):
        r = subprocess.run([sys.executable, str(SKILL / "scripts/checks.py"), *args, "--base", BASE],
                           cwd=run.path, capture_output=True, text=True)
        return r.returncode, r.stdout.strip()

    assert code("builder", "1") == (0, "manager-deployer")
    assert code("before-deploy", "1", run.live)[0] == 0
    assert code("before-deploy", "1", "main")[0] == 2
    run.write(f"{SHOP}/web/migrations/2.sql", "DELETE FROM items;")
    run.commit("a deletion")
    assert code("before-deploy", "1", run.live)[0] == 1


# --- the one push --------------------------------------------------------------------------------

def push(repo, command=PUSH, agent="manager-deployer"):
    """The hook as Claude Code runs it: (exit code, stderr). Nothing is pushed."""
    event = {"hook_event_name": "PreToolUse", "tool_name": "Bash", "cwd": str(repo.path),
             "tool_input": {"command": command}} | ({"agent_id": "a1", "agent_type": agent} if agent else {})
    r = subprocess.run([sys.executable, str(SKILL / "scripts/checks.py"), "push-hook", "--base", BASE],
                       input=json.dumps(event), capture_output=True, text=True,
                       env={k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"})
    return r.returncode, r.stderr


def test_hook_allows_the_deploy_builders_push_once_before_deploy_passed(run):
    """Should refuse the push before the check passed, allow it after, and refuse it again once the working branch has moved on."""
    assert push(run)[0] == 2
    assert verdict(run)[0]
    assert push(run) == (0, "")
    run.change_work()
    code, err = push(run)
    assert code == 2 and "before-deploy has not passed on work's last commit" in err


@pytest.mark.parametrize("agent", [None, "manager-builder", "manager-reviewer", "general-purpose"])
def test_hook_refuses_the_same_push_from_anyone_else(run, agent):
    """Should refuse the very push the deploy builder may make when the manager's session or any other agent runs it, saying that the owner pushes."""
    assert verdict(run)[0]
    code, err = push(run, agent=agent)
    assert code == 2 and "owner pushes" in err and "does not come from manager-deployer" in err


@pytest.mark.parametrize("command", [
    "git push", "git push origin task/001", f"git push --force origin {BASE}", f"git push origin +{BASE}",
    f"git push origin {BASE}:main", f"git push origin {BASE} main", f"{PUSH} && git status", f"cd x && {PUSH}",
    f"git -C /x push origin {BASE}", f"GIT_DIR=/x {PUSH}", f"git push other {BASE}", f"{PUSH}; git push"])
def test_hook_refuses_the_deploy_builder_any_other_push(run, command):
    """Should refuse the deploy builder a push of another branch, to another place, with force, or with anything beside it."""
    assert verdict(run)[0]
    code, err = push(run, command)
    assert code == 2 and "owner pushes" in err


def test_hook_refuses_the_push_after_a_refusal(run):
    """Should refuse the push when the run's last check refused the commit, also after a pass on it that was given another live commit."""
    run.write(f"{SHOP}/web/migrations/2.sql", "DELETE FROM items;")
    run.commit("a deletion")
    assert verdict(run, run.git("rev-parse", BASE).strip())[0]
    assert not verdict(run)[0]
    assert push(run)[0] == 2


# --- the pages -----------------------------------------------------------------------------------

@pytest.mark.parametrize("doc, sentences", [
    ("commands/manage.md", [
        # (3) the rule a script decides, and the manager's own hands off Render
        "Then `checks.py builder <id>`: it names the agent that builds the task, from the task's fields",
        "only when every task it depends on is Done",
        "You call no tool of Render's yourself",
        "dispatch the agent `checks.py builder <id>` named",
        # what the hook checks for this push
        "The push is the deploy builder's, and the hook decides it.",
        # (6) when a session sees the definition, and what is reported when it does not
        "a session sees a new agent definition only when it is started after the definition is on the working branch",
        "the deploy builder could not be started",
        # the hook refuses the form every other command of a builder's brief has
        "the push runs without `cd <worktree> &&`, alone in its command",
        "Only for a deploy Render reports as failed, say that the version before goes on serving",
    ]),
    ("agents/builder.md", [
        "Only `manager-deployer` puts work live, and only the manager starts it",
        "never start it, and never call a tool of Render's (a name that starts `mcp__plugin_render_render__`); "
        "each helper's brief forbids it that tool too.",
    ]),
    ("SKILL.md", [
        "**Deploy task:**",
        "Push, except the deploy builder's one push of the working branch",
        "ln -s ../skills/manage/agents/deployer.md .claude/agents/manager-deployer.md",
        "`scripts/checks.py before-deploy <id> <live commit>`",
        "`scripts/checks.py builder <id>`",
    ]),
    ("agents/deployer.md", [
        # (4) push, deploy, wait, read the commit, stop with the log
        "`git push origin re-create-from-scratch`, alone in its command",
        "Call `trigger_deploy` once",
        "until Render reports it live or ended in any other way",
        "Done when it is your deploy and the commit is `<tip>`.",
        "the last 30 lines of that deploy's log",
        "before-deploy <id> <live commit>",
        "Only for a deploy Render reports as failed, say that the version before goes on serving",
    ]),
    ("references/task-fields.md", ["| `deploys` |"]),
])
def test_pages_state_the_deploy(doc, sentences):
    for sentence in sentences:
        assert sentence in folded(SKILL / doc), sentence


def test_slicing_rule_7_and_the_guide_say_what_decisions_says():
    """Should have slicing rule 7 and the habit tracker's guide give the owner what is created, paid for or entered as a secret, and the deploy builder a redeploy with its live check, and no longer give him every deploy."""
    note = folded(REPO / "docs/agents/issue-tracker.md")
    rule_7 = note[note.index("7. **A set of slices ends live.**"):note.index("8. **A slice that adds a check")]
    assert "created, paid for or entered as a secret is its own ticket with `runs_as` `you`" in rule_7
    assert "a redeploy of the existing service and its live check are one ticket for the deploy builder" in rule_7
    assert "`deploys`" in rule_7
    assert "(an account, a secret, a deploy)" not in note and "ends with his deploy" not in note
    guide = folded(REPO / "examples/habit_tracker/DEPLOY.md")
    before = guide[guide.index("## Before you start"):guide.index("## Your steps")]
    step_7 = guide[guide.index("### 7. How agents deploy"):guide.index("### 8. Sign-in's secrets")]
    for part in (before, step_7):
        assert "created, paid for or entered as a secret" in part and "deploy builder" in part
    assert "A builder started by the manager did not get its tools." not in guide


def test_the_guide_records_what_is_entered_in_render():
    """Should read from the habit tracker's real guide the variables it records as entered, so that a deploy of it is not refused for one of them."""
    entered = deploy.entered_names((REPO / "examples/habit_tracker/DEPLOY.md").read_text())
    assert entered >= {
        "DATABASE_URL", "NEXT_TELEMETRY_DISABLED", "BETTER_AUTH_SECRET", "GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET",
        "RESEND_API_KEY", "EMAIL_FROM", "STRIPE_SECRET_KEY", "STRIPE_WEBHOOK_SECRET", "STRIPE_PRICE_MONTHLY",
        "STRIPE_PRICE_YEARLY"}


def test_the_guide_records_that_the_blueprint_syncs_by_hand():
    """Should read it from the habit tracker's real guide, so that a change to its render.yaml does not stop its deploy."""
    assert deploy.syncs_by_hand((REPO / "examples/habit_tracker/DEPLOY.md").read_text())


def test_up_migration_follows_the_installed_node_pg_migrate():
    package = json.loads((REPO / "examples/habit_tracker/web/package.json").read_text())
    assert package["dependencies"]["node-pg-migrate"] == deploy.NODE_PG_MIGRATE


def test_the_record_of_the_proof():
    """Should keep the proof of 2026-12-19: the prefix, the six tools, and the two things not tested."""
    record = folded(SKILL / "measurements/render-tools-2026-12-19.md")
    for fact in [RENDER, *(t.removeprefix(RENDER) for t in SIX), "59 tools", "## What was shown to work",
                 "`trigger_deploy` called by an agent", "stops to ask the owner's permission"]:
        assert fact in record, fact

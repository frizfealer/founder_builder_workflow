# Task 186's check with no model call, run from the root of the task's worktree: sh examples/cafe_reservation_agent/runs/task-186-check.sh
# (1) and (2): the tests of the thinking field on every request and of a thinking block sent back unchanged.
# (3): the agent's model, effort, token limit, instructions and tools are those of the working branch, and the spec,
# the scenario files and the booking system are not changed by the branch (the café gate's runs/ is its record).
# (7): talk.py's usage text. (5): the paid gate's saved runs, reported again with no API call.
set -e
BASE=${BASE:-re-create-from-scratch}
cd examples/cafe_reservation_agent
ANTHROPIC_BASE_URL=http://127.0.0.1:9 uv run pytest -q tests/test_conversation.py -k thinking
uv run python -c "
import subprocess, sys, types
from datetime import datetime, timezone
sys.path.insert(0, '.')
import cafe_agent.conversation as now
src = subprocess.run(['git', 'show', '$BASE:examples/cafe_reservation_agent/cafe_agent/conversation.py'],
                     capture_output=True, text=True, check=True).stdout
old = types.ModuleType('old')
exec(src, old.__dict__)
names = ('MODEL', 'EFFORT', 'MAX_TOKENS', 'MAX_MODEL_CALLS_PER_TURN', 'SYSTEM', 'TOOLS')
assert all(getattr(now, n) == getattr(old, n) for n in names), [n for n in names if getattr(now, n) != getattr(old, n)]
# the instructions a turn is sent are instructions(now), SYSTEM with the date and time added
at = datetime(2026, 12, 3, 8, 22, tzinfo=timezone.utc)
assert now.instructions(at) == old.instructions(at), 'instructions(now)'
print('unchanged:', ', '.join(names), 'and instructions(now)')"
cd ../..
git diff --exit-code --stat "$BASE...HEAD" -- .claude/skills/agent-spec/examples/cafe/spec \
    .claude/skills/agent-spec-to-pytest-bdd/examples/cafe \
    ':(exclude).claude/skills/agent-spec-to-pytest-bdd/examples/cafe/runs' \
    examples/cafe_reservation_agent/cafe_agent/booking_system.py examples/cafe_reservation_agent/cafe_agent/booking_tools.py \
    examples/cafe_reservation_agent/cafe_agent/window.py
echo "spec, scenario files and booking system: unchanged"
grep -q "The model's thinking, when it thinks, shows" examples/cafe_reservation_agent/talk.py
echo "talk.py's usage text names the thinking in the trace"
cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe
uv run python gate.py --task 186 --report SC-52 SC-53 SC-54 SC-03 SC-05 SC-15
# (6): the task's whole Claude API spend, the paid check's ledger and the gate's, both tries included, at most 5 USD
uv run python -c "
import json
from probe.llm import cost
ledgers = ['../../../../../examples/cafe_reservation_agent/runs/task-186-usage.jsonl', 'runs/task-186-usage.jsonl']
usd = sum(cost([json.loads(line) for line in open(path) if line.strip()]) for path in ledgers)
assert usd <= 5, usd
print(f'spend of task 186: {usd:.4f} USD of 5')"

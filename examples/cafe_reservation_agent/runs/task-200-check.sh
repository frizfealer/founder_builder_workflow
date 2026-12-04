# Task 200's check with no model call, run from the root of the task's worktree:
#   sh examples/cafe_reservation_agent/runs/task-200-check.sh
# (1): the test of a three-turn conversation whose clock moves on (same instructions and tools on every call, the date
# and time in a system message after each visitor message, each request only adding to the one before), with the
# tests of the sentences the model is sent and of a thinking block sent back.
# (2): the saved output of the paid check: no call failed, and the control got the 400.
# (3): the paid gate's saved runs, reported again with no API call.
# Spend: the task's whole ledger, the paid check's calls and the gate's, at most the owner's cap of 2 USD.
set -e
cd examples/cafe_reservation_agent
ANTHROPIC_BASE_URL=http://127.0.0.1:9 uv run pytest -q tests/test_conversation.py \
    -k "same_instructions or leave_the_window or thinking_block or the_next_turn_proposes"
grep -q "^Model calls: 6; failed: 0\.$" runs/task-200-binding.txt
grep -q "^Every call sent the same top-level system prompt (SYSTEM) and the same tools: True\.$" runs/task-200-binding.txt
grep -q "^Every call's messages began with the messages of the call before it: True\.$" runs/task-200-binding.txt
grep -q "^Control, .*: HTTP 400: .*The \`system\` prompt differs from the one this block was created with" \
    runs/task-200-binding.txt
echo "paid check (runs/task-200-binding.txt): no call failed; the control got the 400"
cd ../../.claude/skills/agent-spec-to-pytest-bdd/examples/cafe
uv run python gate.py --task 200 --report SC-08 SC-34 SC-37
uv run python -c "
from probe import money
usd = money.spent('runs/task-200-usage.jsonl')
assert usd <= 2, usd
print(f'spend of task 200: {usd:.4f} USD of 2')"

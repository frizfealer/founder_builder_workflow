# An agent can hold single tools of Render's: the proof of 2026-12-19

The ground for the deploy builder (`agents/deployer.md`, task 275). The proof was made in a Claude
Code session of the owner's, before the task was built, and only read: it listed services. Nothing was
deployed and nothing was left behind. This record is written from the notes of `tasks/275.json`; the
builder of task 275 called no tool of Render's and repeated none of it.

## The names

Render's plugin for Claude Code (`render@claude-plugins-official`, enabled in
`.claude/settings.json`) gives 59 tools, each named `mcp__plugin_render_render__<name>`. The notes
name these:

| The deploy builder holds | It must not hold |
|---|---|
| `trigger_deploy` | `create_web_service` and the other `create_` tools |
| `get_deploy` | `update_environment_variables` |
| `list_deploys` | `suspend_service` |
| `get_service` | `resume_service` |
| `list_services` | |
| `list_logs` | |

The notes do not name the rest of the 59. `tests/test_deploy.py` therefore fails on any tool with the
prefix beyond the six, not on a list of forbidden ones. Render's page
https://render.com/docs/mcp-server lists starting a deploy, a service's deploy history, the details
of one deploy and the log tools, and lists no rollback.

## What was shown to work

- An agent started by the session called `list_services` and got three services back, and so did an
  agent started by that agent.
- The habit tracker's service is `srv-dcdk85mk1f9s738tbhog`. It deploys from the branch
  `re-create-from-scratch`, and its automatic deploy is off.
- An agent whose `tools` line named Read and three of Render's tools held exactly those, and called
  one without loading it first.
- A new agent file is seen only by a new session: the running session answered `Agent type
  'tmp-render-probe' not found`, and a new `claude` process in the repo found it.

## What was not tested

1. `trigger_deploy` called by an agent.
2. Whether a `/manage` run stops to ask the owner's permission for that tool. In the proof the tool
   was allowed on the command line.

The first deploy task shows both. The owner has been told that he may be asked once.

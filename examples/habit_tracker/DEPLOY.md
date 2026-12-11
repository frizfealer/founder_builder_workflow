# Deploying the habit tracker on Render

The steps that put the habit tracker's tracer online: one web service and its Postgres database on Render
(architecture notes, AD-3). `web/render.yaml` is the Render Blueprint that describes both. The builder of this guide
(task 210) created no account, entered no key and deployed nothing. The tracer went live on 2026-12-10, as the next
section says; "Your steps" below are the way to do the same by hand in the Render Dashboard.

## The live tracer

Its address is https://habit-tracker-lxog.onrender.com. Share it with no one (see "Before you start").

It was made on 2026-12-10 from `web/render.yaml`, as the Blueprint `exs-dcdk71t6e07s739d3fu0` on the branch
`re-create-from-scratch`, with manual sync: Render applies a change to `web/render.yaml` only when asked. Render also
deploys a newer commit only when asked, because of `autoDeployTrigger: "off"` in `web/render.yaml` (step 6).

What an agent did, and with which tool:

| Step | Who | Tool |
| --- | --- | --- |
| Make the database `habit-tracker-db` (`0.1c-256mb`) and the web service `habit-tracker` (`0.5c-512mb`) from `web/render.yaml`, the first deploy (step 3) | Your own Claude Code session | Render's plugin for Claude Code (its MCP server), with Render's Blueprint tools: `create_blueprint` showed the plan, and the session went on once you approved it |
| Check that `/api/health` shows `{"ok":true}` and `/api/test/clock` shows `{"error":"not found"}` (step 4, points 1 and 4) | Task 220's builder, started by the manager, with no Render tool and no key | `curl` |
| Run the tracer's scenarios against the live address (step 5): 3 passed, and the 4 that need the movable clock or a test switch were left out | Task 220's builder | `LIVE_URL=https://habit-tracker-lxog.onrender.com npm test` in `scenarios/`; its output is `scenarios/records/220-live-run.txt` |

Render's direct create tools, `create_postgres` and `create_web_service`, were not used: they cannot set the service's
`rootDir`, `preDeployCommand` or `healthCheckPath`, its `DATABASE_URL` from the database (`fromDatabase`), or the
database's `databaseName`, all of which `web/render.yaml` sets. The Blueprint tools set them all.

The steps that still needed you:

1. Pushing the branch `re-create-from-scratch` to GitHub (step 2), since Render reads it from there.
2. Installing Render's plugin in your Claude Code (`/plugin install render@claude-plugins-official`) and signing in to
   Render through your browser. No key was created or entered.
3. Choosing the Render workspace.
4. Approving the plan and its cost, 14.50 US dollars a month.
5. Running the deploy from your own Claude Code session: a builder started by the manager had no Render tool, so task
   220 parked until you did.

You also checked `/api/health` and a check-in on the page in your browser (step 4).

## What it costs each month

The plans `web/render.yaml` names, at the prices the café's guide gives for the same plans (Render's pricing, read
2026-12-04 for the café; the architecture notes give the same 7 and 6 dollars, read 2026-12-07):

| What | Plan | US dollars a month |
| --- | --- | --- |
| Web service | `0.5c-512mb` (0.5 CPU, 512 MB) | 7.00 |
| Postgres database | `0.1c-256mb` (256 MB) | 6.00 |
| Its storage | 5 GB at 0.30 a GB | 1.50 |
| Render workspace | Hobby | 0.00 |
| **Hosting in all** | | **14.50** |

A free Postgres would expire after 30 days and has no backups (architecture notes, R1), so the database is on a paid
plan. The tracer makes no Claude API calls.

## Before you start

Until the sign-in slice, anyone with the address can check the habit in, and every live test run adds check-ins to
this database (architecture notes, R8; you accepted this on 2026-12-07). Share the address with no one.

## Your steps

### 1. Have a Render account

Use the account you made for the café. If you have none, sign up at https://render.com, stay on the free Hobby
workspace, and connect your GitHub account so Render can read this repository.

### 2. Push the branch

Push the branch `re-create-from-scratch` to GitHub, so Render reads its latest commit (`main` does not hold these
files).

### 3. Create the database and the service from the Blueprint, which is the first deploy

1. In the Render Dashboard, click New > Blueprint, connect this repository, and choose the branch
   `re-create-from-scratch`.
2. In Blueprint Path, enter `examples/habit_tracker/web/render.yaml`.
3. Render shows the database `habit-tracker-db` and the service `habit-tracker`. It asks for no secret: the service
   takes the database's address from the Blueprint.
4. Click Deploy Blueprint.

Render creates the database, then builds the service, makes the tables with the migration (its pre-deploy command,
`npm run migrate`) and starts it. Both are in the region `virginia`, the one nearest New York. To choose another, change
`region` in both places of `web/render.yaml` before this step: a region cannot be changed later.

If the deploy fails, its log on the service's page names the step. Bring that log to Claude.

### 4. Check that it is up

On the service's page, at the top, is its address, `https://habit-tracker` followed by `.onrender.com` or a variant
Render chose; the live one is https://habit-tracker-lxog.onrender.com. In your browser:

1. Open the address followed by `/api/health`. It shows `{"ok":true}`. Anything else means the service cannot reach
   its database: bring the service's log to Claude.
2. Open the address. It shows today's date in New York and one habit, "Read", not done.
3. Click "Read". "Done today" appears beside it. Reload the page: it still says "Done today".
4. Open the address followed by `/api/test/clock`. It shows `{"error":"not found"}`: the live clock cannot be moved
   (AD-5).

### 5. Give the address to the test run

The tracer's scenarios, written by task 217, run against the live address with `LIVE_URL=<the address> npm test` in
`scenarios/`. Give that address to the manager, or put it in the task's notes, when you set such a task going. Task
220 ran them against https://habit-tracker-lxog.onrender.com on 2026-12-10 (see "The live tracer").

### 6. Later deploys

Render does not deploy at each commit (`autoDeployTrigger: "off"` in `web/render.yaml`). To put a newer commit live,
push it, then on the service's page click Manual Deploy > Deploy latest commit. The pre-deploy command makes any new
tables first; if it fails, the version before goes on serving.

### 7. How agents deploy: Render's plugin, or a key

The architecture notes plan for agents to deploy and read logs through Render's MCP server (AD-3). There are two ways
to give an agent that server:

- Render's plugin for Claude Code, which needs no key: it signs in through your browser. This is the way the tracer
  was deployed, by your own Claude Code session (see "The live tracer"). A builder started by the manager did not
  get its tools.
- A key that you create, only if a later slice needs an agent to use Render without your session: in the Render
  Dashboard, open Account Settings > API Keys, create a key, and add Render's MCP server to Claude Code yourself, as
  https://render.com/docs/mcp-server says. Enter the key yourself; Render warns that a key an agent handles can enter
  its context (risk R1). Whether a builder started by the manager can then use it has not been checked.

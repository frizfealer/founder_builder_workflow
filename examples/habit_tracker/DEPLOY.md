# Deploying the habit tracker on Render

The steps that put the habit tracker's tracer online: one web service and its Postgres database on Render
(architecture notes, AD-3). `web/render.yaml` is the Render Blueprint that describes both. Every step below is yours,
the owner's: the builder of this guide (task 210) created no account, entered no key and deployed nothing.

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
Render chose. In your browser:

1. Open the address followed by `/api/health`. It shows `{"ok":true}`. Anything else means the service cannot reach
   its database: bring the service's log to Claude.
2. Open the address. It shows today's date in New York and one habit, "Read", not done.
3. Click "Read". "Done today" appears beside it. Reload the page: it still says "Done today".
4. Open the address followed by `/api/test/clock`. It shows `{"error":"not found"}`: the live clock cannot be moved
   (AD-5).

### 5. Give the address to the test run

Task 217 runs the tracer's scenarios against the live address. Give that address to the manager, or put it in that
task's notes, when you set it going.

### 6. Later deploys

Render does not deploy at each commit (`autoDeployTrigger: "off"` in `web/render.yaml`). To put a newer commit live,
push it, then on the service's page click Manual Deploy > Deploy latest commit. The pre-deploy command makes any new
tables first; if it fails, the version before goes on serving.

### 7. When agents are to deploy: their key (not needed for the tracer)

The architecture notes plan for agents to deploy and read logs through Render's MCP server, with one key that you
create (AD-3). When a later slice asks for it: in the Render Dashboard, open Account Settings > API Keys, create a
key, and add Render's MCP server to Claude Code yourself, as https://render.com/docs/mcp-server says. Enter the key
yourself; Render warns that a key an agent handles can enter its context (risk R1).

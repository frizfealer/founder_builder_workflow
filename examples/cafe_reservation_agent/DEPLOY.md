# Deploying the café agent on Render

The steps that put the café agent online for 3 to 5 testers: the agent service, its Postgres database and the MLflow
server that records every conversation, all on Render (architecture notes, AD-6 to AD-9). `render.yaml` in this folder
is the Render Blueprint that describes them. Every step below is yours, the owner's: the builders of this guide
(tasks 195 and 196) created no account, entered no key and deployed nothing.

## What it costs each month

The plans `render.yaml` names, at Render's prices (https://render.com/pricing, read 2026-12-04):

| What | Plan | US dollars a month |
| --- | --- | --- |
| Agent service | `0.5c-512mb` (0.5 CPU, 512 MB) | 7.00 |
| MLflow server | `1c-2g` (1 CPU, 2 GB) | 25.00 |
| Postgres database | `0.1c-256mb` (256 MB) | 6.00 |
| Its storage | 5 GB at 0.30 a GB | 1.50 |
| Render workspace | Hobby | 0.00 |
| **Hosting in all** | | **39.50** |

The MLflow server needs the 2 GB plan: on the 512 MB plan it ran out of memory in the owner's first deploy
(2026-12-04). Its price is the one Render showed him that day.

The Claude API spend comes on top, on your Anthropic account: at most 10 US dollars a day by the agent's own cap
(AD-9), and at most the monthly limit you set in step 2.

## Your steps

Each step carries the number it has in the notes of task 195 (its "owner's steps"). Three steps come in another
order than the notes give them; the section after the steps says which, why, and on what documentation.

### 1. Create your Render account (the notes' step 1)

Sign up at https://render.com and stay on the free Hobby workspace. Connect your GitHub account, so Render can read
this repository.

### 2. Create the Anthropic API key and set your monthly spend limit (the notes' step 3, first part)

In the Claude Console, create an API key for the agent service, and set your Anthropic account's monthly spend limit:
50 US dollars, as advised. Keep the key where only you can read it: you enter it in step 3, and nowhere else.

### 3. Create the database and both services from the Blueprint (the notes' step 2, with the rest of step 3)

1. In the Render Dashboard, click New > Blueprint, connect this repository, and choose the branch `re-create-from-scratch`, the branch this work is on (`main` does not hold these files). Push the branch to GitHub first, so Render reads its latest commit.
2. In Blueprint Path, enter `examples/cafe_reservation_agent/render.yaml`.
3. Render shows the database `cafe-db` and the services `cafe-agent` and `cafe-mlflow`, and asks for each secret:
   - `ANTHROPIC_API_KEY`: the key from step 2;
   - `CAFE_ACCESS_CODES`: `{}` for now, which lets no one in. The testers' codes come in step 6, once the check of
     step 4 has passed;
   - `MLFLOW_TRACKING_USERNAME` and `MLFLOW_TRACKING_PASSWORD`, the user name and the password of the agent
     service's MLflow login, and `MLFLOW_AUTH_ADMIN_PASSWORD`, the password of your own MLflow login: values you
     choose now, a user name such as `cafe-agent` and each password at least 12 characters long, which MLflow
     requires. Keep both passwords where only you can read them. Step 5 says how they are used.
4. Click Deploy Blueprint.

Render creates the database and starts deploying `cafe-mlflow`. **That first deploy fails, and that is expected:**
the MLflow server stops because its database does not exist yet (step 4 makes it). Because it failed, Render cancels
the creation of `cafe-agent` ("canceled: another action failed"), so `cafe-agent` does not exist yet. This is how the
owner's first deploy went on 2026-12-04; step 4 creates it.

The three are in the region `oregon`. To choose another, change `region` in all three places of `render.yaml` before
this step: a region cannot be changed later.

### 4. Run the one-time setup and read its check (the notes' step 5)

1. On `cafe-db`'s page in the Render Dashboard, click Connect and copy the External Database URL. It holds the
   database's password: paste it only into your own terminal.
2. In your terminal, from this folder of the repository, run:

   ```
   DATABASE_URL='<the External Database URL>' uv run python setup_database.py
   ```

   It makes the btree_gist extension, the booking system's tables with the café's 5 tables, the table of the day's
   spend, and MLflow's own database, then checks that two connections cannot hold one table for overlapping times.
   Its last line reads `R8 check on PostgreSQL 18...: passed.` Run it again at any time: it changes nothing that is
   there, and says so.
3. **The check must pass before any tester gets a code (risk R8).** If the setup stops at btree_gist, or its last line
   says FAILED, stop here and bring its output to Claude.
4. Deploy `cafe-mlflow` (its page, Manual Deploy > Deploy latest commit). Once it is live, open the Blueprint's page
   (Blueprints, then its name) and sync it again: Render now creates `cafe-agent`. Render does not carry the four
   secrets of step 3 over to a service made on a later sync, so enter them on `cafe-agent`'s Environment page
   (`CAFE_ACCESS_CODES`, `ANTHROPIC_API_KEY`, `MLFLOW_TRACKING_USERNAME`, `MLFLOW_TRACKING_PASSWORD`), all four at
   once, with Save and deploy. On `cafe-agent`'s Environment page, `CAFE_TRACING_URI` shows the MLflow server's `onrender.com` address.
   If it is empty, enter that address there yourself (on `cafe-mlflow`'s page, at the top), with Save and deploy.
   If `cafe-mlflow`'s deploy fails with a message about the admin user's password, its `MLFLOW_AUTH_ADMIN_PASSWORD`
   is shorter than 12 characters: set a longer one on its Environment page, with Save and deploy.

### 5. Create the MLflow logins (the notes' step 4)

The MLflow server answers no request without a login, and has two logins, no more (AD-8):
- **Yours**, user name `owner`. MLflow made it when `cafe-mlflow` first started, in step 4, with the password you
  entered for `MLFLOW_AUTH_ADMIN_PASSWORD` in step 3; it reads that setting only then. With it you read the traces in
  the MLflow server's pages, at its `onrender.com` address, and only it makes logins.
- **The agent service's**, with which the service records each conversation. You make it now:
  1. In your browser, open the MLflow server's `onrender.com` address followed by `/signup`. The browser asks for a
     login: enter `owner` and your password.
  2. Enter the user name and the password you entered for `MLFLOW_TRACKING_USERNAME` and `MLFLOW_TRACKING_PASSWORD`
     in step 3, exactly as there, and click Sign up. The page says `Successfully signed up user:` and the user name.
     The agent service already has them as its settings, so it records with this login from the next conversation
     on, with no deploy.
  3. Make no other login: MLflow lets every login but yours read every trace, the agent service's too, as MLflow has
     no login that writes without reading.

Give no tester a code (step 6) before this step: until then the MLflow server refuses the agent service's traces, and
conversations go unrecorded. If the password you enter here differs from the agent service's setting, the same
happens, and `cafe-agent`'s log shows that MLflow refused a trace because of an authentication error.

MLflow keeps the logins in its database on the café's Postgres server, so a deploy or a restart of `cafe-mlflow`
keeps them (`mlflow_server.py`; `runs/task-196-logins.txt` shows both logins working after a restart). To change your
password later, use MLflow's update-password endpoint
(https://mlflow.org/docs/3.18.0/self-hosting/security/basic-http-auth): a new `MLFLOW_AUTH_ADMIN_PASSWORD` changes
nothing once your login exists.

### 6. Give each tester an access code (the notes' step 6)

1. Choose a code and a label for each tester, such as `{"<a code>": "tester 1", "<another code>": "tester 2"}`.
2. On `cafe-agent`'s Environment page, set `CAFE_ACCESS_CODES` to that text, and save with **Save and deploy**. With
   Save only, Render keeps the new value without using it, so a code you take out still lets its tester in until the
   next deploy. The agent reads the codes only as it starts, and a deploy ends every open conversation, so change the
   codes when no conversation is open (step 7).
3. If the text is not a valid list of codes, the agent refuses to start, so the new deploy fails and the one before
   goes on serving with the old codes (https://render.com/docs/deploys#deploy-steps): the deploy's log names the
   setting. Fix the text and deploy again.
4. Give each tester their code.

### 7. Deploy again only when no conversation is open (the notes' step 7)

A deploy or a restart of `cafe-agent` ends every open conversation (AD-6). Render does not deploy it by itself at
each commit (`autoDeployTrigger: "off"`), so it deploys only when you click Manual Deploy, save a setting with a
deploy, or push a change to `render.yaml` on the branch chosen in step 3, which Render applies to the services it changes. Do each of these
only when no tester is in a conversation.

### 8. Delete the round's data 90 days after it ends (the notes' step 8)

The testers are told that their conversations are deleted 90 days after the test ends (D10). The traces and the
bookings hold their names and words.

1. When the round ends, record the date it ended where you will see it 90 days later, such as in your calendar with
   a reminder. The date is yours to record: nothing in the deployment keeps it.
2. On the 90th day after it, in your terminal, from this folder of the repository, run:

   ```
   DATABASE_URL='<the External Database URL>' CAFE_TRACING_URI='<the MLflow server's onrender.com address>' \
       uv run python delete_round.py
   ```

   with the External Database URL of step 4. It asks for the password of your MLflow login, `owner`, then deletes,
   and says what it deleted in each place:
   - every trace on the MLflow server, with its spans, from MLflow's database;
   - the copy of each trace that the MLflow server also keeps in its own files and never reads (`mlflow_server.py`),
     which otherwise stays until its next deploy or restart;
   - every hold and reservation in the café's database, with the ids of the holds that were released or lapsed.
3. Run it once more: it deletes nothing and says `Nothing to delete:`. If a run stops on an error, run it again once
   the error is put right; it goes on from what is left.

It deletes everything the MLflow server and the café's database hold, of every date, as both serve this round alone:
run it only while no later round has started on them. It keeps the logins, the café's 5 tables and the day's spend.

## Changes from the notes' order

1. **The API key (the notes' step 3) comes before the Blueprint (step 2).** Render asks for the value of each secret
   setting while it creates the Blueprint, and takes a value from the Blueprint only then; a secret added later is
   set by hand on the service's Environment page (https://render.com/docs/blueprint-spec#prompting-for-secret-values,
   https://render.com/docs/infrastructure-as-code#providing-secret-values). Neither page requires the key at that
   prompt; this guide makes it first so that you enter it there, within step 3, with the access codes (set to `{}`
   there) and the MLflow logins, rather than later by hand.
2. **The first deploy (the notes' step 7) happens within step 3.** Deploy Blueprint creates the services and starts
   deploying them at once (https://render.com/docs/infrastructure-as-code#setup). Both fail until step 4. `mlflow
   server` keeps its data in the database its backend store URI names
   (https://mlflow.org/docs/3.18.0/self-hosting/architecture/backend-store); MLflow 3.18 makes its tables there but
   not the database itself, which is made with `CREATE DATABASE` on the Render instance
   (https://render.com/docs/postgresql-creating-connecting#adding-multiple-databases-to-a-single-instance), the
   setup's work. The agent service starts only when the MLflow server answers (serve.py). A failed deploy leaves the
   service as it was (https://render.com/docs/deploys#deploy-steps), so step 4 deploys both again once the database
   exists.
3. **The setup (the notes' step 5) comes before the MLflow logins (step 4).** The logins are made on a running MLflow
   server: MLflow 3.18 makes its admin user the first time the server starts with its login turned on, and each
   further user through that server, at its `/signup` page or its users endpoint
   (https://mlflow.org/docs/3.18.0/self-hosting/security/basic-http-auth). The server runs only once the setup has
   made its database, as item 2 says: it keeps its data in the database its backend store URI names
   (https://mlflow.org/docs/3.18.0/self-hosting/architecture/backend-store), which the setup makes with `CREATE
   DATABASE` (https://render.com/docs/postgresql-creating-connecting#adding-multiple-databases-to-a-single-instance).
   The order of step 6 after both holds.

"""The deployment on Render (architecture notes, AD-6, AD-8): render.yaml, the Blueprint, against the settings the
agent service and the MLflow server read; and the one-time setup of the café's database (setup_database.py), run on a
throwaway Postgres server of the test's own (AD-4). No API call, and no Render account."""
import configparser
import io
import os
import re
import shlex
import sys
import tomllib
from pathlib import Path

import mlflow.environment_variables as mlflow_settings
import psycopg
import pytest
import yaml
from psycopg.conninfo import make_conninfo

import mlflow_server
import serve
import setup_database
import throwaway_store
from cafe_agent import booking_system
from cafe_agent.booking_system import FIRST_TABLES, create_store
from cafe_agent.conversation import MODEL
from cafe_agent.spending import Prices

HERE = Path(__file__).resolve().parent.parent
BLUEPRINT = HERE / "render.yaml"
RENDER_BUILD = {"PYTHON_VERSION"}  # read by Render's build, not by the service
ANTHROPIC_KEY = "ANTHROPIC_API_KEY"  # read by the Anthropic SDK (test below)
# Read by MLflow's client in the agent service: its login to the MLflow server (task 196), and no usage telemetry
MLFLOW_CLIENT = {mlflow_settings.MLFLOW_TRACKING_USERNAME.name, mlflow_settings.MLFLOW_TRACKING_PASSWORD.name,
                 mlflow_settings.MLFLOW_DISABLE_TELEMETRY.name}
# What the agent service reads: serve.py's own settings, the SDK's and MLflow's. PORT is Render's, set on every web
# service, so the file does not name it.
AGENT_READS = {serve.DATABASE, serve.TRACING, serve.ACCESS_CODES, serve.PRICES, ANTHROPIC_KEY} | MLFLOW_CLIENT
# What the MLflow server reads beyond Render's own: mlflow_server.py's setting, its login's (task 196) and telemetry's
MLFLOW_READS = {mlflow_server.CAFE_DATABASE, mlflow_settings.MLFLOW_AUTH_ADMIN_PASSWORD.name,
                mlflow_settings.MLFLOW_DISABLE_TELEMETRY.name}
SECRETS = {"cafe-agent": {ANTHROPIC_KEY, serve.ACCESS_CODES, mlflow_settings.MLFLOW_TRACKING_PASSWORD.name},
           "cafe-mlflow": {mlflow_settings.MLFLOW_AUTH_ADMIN_PASSWORD.name}}
# A value for each setting Render fills in or the owner enters, as serve.main reads it at its start
STAND_INS = {serve.DATABASE: "postgresql://cafe:secret@cafe-db/cafe", serve.TRACING: "https://cafe-mlflow.test",
             serve.ACCESS_CODES: "{}", ANTHROPIC_KEY: "sk-ant-stand-in",
             mlflow_settings.MLFLOW_TRACKING_USERNAME.name: "cafe-agent",
             mlflow_settings.MLFLOW_TRACKING_PASSWORD.name: "stand-in"}


def blueprint():
    return yaml.safe_load(BLUEPRINT.read_text(encoding="utf-8"))


def service(name):
    [found] = [s for s in blueprint()["services"] if s["name"] == name]
    return found


def settings(name):
    """The settings the file gives the service, by name."""
    return {setting["key"]: setting for setting in service(name)["envVars"]}


class RecordedEnviron(dict):
    """An environment that records the name of each setting read from it, in read, and in read_by_cafe those that this
    folder's own code reads, not a package installed in its .venv."""

    def __init__(self, values):
        super().__init__(values)
        self.read, self.read_by_cafe = set(), set()

    def _record(self, key):
        self.read.add(key)
        reader = Path(sys._getframe(2).f_globals.get("__file__") or "/")  # the code that called get, [] or in
        if reader.is_relative_to(HERE) and ".venv" not in reader.relative_to(HERE).parts:
            self.read_by_cafe.add(key)

    def get(self, key, default=None):
        self._record(key)
        return super().get(key, default)

    def __getitem__(self, key):
        self._record(key)
        return super().__getitem__(key)

    def __contains__(self, key):
        self._record(key)
        return super().__contains__(key)


def test_agent_service_is_given_exactly_the_settings_it_reads():
    """Should give the agent service each setting it reads, and no other beside Render's build setting, so a setting
    the file names and one the service reads cannot differ."""
    assert set(settings("cafe-agent")) - RENDER_BUILD == AGENT_READS


def test_mlflow_server_is_given_exactly_the_settings_it_reads():
    """Should give the MLflow service each setting it reads beside Render's own, and no other."""
    assert set(settings("cafe-mlflow")) - RENDER_BUILD == MLFLOW_READS


def test_agent_service_starts_with_the_deployment_files_settings_and_reads_each_of_its_own(monkeypatch):
    """Should start serve.py's service with only the settings the file gives it, each value the file holds as it is
    written there, the prices included, and the others as Render or the owner fill them in; and the service should
    read each of serve.py's settings and the SDK's key among them, and read no setting of its own, whatever its name,
    that the file lacks, beside Render's PORT."""
    given = {name: setting.get("value", STAND_INS.get(name)) for name, setting in settings("cafe-agent").items()}
    environ = RecordedEnviron(given)
    started = []
    monkeypatch.setattr(os, "environ", environ)
    monkeypatch.setattr(serve.signal, "signal", lambda signum, handler: None)
    monkeypatch.setattr(serve.urllib.request, "urlopen", lambda url, timeout: io.BytesIO())  # the MLflow server answers
    monkeypatch.setattr(serve, "serve", lambda service, host, port: started.append((host, port)))
    serve.main()  # exits, naming the setting, when one it needs is missing or does not parse
    assert started == [(serve.EVERY_INTERFACE, serve.DEFAULT_PORT)]
    assert environ.read >= {serve.DATABASE, serve.TRACING, serve.ACCESS_CODES, serve.PRICES, ANTHROPIC_KEY}
    assert environ.read_by_cafe <= set(given) | {serve.PORT}


def test_file_gives_the_model_prices_of_the_agents_model():
    """Should hold prices that parse, and name the model they are the prices of as the agent's model, so a change of
    model shows here, where the prices must change with it."""
    Prices.parse(settings("cafe-agent")[serve.PRICES]["value"])
    assert re.search(rf"prices of the café agent's model, {re.escape(MODEL)},", BLUEPRINT.read_text(encoding="utf-8"))


def test_each_secret_is_a_setting_the_owner_enters_with_no_value_in_the_file():
    """Should name the Claude API key, the access codes and the MLflow passwords as settings Render asks the owner
    for, with no value in the file."""
    for name, secrets in SECRETS.items():
        for secret in secrets:
            assert settings(name)[secret] == {"key": secret, "sync": False}


def test_agent_service_is_one_process_on_the_render_database_deployed_only_by_hand():
    """Should run one instance of serve.py on the Render database's connection URL, and deploy only when the owner
    does, so no commit ends the testers' open conversations (AD-6)."""
    agent = service("cafe-agent")
    assert agent["numInstances"] == 1 and agent["autoDeployTrigger"] == "off"
    assert agent["startCommand"].endswith("python serve.py")
    assert settings("cafe-agent")[serve.DATABASE]["fromDatabase"] == {"name": "cafe-db", "property": "connectionString"}


def test_postgres_and_services_share_one_region_and_name_a_postgres_version():
    """Should name the Postgres major version, and put the database and both services in one region, from which the
    services reach the database by its internal URL."""
    [database] = blueprint()["databases"]
    assert database["postgresMajorVersion"] == "18"
    assert {database["region"]} == {s["region"] for s in blueprint()["services"]}


def test_mlflow_server_is_the_mlflow_version_the_agent_records_with_and_has_no_disk():
    """Should install the MLflow server, with its login's packages, at the version of the MLflow client this folder's
    lock pins, and give it no disk, since MLflow keeps every span of a trace and every login in its database (R9,
    runs/task-195-r9.txt; runs/task-196-logins.txt)."""
    lock = tomllib.loads((HERE / "uv.lock").read_text(encoding="utf-8"))
    [client] = [p["version"] for p in lock["package"] if p["name"] == "mlflow-tracing"]
    mlflow = service("cafe-mlflow")
    assert f"mlflow[auth]=={client}" in shlex.split(mlflow["buildCommand"])
    assert "disk" not in mlflow


def test_mlflow_server_starts_on_its_own_database_of_the_cafes_server_for_its_host_name_alone_with_its_login():
    """Should start MLflow on Render's port with its backend store the database setup_database.py makes, on the
    server of the café's database, accept requests for the service's own host name, and run MLflow's login."""
    command = mlflow_server.command({"PORT": "10000", "CAFE_DATABASE_URL": "postgresql://cafe:secret@dpg-1-a/cafe",
                                     "RENDER_EXTERNAL_HOSTNAME": "cafe-mlflow.onrender.com"})
    assert command[1:4] == ["-m", "mlflow", "server"]
    options = dict(zip(command[4::2], command[5::2]))
    assert options == {"--host": "0.0.0.0", "--port": "10000", "--workers": "1",
                       "--backend-store-uri": "postgresql://cafe:secret@dpg-1-a/mlflow",
                       "--allowed-hosts": "cafe-mlflow.onrender.com", "--app-name": "basic-auth"}


def test_mlflow_login_keeps_its_logins_in_mlflows_database_with_the_owner_as_its_admin():
    """Should give MLflow's login a configuration, in a file only this user reads, that keeps the logins in MLflow's
    own database, as MLflow reads the file, a % of the database's password included; make the owner's login its
    admin; give every other login EDIT; and set a secret key of its own at each start."""
    password = "se%cr%25et"  # a % in the URL, as when a password's character is escaped
    environ = {"CAFE_DATABASE_URL": f"postgresql://cafe:{password}@dpg-1-a/cafe"}
    first, second = mlflow_server.environment(environ), mlflow_server.environment(environ)
    try:
        path = Path(first[mlflow_settings.MLFLOW_AUTH_CONFIG_PATH.name])
        assert path.stat().st_mode & 0o777 == 0o600
        config = configparser.ConfigParser()
        config.read(path)
        assert dict(config["mlflow"]) == {"default_permission": "EDIT", "admin_username": mlflow_server.OWNER,
                                          "database_uri": f"postgresql://cafe:{password}@dpg-1-a/mlflow"}
        assert first[mlflow_settings.MLFLOW_FLASK_SERVER_SECRET_KEY.name] != \
            second[mlflow_settings.MLFLOW_FLASK_SERVER_SECRET_KEY.name]
        assert {k: v for k, v in first.items() if k in environ} == environ
    finally:
        for made in (first, second):
            os.unlink(made[mlflow_settings.MLFLOW_AUTH_CONFIG_PATH.name])


def test_guide_lists_each_of_the_owners_eight_steps_once_and_the_cost_of_each_plan_the_file_names():
    """Should give each of the owner's steps 1 to 8 of task 195's notes a step of the guide, and price each plan and
    the database's storage size the file names, so a change of either in the file shows in the guide's cost."""
    guide = (HERE / "DEPLOY.md").read_text(encoding="utf-8")
    steps = re.findall(r"^### \d\. .*\(the notes' step (\d)", guide, flags=re.MULTILINE)
    assert sorted(steps) == [str(n) for n in range(1, 9)]
    for plan in {s["plan"] for s in blueprint()["services"] + blueprint()["databases"]}:
        assert re.search(rf"^\| .* \| `{re.escape(plan)}` ", guide, flags=re.MULTILINE), plan
    [database] = blueprint()["databases"]
    assert re.search(rf"^\| Its storage \| {database['diskSizeGB']} GB at ", guide, flags=re.MULTILINE)


@pytest.fixture
def server(server_temp):
    """A throwaway Postgres server of this test's own, holding the database cafe, as a Render instance holds the
    database its Blueprint names."""
    with throwaway_store.server() as postgres:
        with psycopg.connect(postgres.conninfo("postgres"), autocommit=True) as conn:
            conn.execute("CREATE DATABASE cafe")
        yield postgres


def state(conninfo):
    """What the setup can make or change on the server of the database at conninfo: its databases, the database's
    extensions, schemas, tables and the rows of its table list and of the day's spend."""
    with psycopg.connect(conninfo) as conn:
        def column(query):
            return sorted(conn.execute(query).fetchall())
        return {"databases": column("SELECT datname FROM pg_database"),
                "extensions": column("SELECT extname FROM pg_extension"),
                "schemas": column("SELECT nspname FROM pg_namespace"),
                "tables": column("SELECT schemaname, tablename FROM pg_tables WHERE schemaname = 'public'"),
                "cafe tables": column("SELECT number, seats FROM cafe_table"),
                "day spend": column("SELECT day, usd FROM day_spend")}


def test_setup_makes_the_store_the_spend_table_and_mlflows_database_once_and_its_second_run_changes_nothing(server):
    """Should make btree_gist, the booking system's store with the café's tables, the table of the day's spend and
    MLflow's database, and pass the R8 check with the server's version; run again, change nothing, say so, and pass
    the check again; and leave no schema of the check behind."""
    conninfo, said = server.conninfo("cafe"), []
    assert setup_database.setup(conninfo, said.append)
    made = state(conninfo)
    assert said[:4] == ["The extension btree_gist: made.", "The booking system's store: made, with the café's 5 tables.",
                        "The table of the day's spend: made.", "MLflow's database mlflow: made."]
    assert re.fullmatch(r"R8 check on PostgreSQL \d+\.\d+.*: passed\. .*", said[4])
    assert ("mlflow",) in made["databases"] and ("btree_gist",) in made["extensions"]
    assert made["cafe tables"] == list(FIRST_TABLES) and made["day spend"] == []
    assert not [s for (s,) in made["schemas"] if s.startswith(setup_database.CHECK_SCHEMA_PREFIX)]

    said.clear()
    assert setup_database.setup(conninfo, said.append)
    assert said[:5] == ["The extension btree_gist: there already.", "The booking system's store: there already.",
                        "The table of the day's spend: there already.", "MLflow's database mlflow: there already.",
                        "The setup changed nothing: everything it makes was there already."]
    assert said[5].startswith("R8 check on PostgreSQL") and ": passed." in said[5]
    assert state(conninfo) == made


def test_setup_stops_naming_btree_gist_when_the_server_refuses_it_and_makes_nothing_else(server):
    """Should stop, naming btree_gist and with the server's answer, before making anything else, when the server
    refuses the extension, as it refuses a user without the right to create one in the database."""
    with psycopg.connect(server.conninfo("postgres"), autocommit=True) as conn:
        conn.execute("CREATE ROLE visitor LOGIN")
    visitor = make_conninfo(server.conninfo("cafe"), user="visitor")
    with pytest.raises(SystemExit) as stopped:
        setup_database.setup(visitor, lambda line: None)
    assert "btree_gist" in str(stopped.value) and "permission denied" in str(stopped.value)
    with psycopg.connect(server.conninfo("cafe")) as conn:
        assert conn.execute("SELECT to_regclass('cafe_table'), to_regclass('day_spend')").fetchone() == (None, None)
        assert not conn.execute("SELECT 1 FROM pg_database WHERE datname = 'mlflow'").fetchone()


def test_setup_writes_the_table_list_of_a_store_made_without_one(server):
    """Should give a store whose schema was made without its table list, as when the setup's connection was lost in
    between, the café's tables, and say so."""
    conninfo, said = server.conninfo("cafe"), []
    create_store(conninfo, tables=())
    setup_database.setup(conninfo, said.append)
    assert said[1] == "The booking system's store: there already, without its table list, which is now written."
    assert state(conninfo)["cafe tables"] == list(FIRST_TABLES)


def test_r8_check_fails_on_a_store_that_lets_two_connections_hold_one_table_for_overlapping_times(server, monkeypatch):
    """Should fail the R8 check, and the setup, saying no tester gets a code, when the store does not refuse a second
    hold of a table for overlapping times, as without its exclusion constraint; and drop the check's schema."""
    no_constraint = re.sub(r",\n\s*EXCLUDE USING gist .*\n", "\n", booking_system.SCHEMA)
    assert no_constraint != booking_system.SCHEMA
    monkeypatch.setattr(booking_system, "SCHEMA", no_constraint)
    said = []
    assert not setup_database.setup(server.conninfo("cafe"), said.append)
    assert re.fullmatch(r"R8 check on PostgreSQL .*: FAILED\. The second connection held the table while the first's "
                        r"hold of it was not committed\. Give no tester an access code\.", said[-1])
    schemas = state(server.conninfo("cafe"))["schemas"]
    assert not [s for (s,) in schemas if s.startswith(setup_database.CHECK_SCHEMA_PREFIX)]


def test_setup_runs_on_the_database_its_setting_names_and_exits_1_when_the_check_fails(server, monkeypatch):
    """Should run on the database DATABASE_URL names, the agent service's setting, exit 0 when the check passes and 1
    when it fails, and refuse to run without the setting."""
    monkeypatch.setenv(serve.DATABASE, server.conninfo("cafe"))
    with pytest.raises(SystemExit) as ran:
        setup_database.main()
    assert ran.value.code == 0
    monkeypatch.setattr(setup_database, "check", lambda conninfo: "Stand-in failure.")
    with pytest.raises(SystemExit) as ran:
        setup_database.main()
    assert ran.value.code == 1
    monkeypatch.delenv(serve.DATABASE)
    with pytest.raises(SystemExit) as refused:
        setup_database.main()
    assert serve.DATABASE in str(refused.value)


def test_anthropic_sdk_reads_its_key_from_the_setting_the_file_names(monkeypatch):
    """Should be the setting the Anthropic SDK takes the Claude API key from."""
    import anthropic
    monkeypatch.setenv(ANTHROPIC_KEY, "sk-ant-stand-in")
    assert anthropic.Anthropic().api_key == "sk-ant-stand-in"

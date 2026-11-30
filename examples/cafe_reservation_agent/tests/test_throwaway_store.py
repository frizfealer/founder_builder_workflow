"""Where the throwaway Postgres server finds initdb and pg_ctl, and whom it runs them as (task 149), shown by the
commands throwaway_store.server() builds: the commands are recorded rather than run, and the machine's PATH, its
packaged Postgres folders, the process's user id and the machine's users are faked, since the owner's Mac has no
packaged Postgres and does not run the tests as root. tests/test_booking_system.py starts the real server."""
import re
import tempfile
from pathlib import Path
from types import SimpleNamespace

import pytest

import throwaway_store


@pytest.fixture
def ran(monkeypatch, tmp_path):
    """The commands server() runs, recorded and not run, with the work it does on the started server skipped; the
    server's folder is made under tmp_path/temp and its socket's under tmp_path/sockets, PATH holds only
    tmp_path/path, and PACKAGED is tmp_path/postgresql, so the machine's own Postgres is never found. The process runs
    as an ordinary user until a test says otherwise."""
    commands = []
    monkeypatch.setattr(throwaway_store, "_run", lambda command, log=None: commands.append(command))
    monkeypatch.setattr(throwaway_store.Server, "_admin", lambda self, statement: None)
    (tmp_path / "temp").mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path / "temp"))
    (tmp_path / "sockets").mkdir()
    monkeypatch.setattr(throwaway_store, "SOCKETS", tmp_path / "sockets")
    (tmp_path / "path").mkdir()
    monkeypatch.setenv("PATH", str(tmp_path / "path"))
    monkeypatch.setattr(throwaway_store, "PACKAGED", tmp_path / "postgresql")
    monkeypatch.setattr(throwaway_store.os, "getuid", lambda: 501)
    return commands


def programs(folder, *names, script=""):
    """folder, holding an executable of each name, which runs script."""
    folder.mkdir(parents=True, exist_ok=True)
    for name in names:
        (folder / name).write_text(f"#!/bin/sh\n{script}\n")
        (folder / name).chmod(0o755)
    return folder


def commands_of_today(initdb, pg_ctl, data, sockets):
    """The commands server() runs, those of before task 149 but for the socket in place of a TCP port (task 148),
    with initdb and pg_ctl run by these words."""
    return [[initdb, "-D", str(data), "-U", "postgres", "-A", "trust", "-E", "UTF8", "--no-locale"],
            [pg_ctl, "-D", str(data), "-l", str(data.parent / "server.log"), "-w", "-o",
             f"-p 5432 -c listen_addresses='' -c unix_socket_directories={sockets}", "start"],
            [pg_ctl, "-D", str(data), "-m", "immediate", "-w", "stop"]]


def data_folder(commands, tmp_path):
    """The data folder the commands name, checked to be in a folder of the server's own under tmp_path/temp."""
    data = Path(commands[0][commands[0].index("-D") + 1])
    assert data.name == "data" and data.parent.parent == tmp_path / "temp"
    assert data.parent.name.startswith("cafe-postgres-")
    return data


def socket_folder(commands, tmp_path):
    """The folder of the server's socket that the start command names, checked to be a folder of the server's own
    under tmp_path/sockets."""
    sockets = Path(re.search(r"unix_socket_directories=(\S+)", commands[1][commands[1].index("-o") + 1]).group(1))
    assert sockets.parent == tmp_path / "sockets" and sockets.name.startswith("cafe-pg-")
    return sockets


def test_server_on_path_runs_the_commands_of_today(ran, tmp_path, monkeypatch):
    """Should run initdb and pg_ctl by name, as before task 149, when both are on PATH and the process is not root,
    giving the folders to no one, even when a packaged Postgres is there too."""
    programs(tmp_path / "path", "initdb", "pg_ctl")
    programs(tmp_path / "postgresql" / "16" / "bin", "initdb", "pg_ctl")
    chowned = []
    monkeypatch.setattr(throwaway_store.os, "chown", lambda *given: chowned.append(given))
    with throwaway_store.server():
        pass
    assert ran == commands_of_today("initdb", "pg_ctl", data_folder(ran, tmp_path), socket_folder(ran, tmp_path))
    assert chowned == []


def test_server_off_path_runs_the_binaries_of_the_newest_packaged_postgres(ran, tmp_path):
    """Should run initdb and pg_ctl from the newest PACKAGED/<version>/bin by version number, 16 before 9.6, when
    they are not on PATH and no pg_config is."""
    programs(tmp_path / "postgresql" / "9.6" / "bin", "initdb", "pg_ctl")
    newest = programs(tmp_path / "postgresql" / "16" / "bin", "initdb", "pg_ctl")
    with throwaway_store.server():
        pass
    assert ran == commands_of_today(str(newest / "initdb"), str(newest / "pg_ctl"), data_folder(ran, tmp_path),
                                    socket_folder(ran, tmp_path))


def test_server_off_path_runs_the_binaries_in_pg_configs_bindir(ran, tmp_path):
    """Should run initdb and pg_ctl from the folder pg_config --bindir names, before a packaged one, when they are not
    on PATH and pg_config is."""
    bindir = programs(tmp_path / "pgsql" / "bin", "initdb", "pg_ctl")
    programs(tmp_path / "path", "pg_config", script=f"echo {bindir}")
    programs(tmp_path / "postgresql" / "16" / "bin", "initdb", "pg_ctl")
    with throwaway_store.server():
        pass
    assert ran == commands_of_today(str(bindir / "initdb"), str(bindir / "pg_ctl"), data_folder(ran, tmp_path),
                                    socket_folder(ran, tmp_path))


def test_server_without_the_binaries_names_every_place_it_looked(ran, tmp_path):
    """Should raise MissingBinaries naming initdb and pg_ctl, PATH, pg_config's bindir and the packaged folders when
    none holds both, and make no folder."""
    empty = tmp_path / "pgsql" / "bin"
    empty.mkdir(parents=True)
    programs(tmp_path / "path", "pg_config", script=f"echo {empty}")
    with pytest.raises(throwaway_store.MissingBinaries) as raised:
        with throwaway_store.server():
            pass
    assert str(raised.value) == (f"the throwaway Postgres server needs initdb, pg_ctl, not found together on PATH, in "
                                 f"{empty}, {tmp_path / 'postgresql' / '*' / 'bin'}: install Postgres or put its bin "
                                 "folder on PATH")
    assert (ran, list((tmp_path / "temp").iterdir()), list((tmp_path / "sockets").iterdir())) == ([], [], [])


def test_server_without_both_binaries_in_the_packaged_folder_names_it(ran, tmp_path):
    """Should raise MissingBinaries naming PATH and the newest packaged folder when that folder lacks pg_ctl, initdb
    is on PATH and no pg_config is."""
    programs(tmp_path / "path", "initdb")
    newest = programs(tmp_path / "postgresql" / "16" / "bin", "initdb")
    with pytest.raises(throwaway_store.MissingBinaries, match=f"not found together on PATH, in {newest}: install"):
        with throwaway_store.server():
            pass


@pytest.fixture
def root(ran, monkeypatch, tmp_path):
    """The process runs as root, the machine has SERVER_USER as user 102 of group 104 and runuser in tmp_path/sbin,
    its only SBIN folder, off PATH, and the folders given to a user are recorded and not given."""
    chowned = []
    monkeypatch.setattr(throwaway_store.os, "getuid", lambda: 0)
    monkeypatch.setattr(throwaway_store, "SBIN", (str(programs(tmp_path / "sbin", "runuser")),))
    monkeypatch.setattr(throwaway_store.pwd, "getpwnam", {"postgres": SimpleNamespace(pw_uid=102, pw_gid=104)}.get)
    monkeypatch.setattr(throwaway_store.os, "chown", lambda *given: chowned.append(given))
    return chowned


def test_server_as_root_runs_initdb_and_pg_ctl_as_the_server_user(ran, root, tmp_path):
    """Should run each command of today as SERVER_USER, postgres, by the runuser in SBIN, and give the server's folder
    and its socket's to that user, when the process is root: a Claude Code cloud session, with the binaries packaged
    and runuser both off PATH."""
    packaged = programs(tmp_path / "postgresql" / "16" / "bin", "initdb", "pg_ctl")
    with throwaway_store.server():
        pass
    data, sockets = data_folder(ran, tmp_path), socket_folder(ran, tmp_path)
    assert ran == [[str(tmp_path / "sbin" / "runuser"), "-u", "postgres", "--", *command]
                   for command in commands_of_today(str(packaged / "initdb"), str(packaged / "pg_ctl"), data, sockets)]
    assert root == [(data.parent, 102, 104), (sockets, 102, 104)]


def test_server_as_root_without_the_server_user_fails_naming_it(ran, root, tmp_path, monkeypatch):
    """Should fail naming the user postgres, running nothing and leaving no folder, when the process is root and the
    machine has no such user."""
    def no_such_user(name):
        raise KeyError(f"getpwnam(): name not found: {name!r}")
    monkeypatch.setattr(throwaway_store.pwd, "getpwnam", no_such_user)
    programs(tmp_path / "path", "initdb", "pg_ctl")
    with pytest.raises(RuntimeError, match="as the user postgres, which this machine does not have"):
        with throwaway_store.server():
            pass
    assert (ran, root, list((tmp_path / "temp").iterdir()), list((tmp_path / "sockets").iterdir())) == ([], [], [], [])

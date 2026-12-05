"""How the throwaway MLflow server is stopped (task 196): its process group's leader, uv's process, can have ended and
not yet been reaped when the stop looks at the group, which on macOS makes killpg answer EPERM rather than ESRCH. The
groups here are small shell commands, standing in for uv and the MLflow server it starts; tests/test_round_deletion.py
starts the real server."""
import subprocess
import time

import throwaway_mlflow


def ended_unreaped(command):
    """A process started in a group of its own, as throwaway_mlflow.server() starts uv, waited for until it has ended
    but left unreaped, with what it wrote."""
    process = subprocess.Popen(command, start_new_session=True, stdout=subprocess.PIPE, text=True)
    written = process.stdout.read()
    deadline = time.monotonic() + 10
    while state(process.pid) != "Z":  # macOS has no os.waitid, which could wait without reaping
        assert time.monotonic() < deadline, f"the process {process.pid} has not ended"
        time.sleep(0.05)
    return process, written


def state(pid):
    """The letter of the process's state as ps gives it, Z for one that has ended and is not yet reaped, whatever flags
    ps adds after it (Linux adds s for a session leader, Zs); empty for none."""
    return subprocess.run(["ps", "-o", "stat=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()[:1]


def test_stop_ends_with_group_whose_leader_ended_unreaped():
    """Should end, and reap the leader, when the group's only process has ended but is not yet reaped."""
    process, _ = ended_unreaped(["true"])

    throwaway_mlflow._stop(process)

    assert process.returncode == 0


def test_stop_ends_group_member_that_outlives_its_ended_leader():
    """Should leave no process of the group running when one outlives the group's ended, unreaped leader, as MLflow's
    server can outlive uv's process."""
    process, written = ended_unreaped(["sh", "-c", "sleep 60 >/dev/null & echo $!"])
    member = int(written)

    throwaway_mlflow._stop(process)

    assert state(member) in ("", "Z"), f"the group's process {member} is still running"

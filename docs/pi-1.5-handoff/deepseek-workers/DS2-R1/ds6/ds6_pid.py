"""DS6-R1 process identity and verified cleanup.

A numeric pid file is never trusted on its own: before any kill the /proc identity is
re-read and must match the recorded start tick, app uid, command line, workspace path and
this run's nonce. Unknown ownership is reported, never killed.
"""
import json
import shlex
import time

from ds6_common import Blocked, InputRejected, save_json, sha256_bytes


def _proc_stat(dev, pid):
    raw = dev.run_as("cat /proc/%d/stat 2>/dev/null || true" % pid).stdout.decode(
        "utf-8", "replace"
    )
    if not raw.strip():
        return None
    text = raw.strip()
    rparen = text.rfind(")")
    if rparen < 0:
        return None
    fields = text[rparen + 2 :].split()
    # /proc/pid/stat fields after comm: state=3, ppid=4, ... starttime=22
    if len(fields) < 20:
        return None
    return {"starttime": fields[19], "ppid": fields[1]}


def read_identity(dev, pid):
    stat = _proc_stat(dev, pid)
    if stat is None:
        return None
    status = dev.run_as("cat /proc/%d/status 2>/dev/null || true" % pid).stdout.decode(
        "utf-8", "replace"
    )
    uid = None
    for line in status.splitlines():
        if line.startswith("Uid:"):
            parts = line.split()
            if len(parts) > 1:
                uid = parts[1]
            break
    cmdline_raw = dev.run_as("cat /proc/%d/cmdline 2>/dev/null || true" % pid).stdout
    cmdline = cmdline_raw.replace(b"\x00", b" ").decode("utf-8", "replace").strip()
    return {
        "pid": int(pid),
        "starttime": stat["starttime"],
        "ppid": stat["ppid"],
        "uid": uid,
        "cmdline": cmdline,
        "cmdlineSha256": sha256_bytes(cmdline.encode("utf-8")),
    }


def record_identity(dev, workspace, run, pid, app_uid, workspace_path):
    identity = read_identity(dev, pid)
    if identity is None:
        raise Blocked("cannot read /proc/%d identity; refusing to treat pid as owned" % pid)
    if identity["uid"] != app_uid:
        raise Blocked(
            "pid %d uid %r does not match app uid %r; not ours to manage"
            % (pid, identity["uid"], app_uid)
        )
    needed = [workspace_path, run["nonce"], run["run_id"]]
    missing = [token for token in needed if token not in identity["cmdline"]]
    if missing:
        raise Blocked(
            "pid %d command line does not carry this run's markers (missing %r)"
            % (pid, missing)
        )
    identity.update(
        {
            "classification": "FACT",
            "runId": run["run_id"],
            "nonce": run["nonce"],
            "workspace": workspace_path,
            "appUid": app_uid,
            "recordedAt": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        }
    )
    payload = (json.dumps(identity, sort_keys=True) + "\n").encode("utf-8")
    dev.run_as("cat > %s/.engine-identity.json" % shlex.quote(workspace), stdin=payload)
    return identity


def _load_identity(dev, workspace):
    raw = dev.run_as("cat %s/.engine-identity.json 2>/dev/null || true" % shlex.quote(workspace)).stdout
    try:
        return json.loads(raw or b"{}")
    except ValueError:
        return {}


def verified_kill(dev, workspace, run, app_uid):
    record = _load_identity(dev, workspace)
    if record.get("runId") != run["run_id"] or record.get("nonce") != run["nonce"]:
        return {
            "killed": False,
            "verdict": "UNKNOWN",
            "reason": "identity record belongs to another run; not killing",
        }
    pid = record.get("pid")
    if not isinstance(pid, int) or pid <= 1:
        return {"killed": False, "verdict": "UNKNOWN", "reason": "invalid pid in identity record"}
    current = read_identity(dev, pid)
    if current is None:
        return {
            "killed": False,
            "verdict": "PASS",
            "reason": "process already exited",
            "pid": pid,
        }
    mismatches = []
    if current["starttime"] != record.get("starttime"):
        mismatches.append("starttime")
    if current["uid"] != app_uid:
        mismatches.append("uid")
    for token in (record.get("workspace"), record.get("nonce"), run["run_id"]):
        if not token or token not in current["cmdline"]:
            mismatches.append("cmdline")
            break
    if mismatches:
        return {
            "killed": False,
            "verdict": "UNKNOWN",
            "reason": "pid identity mismatch (%s); reporting only, not killing"
            % ",".join(sorted(set(mismatches))),
            "pid": pid,
        }
    dev.run_as("kill -9 %d" % pid)
    deadline = time.time() + 5
    while time.time() < deadline:
        if read_identity(dev, pid) is None:
            return {"killed": True, "verdict": "PASS", "pid": pid, "confirmedGone": True}
        time.sleep(0.5)
    return {
        "killed": False,
        "verdict": "FAILED",
        "reason": "kill was issued but /proc/%d still exists" % pid,
        "pid": pid,
    }

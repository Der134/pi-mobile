"""Engine/app process identity from the device's own process table.

Hard rules (DS3-R1):
  - a ps failure, timeout, empty output or unparsable table is UNKNOWN, never "known";
  - a process is this App's engine only when it is a CHILD of the App's own pid and
    its executable/argv path belongs to the App's private directory (or its
    /data/app/<pkg>-* native lib dir) and names libnode/node - a bare "node" or
    "libnode" substring anywhere in ps output is NOT identity;
  - identity is (pid, /proc/<pid>/stat starttime, argv path); a restart must differ;
  - no argument or output from the user's session is stored - only process facts.
"""
from __future__ import annotations

import hashlib
import re

from .transport import now_iso

PS_ARGV = ["shell", "ps", "-A", "-o", "PID,PPID,NAME,ARGS"]
PS_FALLBACK_ARGV = ["shell", "ps", "-A"]
NODE_NAMES = ("libnode.so", "libnode", "node")
STAT_START_FIELD = 22


def _sha_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf8")).hexdigest()


def _int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def parse_ps(text: str, with_o: bool):
    """Parse a ps table into [{pid,ppid,name,args}] or raise ValueError."""
    rows = []
    lines = [line.strip() for line in str(text or "").splitlines() if line.strip()]
    if not lines:
        raise ValueError("ps output is empty")
    header = lines[0].split()
    if with_o:
        expected = ["PID", "PPID", "NAME", "ARGS"]
        if header[:4] != expected:
            raise ValueError("ps -o header is not PID,PPID,NAME,ARGS: %r" % header[:6])
        for line in lines[1:]:
            match = re.match(r"^\s*(\d+)\s+(\d+)\s+(\S+)\s+(.*)$", line)
            if not match:
                raise ValueError("ps -o row is not parseable: %r" % line[:80])
            rows.append({"pid": int(match.group(1)), "ppid": int(match.group(2)),
                         "name": match.group(3), "args": match.group(4)})
    else:
        # default toybox ps -A: USER PID PPID VSZ RSS WCHAN ADDR S NAME
        for line in lines[1:]:
            parts = line.split()
            if len(parts) < 8:
                raise ValueError("ps -A row is not parseable: %r" % line[:80])
            rows.append({"pid": int(parts[1]), "ppid": int(parts[2]),
                         "name": parts[7], "args": " ".join(parts[7:])})
    if not rows:
        raise ValueError("ps table has no process rows")
    return rows


def parse_proc_stat(text: str):
    """/proc/<pid>/stat -> (pid, comm, ppid, starttime); None when unparsable."""
    raw = str(text or "").strip()
    open_index = raw.find("(")
    close_index = raw.rfind(")")
    if open_index < 0 or close_index < open_index:
        return None
    try:
        pid = int(raw[:open_index].strip())
    except ValueError:
        return None
    comm = raw[open_index + 1:close_index]
    rest = raw[close_index + 2:].split()
    # rest[0] is stat field 3 (state); field N is rest[N - 3].
    if len(rest) < STAT_START_FIELD - 2:
        return None
    try:
        ppid = int(rest[1])
        starttime = int(rest[STAT_START_FIELD - 3])
    except (ValueError, IndexError):
        return None
    return {"pid": pid, "comm": comm, "ppid": ppid, "startTime": starttime}


def _read_proc(device, tag, pid, field):
    try:
        result = device._adb("%s-proc-%s-%s" % (tag, pid, field),
                             ["shell", "cat", "/proc/%d/%s" % (int(pid), field)],
                             allow_fail=True, timeout=15)
    except Exception as exc:  # noqa: BLE001 - transport failure is an unknown identity
        return None, repr(exc)
    if result.exit != 0 or not result.text().strip():
        return None, "exit=%r empty=%r" % (result.exit, not result.text().strip())
    return result.text(), None


def _owned_path(args: str, package: str) -> bool:
    """The argv path must belong to this App; substring matches are not accepted."""
    first = (args or "").split()[0] if (args or "").split() else ""
    if not first.startswith("/"):
        return False
    if first.startswith("/data/data/%s/" % package):
        return True
    if first.startswith("/data/app/") and package in first and "/lib/" in first:
        return True
    return False


def _watched_identity(device, tag, pid, rows, app_pid):
    """Explicit per-PID liveness probe for a process whose exit must be proven.

    The ps row is looked up for this exact PID (not merely for App children), and
    /proc/<pid>/stat plus /proc/<pid>/cmdline are read directly.  A process that is
    still alive - including one reparented away from the App - is reported alive.
    """
    row = next((r for r in rows if r["pid"] == int(pid)), None)
    stat_text, stat_error = _read_proc(device, tag, pid, "stat")
    stat = parse_proc_stat(stat_text) if stat_text else None
    cmdline, cmdline_error = _read_proc(device, tag, pid, "cmdline")
    argv0 = (cmdline or "").split("\x00")[0].strip() if cmdline else None
    ppid = stat["ppid"] if stat else (row["ppid"] if row else None)
    return {"pid": int(pid), "alive": bool(stat is not None or row is not None),
            "inPs": row is not None, "ppid": ppid,
            "startTime": stat["startTime"] if stat else None, "argv0": argv0,
            "name": row["name"] if row else None,
            "reparented": bool(row is not None and app_pid is not None
                               and ppid is not None and ppid != app_pid),
            "statError": stat_error, "cmdlineError": cmdline_error}


def snapshot(device, tag, package, watch_pids=()):
    """Return a fail-closed identity record for the App and its engine process.

    The full ps table is kept (row count, sha256 and per-row pid/ppid/name; argv only
    for the App/watch candidates).  Identity is (pid, /proc starttime, argv path), so a
    restart or a replace-in-place with the same pid but a new start time/argv is not
    the same process.  A ps failure, timeout, empty output or unparsable table is
    UNKNOWN, never known.
    """
    record = {"at": now_iso(), "package": package, "method": "ps+/proc",
              "known": False, "reason": None, "app": None, "engine": None,
              "decoyRejected": [], "ps": {}, "proc": {}, "watched": {}}
    text = None
    with_o = True
    try:
        result = device._adb(tag + "-ps", PS_ARGV, allow_fail=True, timeout=20)
        if result.exit != 0 or result.timed_out:
            fallback = device._adb(tag + "-ps-default", PS_FALLBACK_ARGV,
                                   allow_fail=True, timeout=20)
            if fallback.exit == 0 and not fallback.timed_out:
                text, with_o = fallback.text(), False
                record["ps"]["fallback"] = True
            else:
                record["reason"] = ("ps failed: exit=%r timed_out=%r fallbackExit=%r"
                                    % (result.exit, result.timed_out, fallback.exit))
                record["ps"].update({"exit": result.exit, "timedOut": result.timed_out,
                                     "fallbackExit": fallback.exit})
                return record
        else:
            text, with_o = result.text(), True
    except Exception as exc:  # noqa: BLE001 - transport failure means unknown
        record["reason"] = "ps transport error: %r" % (exc,)
        return record
    record["ps"].update({"argv": PS_ARGV if with_o else PS_FALLBACK_ARGV,
                         "exit": 0, "bytes": len(text.encode("utf8")),
                         "sha256": _sha_text(text)})
    try:
        rows = parse_ps(text, with_o)
    except ValueError as exc:
        record["reason"] = str(exc)
        return record
    record["ps"]["rows"] = len(rows)
    watch = []
    for value in watch_pids or ():
        try:
            watch.append(int(value))
        except (TypeError, ValueError):
            continue
    app_pids = {row["pid"] for row in rows
                if package in row["args"].split() or row["name"] == package}
    record["ps"]["table"] = [
        {"pid": row["pid"], "ppid": row["ppid"], "name": row["name"],
         "args": row["args"] if (row["pid"] in watch or row["pid"] in app_pids) else None}
        for row in rows]
    apps = [row for row in rows
            if package in row["args"].split() or row["name"] == package]
    if len(apps) != 1:
        record["reason"] = "expected exactly one App process, found %d" % len(apps)
        return record
    app = apps[0]
    stat_text, stat_error = _read_proc(device, tag, app["pid"], "stat")
    stat = parse_proc_stat(stat_text) if stat_text else None
    if stat is None:
        record["reason"] = ("App /proc/%d/stat is unreadable: %r" % (app["pid"], stat_error))
        return record
    cmdline, cmdline_error = _read_proc(device, tag, app["pid"], "cmdline")
    argv0 = (cmdline or "").split("\x00")[0].strip() if cmdline else ""
    if argv0 != package:
        record["reason"] = ("App process %d argv[0] %r is not the exact package %r"
                            % (app["pid"], argv0[:80], package))
        return record
    record["proc"]["app"] = {"pid": app["pid"], "ppid": stat["ppid"],
                             "startTime": stat["startTime"], "argv0": argv0}
    record["app"] = {"pid": app["pid"], "ppid": stat["ppid"],
                     "startTime": stat["startTime"], "name": app["name"]}
    candidates, rejected = [], []
    for row in rows:
        if row["ppid"] != app["pid"]:
            if any(name in row["name"] or name in (row["args"].split() or [""])[0]
                   for name in NODE_NAMES):
                rejected.append({"pid": row["pid"], "reason": "not a child of the App",
                                 "ppid": row["ppid"]})
            continue
        first = row["args"].split()[0] if row["args"].split() else ""
        name = first.rsplit("/", 1)[-1]
        if name not in NODE_NAMES:
            continue
        if not _owned_path(row["args"], package):
            rejected.append({"pid": row["pid"], "reason": "path is not owned by the App",
                             "ppid": row["ppid"]})
            continue
        candidates.append(row)
    record["decoyRejected"] = rejected
    for pid in watch:
        record["watched"][str(pid)] = _watched_identity(device, tag, pid, rows, app["pid"])
    if len(candidates) > 1:
        record["reason"] = "more than one owned engine child process (%d)" % len(candidates)
        return record
    if candidates:
        engine = candidates[0]
        engine_stat_text, engine_error = _read_proc(device, tag, engine["pid"], "stat")
        engine_stat = parse_proc_stat(engine_stat_text) if engine_stat_text else None
        if engine_stat is None:
            record["reason"] = ("engine /proc/%d/stat is unreadable: %r"
                                % (engine["pid"], engine_error))
            return record
        if engine_stat["ppid"] != app["pid"]:
            record["reason"] = ("engine %d parent is %d, not the App pid %d"
                                % (engine["pid"], engine_stat["ppid"], app["pid"]))
            return record
        engine_cmdline, _engine_cmdline_error = _read_proc(device, tag, engine["pid"],
                                                           "cmdline")
        engine_argv0 = (engine_cmdline or "").split("\x00")[0].strip() if engine_cmdline else ""
        record["proc"]["engine"] = {"pid": engine["pid"], "ppid": engine_stat["ppid"],
                                    "startTime": engine_stat["startTime"],
                                    "argv0": engine_argv0}
        record["engine"] = {"pid": engine["pid"], "ppid": app["pid"],
                            "startTime": engine_stat["startTime"],
                            "name": engine["name"],
                            "argv0": engine_argv0 or engine["args"].split()[0],
                            "generation": None}
    record["known"] = True
    return record

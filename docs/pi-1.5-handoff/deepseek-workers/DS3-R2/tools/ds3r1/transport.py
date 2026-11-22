"""Command transport: the only place that can touch a real subprocess.

Production uses SubprocessTransport.  Tests use ScriptedTransport, which never
imports adb semantics and records every requested argv so a test can prove that
no real device command was attempted (monkeypatched subprocess.run raises).
"""
from __future__ import annotations

import datetime
import subprocess
import uuid


def now_iso() -> str:
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec="milliseconds")


class RunResult:
    __slots__ = ("argv", "exit", "stdout", "stderr", "started_at", "finished_at", "timed_out", "run_id")

    def __init__(self, argv, exit_code, stdout=b"", stderr=b"", started_at=None, finished_at=None,
                 timed_out=False, run_id=None):
        self.argv = list(argv)
        self.exit = exit_code
        self.stdout = stdout or b""
        self.stderr = stderr or b""
        self.started_at = started_at or now_iso()
        self.finished_at = finished_at or now_iso()
        self.timed_out = timed_out
        self.run_id = run_id or uuid.uuid4().hex[:12]

    def text(self) -> str:
        return self.stdout.decode("utf8", "replace")


class Transport:
    def run(self, argv, timeout=60):
        raise NotImplementedError


class SubprocessTransport(Transport):
    def run(self, argv, timeout=60):
        started = now_iso()
        try:
            proc = subprocess.run(argv, capture_output=True, timeout=timeout)
            return RunResult(argv, proc.returncode, proc.stdout, proc.stderr, started,
                             now_iso(), False)
        except subprocess.TimeoutExpired as exc:
            return RunResult(argv, 124, exc.stdout or b"", (exc.stderr or b"") + b" [timeout]",
                             started, now_iso(), True)
        except OSError as exc:
            return RunResult(argv, 127, b"", str(exc).encode(), started, now_iso(), False)


class ScriptedTransport(Transport):
    """handler(argv) -> dict(exit, stdout, stderr, side_effect) or RunResult."""

    def __init__(self, handler):
        self.handler = handler
        self.calls = []

    def run(self, argv, timeout=60):
        self.calls.append(list(map(str, argv)))
        result = self.handler([str(x) for x in argv])
        if isinstance(result, RunResult):
            return result
        side = result.get("side_effect")
        if side is not None:
            side()
        return RunResult(argv, result.get("exit", 0),
                         result.get("stdout", b""), result.get("stderr", b""),
                         run_id=result.get("run_id"))

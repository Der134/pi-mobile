"""File-backed scripted transport for cross-process CLI tests (TEST ONLY).

The world spec/state is one JSON file: {"kind": "ds3r1-fake-world", "opts": {...},
"state": {...}}.  Every command rebuilds a FakeWorld from opts + saved state,
handles the argv, then saves state back, so a case can pause in one real process
and resume in another.  This adapter is selected only by the explicit
--fake-world CLI flag; runs using it are recorded with transport
fake-world:<path> and evidenceClass SIMULATED, so they can never pose as device
evidence.
"""
from __future__ import annotations

import json
import os
import tempfile

from .fakeworld import FakeWorld
from .transport import RunResult, Transport, now_iso

KIND = "ds3r1-fake-world"


class FileWorldTransport(Transport):
    def __init__(self, path, cfg):
        self.path = os.path.abspath(path)
        self.cfg = cfg
        spec = self._read()
        if spec.get("kind") not in (None, KIND):
            raise ValueError("not a ds3r1 fake-world file: %r" % spec.get("kind"))

    def _read(self) -> dict:
        if not os.path.exists(self.path):
            return {"kind": KIND, "opts": {}, "state": None}
        with open(self.path, encoding="utf8") as f:
            spec = json.load(f)
        if not isinstance(spec, dict):
            raise ValueError("fake-world file must be a JSON object: %s" % self.path)
        return spec

    def _write(self, spec: dict) -> None:
        directory = os.path.dirname(self.path)
        fd, tmp = tempfile.mkstemp(prefix=".world-", dir=directory)
        try:
            with os.fdopen(fd, "w", encoding="utf8", newline="\n") as f:
                json.dump(spec, f, ensure_ascii=False, indent=1, sort_keys=True)
            os.replace(tmp, self.path)
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)

    def run(self, argv, timeout=60):
        spec = self._read()
        opts = spec.get("opts") or {}
        world = FakeWorld(self.cfg, **opts)
        if isinstance(spec.get("state"), dict):
            world.load_state(spec["state"])
        result = world.handler([str(x) for x in argv])
        spec["kind"] = KIND
        spec["state"] = world.to_state()
        spec["updatedAt"] = now_iso()
        self._write(spec)
        if isinstance(result, RunResult):
            return result
        result = result or {}
        side = result.get("side_effect")
        if side is not None:
            side()
        return RunResult(argv, result.get("exit", 0), result.get("stdout", b""),
                         result.get("stderr", b""), run_id=result.get("run_id"))


def write_spec(path, opts=None, state=None) -> str:
    path = os.path.abspath(path)
    spec = {"kind": KIND, "opts": dict(opts or {}), "state": state}
    with open(path, "w", encoding="utf8", newline="\n") as f:
        json.dump(spec, f, ensure_ascii=False, indent=1, sort_keys=True)
    return path

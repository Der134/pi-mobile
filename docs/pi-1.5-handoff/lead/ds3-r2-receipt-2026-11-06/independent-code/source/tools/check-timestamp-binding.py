"""Timestamp/round-binding red-green on the real archived faux session.

RED: the sealed DS3-R1 SessionProbe._ts_ms rejects the archived integer
millisecond message.timestamp, so bind_round cannot see the new user message.
GREEN: the DS3-R2 probe accepts int (rejecting bool), reads the same archived
bytes, and binds exactly one new user plus this round's three tool ids.
Fake read-only transport only; zero device/model calls.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DELIVERY = HERE.parent
SAMPLE = DELIVERY / "fixtures" / "archived-session-interrupt.jsonl"
SEALED = Path("F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-R1")
PKG = "com.pipocket.pipoc.debug"
PATH = ("files/pihome/sessions/--data-data-com.pipocket.pipoc.debug-files--/"
        "2026-11-05T04-46-59-161Z_01a1aa08-1658-723f-adf4-a83910207250.jsonl")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class StubRunAdb:
    """Read-only stub for session-list/session-cat/session-hashes (no adb, no subprocess)."""

    def __init__(self, raw_by_path=None, calls=None):
        self.raw_by_path = dict(raw_by_path or {})
        self.calls = calls if calls is not None else []

    def __call__(self, name, tail, timeout=60):
        self.calls.append((name, list(map(str, tail))))
        from types import SimpleNamespace

        if name == "session-list":
            lines = sorted(self.raw_by_path)
            return SimpleNamespace(exit=0, stdout=("\n".join(lines) + ("\n" if lines else "")).encode(),
                                   stderr=b"", text=lambda: "\n".join(lines) + ("\n" if lines else ""))
        if name == "session-hashes":
            lines = ["%s  %s" % (sha(raw), path) for path, raw in sorted(self.raw_by_path.items())]
            return SimpleNamespace(exit=0, stdout=("\n".join(lines) + ("\n" if lines else "")).encode(),
                                   stderr=b"", text=lambda: "\n".join(lines) + ("\n" if lines else ""))
        if name == "current-session":
            path = tail[-1].split()[3].rstrip(";")
            raw = self.raw_by_path.get(path)
            return SimpleNamespace(exit=0 if raw is not None else 44,
                                   stdout=raw or b"", stderr=b"", text=lambda: "")
        if name == "session-cat":
            path = tail[-1]
            raw = self.raw_by_path.get(path)
            if raw is None:
                return SimpleNamespace(exit=1, stdout=b"", stderr=b"missing", text=lambda: "")
            return SimpleNamespace(exit=0, stdout=raw, stderr=b"", text=lambda: raw.decode("utf8"))
        return SimpleNamespace(exit=1, stdout=b"", stderr=b"unsupported", text=lambda: "")


def main(out_path):
    raw = SAMPLE.read_bytes()
    source = Path("F:/workspace/pi-mobile/docs/pi-1.5-handoff/C3-R4/final-v2/phone-interrupt/session-0.jsonl")
    out = {
        "scope": "Real archived faux-provider session; fake read-only transport; zero device/model calls",
        "sample": str(SAMPLE),
        "sampleSha256": sha(raw),
        "sourceOriginal": str(source),
        "sourceOriginalSha256": sha(source.read_bytes()) if source.is_file() else None,
        "sourceMatchesOriginal": (sha(raw) == sha(source.read_bytes())) if source.is_file() else None,
        "actualTimestampType": type(json.loads(raw.splitlines()[4])["message"]["timestamp"]).__name__,
    }
    sealed_probe = SEALED / "tools" / "ds3r1" / "session_probe.py"
    r2_probe = HERE / "ds3r1" / "session_probe.py"
    old = load_module("ds3r1_r1_session_probe", sealed_probe)
    new = load_module("ds3r1_r2_session_probe", r2_probe)
    # ---------------- red ----------------
    old_stub = StubRunAdb({PATH: raw})
    old_probe = old.SessionProbe(old_stub, PKG)
    red = {"tsMs": old_probe._ts_ms(1793854104001)}
    try:
        state = old_probe.parse(raw)
        red["parsedTimestamp"] = state["users"][0]["timestampMs"]
        red["bound"] = old_probe.bind_round("C1R2 interrupt", 1793854099000, 0)
        red["boundOk"] = True
    except Exception as exc:  # noqa: BLE001 - the red outcome is the failure
        red["boundOk"] = False
        red["error"] = "%s: %s" % (type(exc).__name__, exc)
    red["rejectBool"] = old_probe._ts_ms(True) is None
    red["isoParses"] = old_probe._ts_ms("2026-11-05T04:48:24.009Z") == 1793854104009
    red["redLosesIntegerTimestamp"] = red["tsMs"] is None and red["parsedTimestamp"] is None
    red["redBindFails"] = (not red["boundOk"]) and "0 new user messages" in red.get("error", "")

    # ---------------- green ----------------
    new_stub = StubRunAdb({})
    # before the send the current session file does not exist yet
    rows = [json.loads(line) for line in raw.splitlines()]
    user = next(r for r in rows if r.get("type") == "message" and r.get("message", {}).get("role") == "user")
    # Explicit synthetic App identity boundary; timestamp bytes remain the real archive.
    current = {"path": PATH, "sessionId": rows[0]["id"], "leafId": user["parentId"],
               "model": {"provider": "probe-c1-r2", "id": "c1-r2"}}
    pre = new.SessionProbe(new_stub, PKG).current_snapshot(current)
    new_stub.raw_by_path[PATH] = raw
    probe = new.SessionProbe(new_stub, PKG)
    binding = probe.bind_send(pre, "C1R2 interrupt", 1793854099000,
                              "probe-c1-r2", "c1-r2", baseline_user_count=0)
    round_state = probe.bind_round(binding, "C1R2 interrupt", 1793854099000,
                                   "probe-c1-r2", "c1-r2")
    green = {
        "tsMs": new.SessionProbe._ts_ms(1793854104001),
        "epochZero": new.SessionProbe._ts_ms(0),
        "rejectBool": new.SessionProbe._ts_ms(True) is None,
        "isoParses": new.SessionProbe._ts_ms("2026-11-05T04:48:24.009Z") == 1793854104009,
        "boundPath": binding["path"],
        "userEntryId": binding["userEntryId"],
        "toolIds": [t["id"] for t in round_state["toolCalls"]],
        "assistantTexts": round_state["assistantTexts"],
        "provider": round_state["provider"],
        "modelId": round_state["modelId"],
        "bound": round_state is not None,
    }
    green["toolIdsOk"] = green["toolIds"] == ["c1-r2-1-A", "c1-r2-1-B", "c1-r2-1-C"]
    green["assistantTextOk"] = any("C1 prefix interrupt" in t for t in green["assistantTexts"])
    green["greenBinds"] = (green["tsMs"] == 1793854104001 and green["epochZero"] == 0
                           and green["rejectBool"] and green["isoParses"]
                           and green["toolIdsOk"] and green["assistantTextOk"]
                           and green["provider"] == "probe-c1-r2"
                           and green["modelId"] == "c1-r2")
    out["red"] = red
    out["green"] = green
    out["sampleShaStable"] = out["sourceMatchesOriginal"] in (True, None)
    out["pass"] = bool(red["redLosesIntegerTimestamp"] and red["redBindFails"]
                       and green["greenBinds"] and out["sampleShaStable"])
    Path(out_path).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf8")
    print(json.dumps({"red": red["redLosesIntegerTimestamp"] and red["redBindFails"],
                      "green": green["greenBinds"], "pass": out["pass"]}, ensure_ascii=False))
    return 0 if out["pass"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))

"""DS3 device send-gate: block any send unless the previous command settled cleanly
and the current screen really is the intended target.

No device access here: this module only enforces records.  DS6 scripts call it
before typing/tapping send.  A blocked send raises GateBlocked and the caller
must not touch the screen.

Record shapes (checks/gate-state/):
  commands.jsonl  one line per executed device command:
    {"at": iso8601, "name": str, "argv": [..], "exit": int,
     "sessionId": str|null, "sessionFinished": bool, "stdoutSha256": str}
  sends.json       {caseId: {"sentAt": iso, "textSha256": str, "model": str}}
  cases.jsonl      append-only log of send attempts (allowed and blocked)
"""
import datetime, hashlib, json, os, re, sys

def _now():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec="milliseconds")

def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

class GateBlocked(Exception):
    def __init__(self, reasons):
        self.reasons = list(reasons)
        super().__init__("; ".join(self.reasons))

class State:
    def __init__(self, root):
        self.root = root
        os.makedirs(root, exist_ok=True)
        self.commands = os.path.join(root, "commands.jsonl")
        self.sends_path = os.path.join(root, "sends.json")
        self.cases_path = os.path.join(root, "cases.jsonl")

    def append_command(self, record):
        record = dict(record)
        record.setdefault("at", _now())
        with open(self.commands, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
        return record

    def last_command(self):
        if not os.path.exists(self.commands):
            return None
        last = None
        with open(self.commands, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    last = json.loads(line)
        return last

    def load_sends(self):
        if not os.path.exists(self.sends_path):
            return {}
        with open(self.sends_path, encoding="utf-8") as f:
            return json.load(f)

    def save_send(self, case_id, entry):
        sends = self.load_sends()
        sends[case_id] = entry
        with open(self.sends_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(sends, f, indent=1, ensure_ascii=False)

    def log_case(self, entry):
        entry = dict(entry)
        entry.setdefault("at", _now())
        with open(self.cases_path, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

class Gate:
    """All checks are pure functions over recorded state plus a snapshot dict."""

    def __init__(self, state, config):
        self.state = state
        self.config = config

    # ---- posture ----
    def check_previous_settled(self):
        reasons = []
        last = self.state.last_command()
        if last is None:
            return reasons  # first command: nothing to settle
        if last.get("exit") != 0:
            reasons.append("previous command %s exited %r (must be 0)" % (last.get("name"), last.get("exit")))
        sid = last.get("sessionId")
        if sid and not last.get("sessionFinished", False):
            reasons.append("previous command %s still has unfinished session_id %s" % (last.get("name"), sid))
        return reasons

    def check_snapshot(self, snap):
        """snap = {"foreground", "apkSha256", "modelLabel", "package", "serial", "text"}"""
        reasons = []
        cfg = self.config
        if snap.get("serial") != cfg["deviceSerial"]:
            reasons.append("device serial %r != expected %r" % (snap.get("serial"), cfg["deviceSerial"]))
        if cfg["package"] not in (snap.get("foreground") or ""):
            reasons.append("foreground %r is not the target package" % (snap.get("foreground"),))
        if snap.get("apkSha256") != cfg["apkSha256"]:
            reasons.append("installed APK sha %r != expected %r" % (snap.get("apkSha256"), cfg["apkSha256"]))
        if snap.get("modelLabel") != cfg["fakeModel"]:
            reasons.append("model label %r != expected fake model %r" % (snap.get("modelLabel"), cfg["fakeModel"]))
        return reasons

    def check_text(self, expected_text, snap_text):
        if expected_text != snap_text:
            return ["composer text mismatch: expected %r, read %r" % (expected_text, snap_text)]
        return []

    def check_case(self, case_id):
        sends = self.state.load_sends()
        if case_id in sends:
            return ["case-id %r already sent; generate a new unique case-id" % (case_id,)]
        return []

    def gate_send(self, case_id, expected_text, snap):
        reasons = []
        reasons += self.check_previous_settled()
        reasons += self.check_case(case_id)
        reasons += self.check_snapshot(snap)
        reasons += self.check_text(expected_text, snap.get("text"))
        entry = {"caseId": case_id, "expectedTextSha256": sha256_text(expected_text),
                 "snapshotTextSha256": sha256_text(snap.get("text") or ""),
                 "foreground": snap.get("foreground"), "apkSha256": snap.get("apkSha256"),
                 "modelLabel": snap.get("modelLabel"), "serial": snap.get("serial"),
                 "result": "blocked" if reasons else "allowed", "reasons": reasons}
        self.state.log_case(entry)
        if reasons:
            raise GateBlocked(reasons)
        self.state.save_send(case_id, {"sentAt": _now(), "textSha256": sha256_text(expected_text),
                                       "model": snap.get("modelLabel"), "apkSha256": snap.get("apkSha256")})
        return entry

# ---------------------------------------------------------------- self-test
class FakeSnap(dict):
    pass

def _base_config(**over):
    cfg = {"deviceSerial": "3B1647011PA00000", "package": "com.pipocket.pipoc.debug",
           "apkSha256": "c4e7e9683596b140eb8c998a3e3a2b2f3b711a3d49db97010c05e2b52ec88cc6",
           "fakeModel": "c1-r2"}
    cfg.update(over)
    return cfg

def _good_snap(**over):
    snap = {"serial": "3B1647011PA00000", "foreground": "mCurrentFocus=Window{1 u0 com.pipocket.pipoc.debug/com.pipocket.pipocket.MainActivity}",
            "apkSha256": "c4e7e9683596b140eb8c998a3e3a2b2f3b711a3d49db97010c05e2b52ec88cc6",
            "modelLabel": "c1-r2", "text": "C1R2 success"}
    snap.update(over)
    return snap

def selftest(root):
    results = []
    def fresh():
        import shutil
        if os.path.isdir(root):
            shutil.rmtree(root)
        return State(root)

    def run(name, setup, expected_blocked, fragment=""):
        st = fresh()
        gate = Gate(st, _base_config())
        try:
            setup(st, gate)
            fired = False
            detail = None
            try:
                gate.gate_send("ds3-case-001", "C1R2 success", _good_snap())
            except GateBlocked as exc:
                fired = True
                detail = exc.reasons
            ok = fired == expected_blocked and (not fragment or any(fragment in r for r in (detail or [])))
            results.append({"case": name, "expectedBlocked": expected_blocked,
                            "blocked": fired, "firstReason": (detail or [None])[0], "pass": ok})
        except Exception as exc:  # noqa: BLE001 - selftest reports, does not hide
            results.append({"case": name, "pass": False, "error": repr(exc)})

    def ok(st, gate):
        pass

    def prev_failed(st, gate):
        st.append_command({"name": "layout", "argv": ["...", "layout"], "exit": 1})

    def prev_session_open(st, gate):
        st.append_command({"name": "layout", "argv": ["...", "layout"], "exit": 0,
                           "sessionId": "cli-abc", "sessionFinished": False})

    def prev_session_closed(st, gate):
        st.append_command({"name": "layout", "argv": ["...", "layout"], "exit": 0,
                           "sessionId": "cli-abc", "sessionFinished": True})

    run("previous command exit!=0 blocks send", prev_failed, True, "exited 1")
    run("previous unfinished session_id blocks send", prev_session_open, True, "unfinished session_id")
    run("previous finished session allows send", prev_session_closed, False)
    run("clean previous command allows send", ok, False)

    # snapshot checks: call gate directly with altered snapshots
    def snap_case(name, snap_over, fragment):
        st = fresh()
        gate = Gate(st, _base_config())
        try:
            gate.gate_send("ds3-case-002", "C1R2 success", _good_snap(**snap_over))
            results.append({"case": name, "expectedBlocked": True, "blocked": False, "pass": False})
        except GateBlocked as exc:
            results.append({"case": name, "expectedBlocked": True, "blocked": True,
                            "firstReason": exc.reasons[0], "pass": any(fragment in r for r in exc.reasons)})

    snap_case("wrong model blocks send", {"modelLabel": "probe-c1-r2"}, "model label")
    snap_case("wrong APK hash blocks send", {"apkSha256": "0" * 64}, "APK sha")
    snap_case("wrong foreground blocks send", {"foreground": "mCurrentFocus=Window{1 u0 com.android.vending/com.android.vending.AssetBrowserActivity}"}, "foreground")
    snap_case("composer text mismatch blocks send", {"text": "C1R2 successz"}, "composer text mismatch")
    snap_case("wrong device serial blocks send", {"serial": "02888C1205441540"}, "device serial")

    # duplicate case-id: first allowed, second blocked
    st = fresh()
    gate = Gate(st, _base_config())
    gate.gate_send("ds3-case-003", "C1R2 success", _good_snap())
    try:
        gate.gate_send("ds3-case-003", "C1R2 success", _good_snap())
        results.append({"case": "duplicate case-id blocks send", "expectedBlocked": True, "blocked": False, "pass": False})
    except GateBlocked as exc:
        results.append({"case": "duplicate case-id blocks send", "expectedBlocked": True, "blocked": True,
                        "firstReason": exc.reasons[0], "pass": any("already sent" in r for r in exc.reasons)})

    passed = sum(1 for r in results if r["pass"])
    print(json.dumps({"passed": passed, "total": len(results), "results": results}, ensure_ascii=False, indent=1))
    return 0 if passed == len(results) else 1

if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "selftest":
        sys.exit(selftest(sys.argv[2]))
    print("usage: device_gate.py selftest <state-dir>", file=sys.stderr)
    sys.exit(2)

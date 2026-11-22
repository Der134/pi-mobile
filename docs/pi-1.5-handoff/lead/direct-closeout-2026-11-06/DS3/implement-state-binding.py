from pathlib import Path
import json

out = Path(__file__).resolve().parent
work = Path(json.loads((out / 'WORK.json').read_text(encoding='utf8'))['root'])
tree = work / 'delivery'

def edit(rel, old, new):
    path = tree / rel
    data = path.read_bytes()
    eol = '\r\n' if b'\r\n' in data else '\n'
    old, new = old.replace('\n', eol).encode('utf8'), new.replace('\n', eol).encode('utf8')
    assert data.count(old) == 1, (rel, old[:100])
    path.write_bytes(data.replace(old, new))

edit('tools/ds3r1/session_probe.py', '    def snapshot(self) -> dict:', '''    def current_state(self, nonce: str) -> dict:
        """Read a response to this run's debug-only local /probe-state command."""
        result = self._run("current-state", ["exec-out", "run-as", "{pkg}", "cat",
                                             "files/ds6-current-state.json"])
        if result.exit != 0:
            raise SessionProbeError("current-state response is not available")
        try:
            state = json.loads(result.stdout)
        except (ValueError, TypeError):
            raise SessionProbeError("current-state response is not JSON")
        if not isinstance(state, dict) or state.get("schemaVersion") != 1:
            raise SessionProbeError("current-state schema is unsupported")
        if state.get("requestNonce") != nonce:
            raise SessionProbeError("current-state response belongs to another request")
        if state.get("ok") is not True:
            raise SessionProbeError("App could not confirm current engine state")
        for key in ("completedAtMs", "enginePid", "generationId"):
            if type(state.get(key)) is not int or state[key] <= 0:
                raise SessionProbeError("current-state %s must be a positive integer" % key)
        if type(state.get("stopIntent")) is not int or state["stopIntent"] < 0:
            raise SessionProbeError("current-state stopIntent is invalid")
        for key in ("isStreaming", "isCompacting"):
            if state.get(key) is not False:
                raise SessionProbeError("current-state %s is busy or unknown" % key)
        if not isinstance(state.get("sessionId"), str) or not state["sessionId"]:
            raise SessionProbeError("current-state sessionId is missing")
        if state.get("leafId") is not None and (not isinstance(state["leafId"], str) or not state["leafId"]):
            raise SessionProbeError("current-state leafId is invalid")
        model = state.get("model")
        if not isinstance(model, dict) or any(not isinstance(model.get(key), str) or not model[key]
                                               for key in ("provider", "id")):
            raise SessionProbeError("current-state model identity is missing")
        absolute = state.get("sessionFile")
        path = None
        if isinstance(absolute, str):
            for prefix in ("/data/user/0/" + self.package + "/", "/data/data/" + self.package + "/"):
                if absolute.startswith(prefix):
                    path = absolute[len(prefix):]
                    break
        self.assert_safe_path(path)
        allowed = ("schemaVersion", "requestNonce", "ok", "completedAtMs", "enginePid",
                   "generationId", "stopIntent", "sessionFile", "sessionId", "model",
                   "isStreaming", "isCompacting", "leafId")
        projected = {key: state.get(key) for key in allowed}
        projected["model"] = {key: model[key] for key in ("provider", "id")}
        projected["path"] = path
        return projected

    def current_snapshot(self, current: dict, bound=None) -> dict:
        """Read only the App-confirmed current file, never enumerate user history."""
        path = current["path"]
        self.assert_safe_path(path)
        command = "if test -e %s; then cat %s; else exit 44; fi" % (path, path)
        result = self._run("current-session", ["exec-out", "run-as", "{pkg}", "sh", "-c", command])
        if result.exit == 44:
            if bound:
                raise SessionProbeError("bound current session disappeared")
            files, state = {}, None
        elif result.exit == 0:
            raw = result.stdout
            state = self.parse(raw, leaf_id=current["leafId"], explicit_leaf=True)
            if state["header"].get("id") != current["sessionId"]:
                raise SessionProbeError("current session file/header id differs from App state")
            if not bound and state["users"]:
                raise SessionProbeError("new test run requires a dedicated empty session")
            if bound:
                if path != bound.get("path") or current["sessionId"] != bound.get("sessionId"):
                    raise SessionProbeError("App selected a different session")
                self.verify_binding(bound, current["model"]["provider"], current["model"]["id"], current=current)
            files = {path: {"sha256": _sha(raw), "bytes": len(raw)}}
        else:
            raise SessionProbeError("cannot read confirmed current session (exit=%s)" % result.exit)
        return {"method": "confirmed-current-file", "files": files, "at": _now(),
                "fileCount": len(files), "snapshotSha256": _sha(json.dumps(files, sort_keys=True).encode("utf8")),
                "current": current, "baselineUserCount": len(state["users"]) if state else 0}

    def snapshot(self) -> dict:''')
edit('tools/ds3r1/session_probe.py', '    def parse(self, raw: bytes) -> dict:', '    def parse(self, raw: bytes, leaf_id=None, explicit_leaf=False) -> dict:')
edit('tools/ds3r1/session_probe.py', '        leaf = entries[-1][1]\n        chain = []', '''        if explicit_leaf and leaf_id is None:
            return {"header": header, "leafId": None, "provider": None, "modelId": None,
                    "thinkingLevel": None, "users": [], "toolCalls": [], "assistantTexts": [],
                    "chainIds": [], "rowCount": len(rows), "sha256": _sha(raw), "bytes": len(raw)}
        if explicit_leaf and leaf_id not in by_id:
            raise SessionProbeError("App active leaf is absent from the current session file")
        leaf = by_id[leaf_id][1] if explicit_leaf else entries[-1][1]
        chain = []''')
edit('tools/ds3r1/session_probe.py', '        after = self.snapshot()\n        pre_files =', '''        current = (pre_snapshot or {}).get("current")
        if current:
            path = current["path"]
            raw = self.read(path)
            files = {path: {"sha256": _sha(raw), "bytes": len(raw)}}
            after = {"method": "confirmed-current-file", "files": files}
        else:
            after = self.snapshot()
        pre_files =''')
edit('tools/ds3r1/session_probe.py', '        if bound_path and path != bound_path:', '''        if current and path != current["path"]:
            raise SessionProbeError("send changed a different session than App confirmed")
        if bound_path and path != bound_path:''')
edit('tools/ds3r1/session_probe.py', '        new_user = new_users[0]\n        text =', '''        new_user = new_users[0]
        if current and new_user.get("parentId") != current["leafId"]:
            raise SessionProbeError("new user is not a child of the App-confirmed active leaf")
        text =''')
edit('tools/ds3r1/session_probe.py', '            "path": path, "sha256": state["sha256"], "bytes": state["bytes"],', '''            "path": path, "sessionId": state["header"].get("id"),
            "sha256": state["sha256"], "bytes": state["bytes"],''')
edit('tools/ds3r1/session_probe.py', '    def verify_binding(self, binding: dict, provider: str, model: str) -> dict:', '    def verify_binding(self, binding: dict, provider: str, model: str, current=None) -> dict:')
# Only the verify_binding occurrence: earlier parsing after a send remains tied to
# the exact appended user and its parent, rather than selecting another file.
path = tree / 'tools/ds3r1/session_probe.py'
data = path.read_bytes(); eol = '\r\n' if b'\r\n' in data else '\n'
text = data.decode('utf8'); before, tail = text.split('    def verify_binding(', 1)
tail = tail.replace('        state = self.parse(raw)' + eol, '''        if current and (path != current["path"] or binding.get("sessionId") != current["sessionId"]):
            raise SessionProbeError("App current session identity differs from binding")
        state = self.parse(raw, leaf_id=current["leafId"] if current else None,
                           explicit_leaf=current is not None)
'''.replace('\n', eol), 1)
path.write_bytes((before + '    def verify_binding(' + tail).encode('utf8'))

edit('tools/ds3r1/device.py', '''            snap = self.session.snapshot()
            rec["sessionFiles"] = snap["fileCount"]
            rec["sessionSnapshotSha256"] = snap["snapshotSha256"]''', '''            rec["sessionIdentityPending"] = True''')
edit('tools/ds3r1/device.py', '        for _ in range(160):', '        for _ in range(len(snap.composer_text)):')
edit('tools/ds3r1/device.py', '    def _provider_blockers(self, snapshot):', '''    def probe_current_state(self, tag, restore_prompt="", bound_session=None):
        nonce = uuid.uuid4().hex
        command = "/probe-state " + nonce
        self.clear_composer(tag + "-clear")
        self.tap_composer(tag + "-focus")
        self.type_text(tag + "-type", command)
        prepared = self.prepare(tag + "-prepare")
        snap = L.Snapshot(prepared.prepare_id, prepared.nonce, prepared.nodes,
                          prepared.payload_sha, prepared.raw_len)
        if snap.page() != "chat" or snap.composer_text != command or snap.stop_visible or not snap.send_clickable:
            raise GateBlocked(["cannot confirm exact idle local /probe-state command"])
        self.tap_node(tag + "-local-probe", snap.buttons[L.SEND_BUTTON], L.SEND_BUTTON)
        deadline = time.time() + 20
        current, error = None, None
        while time.time() < deadline:
            try:
                current = self.session.current_state(nonce)
                break
            except SessionProbeError as exc:
                error = str(exc)
                if "not available" not in error and "another request" not in error:
                    raise GateBlocked([error])
            self.sleep(0.1)
        if current is None:
            raise GateBlocked(["fresh current-state request was not confirmed: %s" % error])
        self._write(tag + "-current-state.json", current)
        if current["model"] != {"provider": self.cfg["fakeProvider"], "id": self.cfg["fakeModel"]}:
            raise GateBlocked(["App current model/provider differs from the dedicated faux model"])
        if bound_session and (current["path"] != bound_session.get("path") or
                              current["sessionId"] != bound_session.get("sessionId")):
            raise GateBlocked(["App selected another session before model send"])
        before = self.session.current_snapshot(current, bound=bound_session)
        if restore_prompt:
            self.clear_composer(tag + "-restore-clear")
            self.tap_composer(tag + "-restore-focus")
            self.type_text(tag + "-restore-type", restore_prompt)
        return before

    def _provider_blockers(self, snapshot):''')
edit('tools/ds3r1/device.py', '''        prep = self.prepare(tag + "-prepare")
        snap = L.Snapshot(prep.prepare_id, prep.nonce, prep.nodes, prep.payload_sha, prep.raw_len)
        try:
            pre_session = self.session.snapshot()
        except SessionProbeError as exc:
            raise GateBlocked(["cannot snapshot App session files before sending: %s" % exc])''', '''        # Validate visible controls before issuing even the safe local probe.
        prep = self.prepare(tag + "-prepare")
        snap = L.Snapshot(prep.prepare_id, prep.nonce, prep.nodes, prep.payload_sha, prep.raw_len)
        initial_reasons, _ = self.send_blockers(snap, case_id, prompt, bound_session)
        if initial_reasons:
            raise GateBlocked(initial_reasons)
        pre_session = self.probe_current_state(tag + "-probe", restore_prompt=prompt,
                                               bound_session=bound_session)
        prep = self.prepare(tag + "-model-prepare")
        snap = L.Snapshot(prep.prepare_id, prep.nonce, prep.nodes, prep.payload_sha, prep.raw_len)''')
edit('tools/ds3r1/device.py', '''        baseline_users = None
        if bound_session and bound_session.get("userCount") is not None:
            baseline_users = int(bound_session["userCount"])''', '''        baseline_users = pre_session["baselineUserCount"]''')

path = tree / 'tools/ds3r1/device.py'
data = path.read_bytes()
if b'import uuid' not in data:
    edit('tools/ds3r1/device.py', 'import time', 'import time\nimport uuid')
print(json.dumps({'edited': ['session_probe.py', 'device.py']}))

from pathlib import Path
import json
out=Path(__file__).resolve().parent
tree=Path(json.loads((out/'WORK.json').read_text())['sourceCopy'])
def edit(rel,old,new):
    p=tree/rel;b=p.read_bytes();eol='\r\n' if b'\r\n' in b else '\n';a=old.replace('\n',eol).encode();c=new.replace('\n',eol).encode();assert b.count(a)==1,(rel,old[:100]);p.write_bytes(b.replace(a,c))

edit('tools/ds3r1/device.py','    def approve_visual(self, digest, run_binding=None):','    def approve_visual(self, digest, run_binding=None, *, commit=True):')
edit('tools/ds3r1/device.py','''        self.state.clear_pending_visual()
        record =''','''        if not commit:
            return pending
        self.state.clear_pending_visual()
        record =''')
edit('tools/ds3r1/cases.py','''    def execute(self, visual_approval=None):
        if self.resume_mode''','''    def execute(self, visual_approval=None):
        pending = self.run_state.get("pendingVisual")
        if pending is not None and visual_approval:
            try:
                self.device.approve_visual(visual_approval,
                    self._run_binding(pending.get("phaseIndex")), commit=False)
            except DeviceError as exc:
                self._record_phase("visual-approval", STATUS_BLOCKED, error=str(exc))
                return self._finish(STATUS_BLOCKED)
        if self.resume_mode''')
edit('tools/ds3r1/device.py','''        if bound_session and bound_session.get("path"):
            try:
                rec["session"] = self.session.verify_binding(
                    bound_session, self.cfg["fakeProvider"], self.cfg["fakeModel"])
            except SessionProbeError as exc:
                problems.append("bound session identity check failed at resume: %s" % exc)
        else:
            try:
                snap = self.session.snapshot()
                rec["sessionSnapshot"] = {"fileCount": snap["fileCount"],
                                          "sha256": snap["snapshotSha256"]}
            except SessionProbeError as exc:
                rec["sessionSnapshotError"] = str(exc)''','''        if bound_session and bound_session.get("path"):
            try:
                self.session.check_binding_prefix(bound_session)
            except SessionProbeError as exc:
                problems.append("bound session identity check failed at resume: %s" % exc)
        if not problems:
            try:
                before = self.probe_current_state(tag + "-probe", bound_session=bound_session)
                rec["currentState"] = before["current"]
            except (SessionProbeError, GateBlocked, DeviceError) as exc:
                problems.append("current session identity check failed at resume: %s" % exc)''')
edit('tools/ds3r1/device.py','''                bound_verify = self.session.verify_binding(
                    bound_session, self.cfg["fakeProvider"], self.cfg["fakeModel"])''','''                self.session.check_binding_prefix(bound_session)
                bound_verify = dict(bound_session)''')
edit('tools/ds3r1/device.py','        deadline = time.time() + 20\n        current, error = None, None\n        for _ in range(200):','        deadline = time.time() + 40\n        current, error = None, None\n        for _ in range(400):')

p=tree/'tools/ds3r1/session_probe.py';b=p.read_bytes();eol='\r\n' if b'\r\n' in b else '\n';s=b.decode('utf8')
start=s.index('LIST_CMD = ');end=s.index('CAT_CMD = ',start)
s=s[:start]+s[end:]
start=s.index('    def list_files(self):');end=s.index('    @staticmethod',start)
s=s[:start]+s[end:]
start=s.index('    def snapshot(self) -> dict:');end=s.index('    # ------------------------------------------------------------------ parsing',start)
s=s[:start]+s[end:]
start=s.index('        current = (pre_snapshot or {}).get("current")');end=s.index('        pre_files =',start)
s=s[:start]+'''        current = (pre_snapshot or {}).get("current")
        if not current:
            raise SessionProbeError("send requires an App-confirmed current session")
        path = current["path"]
        raw = self.read(path)
        files = {path: {"sha256": _sha(raw), "bytes": len(raw)}}
        after = {"method": "confirmed-current-file", "files": files}
'''.replace('\n',eol)+s[end:]
marker='    def verify_binding('
start=s.index(marker)
s=s[:start]+'''    def check_binding_prefix(self, binding: dict):
        path = (binding or {}).get("path")
        if not path:
            raise SessionProbeError("no bound session path")
        raw = self.read(path)
        size = int(binding.get("bytes") or 0)
        if len(raw) < size or _sha(raw[:size]) != binding.get("sha256"):
            raise SessionProbeError("bound session prefix was changed")

'''.replace('\n',eol)+s[start:]
p.write_bytes(s.encode('utf8'))
print('Resume now probes current state; history enumeration removed')

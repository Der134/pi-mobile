from pathlib import Path
import json
out=Path(__file__).resolve().parent
tree=Path(json.loads((out/'WORK.json').read_text())['sourceCopy'])
def edit(rel,old,new):
    p=tree/rel;b=p.read_bytes();eol='\r\n' if b'\r\n' in b else '\n';a=old.replace('\n',eol).encode();c=new.replace('\n',eol).encode();assert b.count(a)==1,(rel,old[:100]);p.write_bytes(b.replace(a,c))
edit('tools/ds3r1/session_probe.py','''        if not isinstance(state, dict) or state.get("schemaVersion") != 1:''','''        if not isinstance(state, dict) or type(state.get("schemaVersion")) is not int or state["schemaVersion"] != 1:''')
edit('tools/ds3r1/session_probe.py','''        if state.get("leafId") is not None''','''        if "leafId" not in state:
            raise SessionProbeError("current-state leafId is missing")
        if state.get("leafId") is not None''')
edit('tools/ds3r1/session_probe.py','''            if not bound and state["users"]:
                raise SessionProbeError("new test run requires a dedicated empty session")''','''            if not bound and any(isinstance(row, dict) and row.get("type") == "message"
                                 and isinstance(row.get("message"), dict) and row["message"].get("role") == "user"
                                 for row in self._rows(raw)):
                raise SessionProbeError("new test run requires a dedicated empty session")''')
edit('tools/ds3r1/device.py','''        while time.time() < deadline:
            try:
                current = self.session.current_state(nonce)''','''        for _ in range(200):
            if time.time() >= deadline:
                break
            try:
                current = self.session.current_state(nonce)''')
print('Contract tightened')

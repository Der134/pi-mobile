from pathlib import Path
import json

out=Path(__file__).resolve().parent
tree=Path(json.loads((out/'WORK.json').read_text(encoding='utf8'))['sourceCopy'])
def edit(rel,old,new):
    p=tree/rel;b=p.read_bytes();eol='\r\n' if b'\r\n' in b else '\n';a=old.replace('\n',eol).encode();c=new.replace('\n',eol).encode();assert b.count(a)==1,(rel,old[:90]);p.write_bytes(b.replace(a,c))
edit('tools/ds3r1/fakeworld.py','                    "chip_provider", "chip_wide")','                    "chip_provider", "chip_wide", "probe_state", "local_probes")')
edit('tools/ds3r1/fakeworld.py','        self.pending_png = None','        self.pending_png = None\n        self.probe_state = None\n        self.local_probes = []')
edit('tools/ds3r1/fakeworld.py','''        m = re.search(r"C1R2 (success|error|abort|large)", text)''','''        probe = re.fullmatch(r"/probe-state ([A-Za-z0-9_-]{16,96})", text)
        if probe:
            import time as _time
            rows = [json.loads(line) for line in self._session_jsonl().splitlines()]
            self.probe_state = {"schemaVersion": 1, "requestNonce": probe[1],
                "ok": self.engine_state == "running", "completedAtMs": int(_time.time() * 1000),
                "enginePid": 4401, "generationId": 1, "stopIntent": 0,
                "sessionFile": "/data/data/" + self.cfg["package"] + "/" + self.session_path,
                "sessionId": rows[0]["id"], "leafId": rows[-1].get("id"),
                "model": {"provider": self.provider, "id": self.model},
                "isStreaming": self.stop_visible, "isCompacting": False}
            self.local_probes.append({"nonce": probe[1], "modelRequestsBefore": len(self.sends)})
            self.composer = ""
            return
        m = re.search(r"C1R2 (success|error|abort|large)", text)''')
edit('tools/ds3r1/fakeworld.py','''                files = self.session_files()
                if "sha256sum" in command''','''                files = self.session_files()
                if command.startswith("if test -e "):
                    path = command.split()[3].rstrip(";")
                    return {"exit": 0, "stdout": files[path]} if path in files else {"exit": 44}
                if "sha256sum" in command''')
edit('tools/ds3r1/fakeworld.py','''                path = rest[1]
                files = self.session_files()''','''                path = rest[1]
                if path == "files/ds6-current-state.json":
                    return {"exit": 0, "stdout": json.dumps(self.probe_state).encode()} if self.probe_state else {"exit": 1}
                files = self.session_files()''')
print(json.dumps({'fakeworldStateInterface': True}))

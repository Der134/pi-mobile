from pathlib import Path
import json
out=Path(__file__).resolve().parent
tree=Path(json.loads((out/'WORK.json').read_text())['sourceCopy'])
def edit(rel,old,new):
    p=tree/rel;b=p.read_bytes();eol='\r\n' if b'\r\n' in b else '\n';a=old.replace('\n',eol).encode();c=new.replace('\n',eol).encode();assert b.count(a)==1,(rel,old[:100]);p.write_bytes(b.replace(a,c))
edit('tools/ds3r1/negatives.py','''def send_taps(transport):
    out = []
    for c in tap_argvs(transport):
        x, y = int(c[6]), int(c[7])
        if 1150 < x < 1400 and 2400 < y < 2700:
            out.append(c)
    return out''','''def all_send_taps(transport):
    return [c for c in tap_argvs(transport)
            if 1150 < int(c[6]) < 1400 and 2400 < int(c[7]) < 2700]


def send_taps(transport):
    """Model sends only; local /probe-state taps remain in all_send_taps/calls."""
    out, local = [], False
    for call in transport.calls:
        if len(call) > 5 and call[3:6] == ["shell", "input", "text"]:
            local = str(call[6]).startswith("/probe-state%s")
        if call in all_send_taps(transport):
            if not local:
                out.append(call)
            local = False
    return out''')
edit('tools/ds3r1/negatives.py','''    attempt("model-narrow-only", {"model": "other-model"}, "active branch model")''','''    attempt("model-narrow-only", {"model": "other-model"}, "App current model/provider")''')
edit('tools/ds3r1/negatives.py','''        "modelNarrowNotVisibleBlocksLater": True,''','''        "modelNarrowNotVisibleBlocksBeforeModelSend": True,''')
edit('tools/ds3r1/negatives.py','''        "modelNarrowNotVisibleBlocksLater": (results[2]["send"] == "SessionBindingError"),''','''        "modelNarrowNotVisibleBlocksBeforeModelSend": results[2]["blockedBeforeTap"] and results[2]["needleSeen"],''')
edit('tools/ds3r1/negatives.py','''    snap_after = case.device.session.snapshot()["files"]''','''    raw = case.device.session.read(binding["path"])
    snap_after = {binding["path"]: {"sha256": _sha(raw), "bytes": len(raw)}}''')
edit('tools/ds3r1/negatives.py','''    session_files = sorted(case.device.session.snapshot()["files"])''','''    session_files = sorted(world.session_files())''')

p=tree/'tools/ds3r1/negatives.py';b=p.read_bytes();eol='\r\n' if b'\r\n' in b else '\n';s=b.decode('utf8')
start=s.index('def t_session_concurrent_write_blocked():');end=s.index('\ndef t_session_branch_model_change():',start)
s=s[:start]+'''def t_unrelated_session_write_never_read():
    root = tempfile.mkdtemp(prefix="sess-concurrent-")
    cfg = make_config(root)
    other = "files/pihome/sessions/other/private.jsonl"
    world = FakeWorld(cfg, concurrent_session_on_send=(other, b"PRIVATE-UNRELATED-SESSION\\n"))
    result, dev, transport, case = run_case(cfg, world, CaseA, tag="SESS-CONCURRENT")
    binding = case.run_state.get("sends", {}).get("large", {}).get("session", {})
    enumerations = [c for c in transport.calls if any("find files/pihome/sessions" in str(p) for p in c)]
    reads = [c for c in transport.calls if other in c]
    return {"expected": {"status": "PASS", "unrelatedReads": 0, "enumerations": 0,
                         "boundCurrentSessionOnly": True},
            "actual": {"status": result.get("status"), "unrelatedReads": len(reads),
                       "enumerations": len(enumerations), "boundPath": binding.get("path"),
                       "modelSends": len(world.sends), "localProbes": len(world.local_probes)},
            "pass": result.get("status") == STATUS_PASS and not reads and not enumerations
                    and binding.get("path") == world.session_path and len(world.sends) == 1}

'''.replace('\n',eol)+s[end:]
start=s.index('def t_session_snapshot_fallback():');end=s.index('# ------------------------------------------------------------------ suite driver',start)
s=s[:start]+'''def t_current_session_without_hash_enumeration():
    root = tempfile.mkdtemp(prefix="sess-nohash-")
    cfg = make_config(root)
    world = FakeWorld(cfg, no_sha256sum=True)
    result, dev, transport, case = run_case(cfg, world, CaseA, tag="SESS-NOHASH")
    binding = (case.run_state.get("sends", {}).get("large") or {}).get("session") or {}
    enumerations = [c for c in transport.calls if any("find files/pihome/sessions" in str(p) for p in c)]
    return {"expected": {"status": "PASS", "snapshotMethod": "confirmed-current-file", "enumerations": 0},
            "actual": {"status": result.get("status"), "snapshotMethod": binding.get("snapshotMethod"),
                       "boundPath": binding.get("path"), "enumerations": len(enumerations)},
            "pass": result.get("status") == STATUS_PASS and not enumerations
                    and binding.get("snapshotMethod") == "confirmed-current-file"
                    and binding.get("path") == world.session_path}


'''.replace('\n',eol)+s[end:]
s=s.replace('("session-concurrent-write-blocked", t_session_concurrent_write_blocked)', '("unrelated-session-write-never-read", t_unrelated_session_write_never_read)')
s=s.replace('("session-snapshot-fallback", t_session_snapshot_fallback)', '("current-session-without-hash-enumeration", t_current_session_without_hash_enumeration)')
p.write_bytes(s.encode('utf8'))

edit('tools/check-timestamp-binding.py','''        if name == "session-cat":''','''        if name == "current-session":
            path = tail[-1].split()[3].rstrip(";")
            raw = self.raw_by_path.get(path)
            return SimpleNamespace(exit=0 if raw is not None else 44,
                                   stdout=raw or b"", stderr=b"", text=lambda: "")
        if name == "session-cat":''')
edit('tools/check-timestamp-binding.py','''    pre = new.SessionProbe(new_stub, PKG).snapshot()''','''    rows = [json.loads(line) for line in raw.splitlines()]
    user = next(r for r in rows if r.get("type") == "message" and r.get("message", {}).get("role") == "user")
    # Explicit synthetic App identity boundary; timestamp bytes remain the real archive.
    current = {"path": PATH, "sessionId": rows[0]["id"], "leafId": user["parentId"],
               "model": {"provider": "probe-c1-r2", "id": "c1-r2"}}
    pre = new.SessionProbe(new_stub, PKG).current_snapshot(current)''')
edit('tools/check-timestamp-binding.py','''                              "probe-c1-r2", "c1-r2")
    round_state''','''                              "probe-c1-r2", "c1-r2", baseline_user_count=0)
    round_state''')
print('Tests now distinguish local probes/model sends and scoped file reads')

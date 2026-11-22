"""Build INPUTS.json, SOURCE-VERIFICATION.json, CHECKS.json for DS3-R1."""
import hashlib, json, os, subprocess, sys
from pathlib import Path

PROJ = Path(r"F:/workspace/pi-mobile")
HANDOFF = PROJ / "docs/pi-1.5-handoff"
DELIV = HANDOFF / "deepseek-workers/DS3-R1"
OLD = HANDOFF / "deepseek-workers/DS3"
WORKSRC = Path(r"C:\\Users\\12648\\AppData\\Local\\Temp\\pipocket-ds3r1-src-20261105-194056")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _rel(path):
    path = Path(path)
    rel = str(path.relative_to(PROJ)).replace("\\", "/") if path.is_absolute() else str(path)
    return rel


def row(path, note=""):
    path = Path(path)
    rel = _rel(path)
    rec = {"path": rel, "bytes": path.stat().st_size, "sha256": sha(path)}
    if note:
        rec["note"] = note
    return rec


def read_source_verification():
    return read_json(DELIV / "checks" / "SOURCE-VERIFICATION.json")


def _unused_source_verification():
    manifest = json.loads((HANDOFF / "C3-R4/final-v2-checks/source-before.json").read_text(encoding="utf-8"))
    if WORKSRC is None or not (WORKSRC / "src").is_dir():
        existing = DELIV / "checks" / "SOURCE-VERIFICATION.json"
        if existing.exists():
            rec = json.loads(existing.read_text(encoding="utf-8"))
            rec["note"] = (rec.get("note", "") + " [kept: no extraction root present at rebuild time]").strip()
            return rec
        raise SystemExit("source extraction root missing and no previous verification record")
    src = WORKSRC / "src"
    missing, mismatch = [], []
    for m in manifest:
        p = src / m["path"]
        if not p.is_file():
            missing.append(m["path"])
            continue
        if p.stat().st_size != m["bytes"] or sha(p) != m["sha256"]:
            mismatch.append(m["path"])
    out = {"classification": "FACT: extracted working copy compared to the fixed 600-member source manifest",
           "sourceZip": "docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip",
           "sourceZipSha256": sha(HANDOFF / "C3-R4/final-v2/candidate-source.zip"),
           "manifest": "docs/pi-1.5-handoff/C3-R4/final-v2-checks/source-before.json",
           "members": len(manifest), "missing": missing, "mismatch": mismatch,
           "allMatch": not missing and not mismatch,
           "note": "the tree is used read-only for analyze/runtime/logic; no App file is edited by DS3-R1"}
    (DELIV / "checks" / "SOURCE-VERIFICATION.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    return out


def dispatch_verify():
    out_path = DELIV / "checks" / "DISPATCH-VERIFY.json"
    cmd = [sys.executable, "-X", "utf8", str(HANDOFF / "deepseek-dispatch-2026-11-05/verify-dispatch.py")]
    proc = subprocess.run(cmd, cwd=str(PROJ), capture_output=True, text=True, encoding="utf8")
    out_path.write_text(proc.stdout, encoding="utf-8", newline="\n")
    (DELIV / "checks" / "DISPATCH-VERIFY.stderr.txt").write_text(proc.stderr, encoding="utf-8", newline="\n")
    return {"exit": proc.returncode, "stdout": proc.stdout.strip()[:500]}


def build_inputs():
    dispatch = json.loads((HANDOFF / "deepseek-dispatch-2026-11-05/INPUTS.json").read_text(encoding="utf-8"))
    local = [
        row(OLD / "tools/device_gate.py", "old script under review (do not execute)"),
        row(OLD / "tools/ds3_device.py", "old script under review (do not execute)"),
        row(OLD / "tools/ds3_case_a.py", "old script under review (do not execute)"),
        row(OLD / "tools/ds3_case_b.py", "old script under review (do not execute)"),
        row(OLD / "SHA256.json", "old manifest (kept, mismatch explained, not edited)"),
        row(OLD / "checks/SHA256-VERIFY.json", "old self-check file whose manifest row is stale"),
        row(OLD / "OPERATIONS.jsonl", "old operations log used to explain the write order"),
        row(OLD / "REPORT.md", "old report"),
        row(OLD / "TIMELINE.json", "old timeline"),
        row(HANDOFF / "lead/deepseek-review-2026-11-05/DS3-DS4-REVIEW.md", "leader review R3-1..R3-4"),
        row(HANDOFF / "lead/deepseek-review-2026-11-05/DS3-SCRIPT-PROBES.py", "leader no-device probe"),
        row(HANDOFF / "lead/deepseek-review-2026-11-05/DS3-SCRIPT-PROBES.json", "leader probe results"),
        row(HANDOFF / "lead/deepseek-review-2026-11-05/DELIVERY-VERIFICATION.json", "leader delivery check"),
        row(HANDOFF / "C3-R3/c1-device-fixture-slow/probe-c1-r2.ts", "original tool fixture semantics"),
        row(HANDOFF / "C3-R4/final/device-fixture/faux-server.mjs", "original assistant text fixture"),
        row(HANDOFF / "C3-R4/final-v2/candidate-source.zip", "fixed source baseline"),
        row(HANDOFF / "C3-R4/final-v2-checks/source-before.json", "600-member source manifest"),
        row(OLD / "checks/fixtures/trace-abort.jsonl", "runtime abort trace fixture (unchanged)"),
        row(OLD / "checks/fixtures/trace-success.jsonl", "runtime success trace fixture (unchanged)"),
        row(HANDOFF / "deepseek-dispatch-2026-11-05/DS3-stream-lifecycle.md", "original DS3 prompt"),
    ]
    for name in ["archived-sequence-error-final.json", "archived-sequence-success-final.json",
                 "archived-sequence-engine-before-stop.json", "archived-sequence-engine-tab.json",
                 "archived-abort-cards-a-b.json"]:
        local.append(row(DELIV / "fixtures" / name, "byte copy of archived real AndroidCLI dump"))
    out = {
        "classification": "FACT for every hash (computed at build time)",
        "dispatchFixedInputs": {
            "count": len(dispatch["files"]),
            "verifiedBy": "docs/pi-1.5-handoff/deepseek-dispatch-2026-11-05/verify-dispatch.py",
            "verifier": dispatch_verify(),
            "rows": dispatch["files"],
        },
        "taskLocalInputs": local,
        "scopeNote": "path hashes do not imply acceptance; DS3-R1 read no user credentials and operated no device",
    }
    (DELIV / "INPUTS.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"dispatch": len(dispatch["files"]), "local": len(local)}


def read_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return None


def build_checks():
    logs = DELIV / "checks" / "logs"
    def tail(name, n=120):
        p = logs / (name + ".stdout.log")
        if not p.exists():
            return None
        return p.read_text(encoding="utf-8", errors="replace")[-n:].strip().splitlines()[-1] if p.stat().st_size else ""
    entries = []
    for name, label in (("pub-get", "pub get --offline"), ("analyze", "dart analyze"),
                        ("runtime", "affected runtime suite")):
        log = logs / (name + ".stdout.log")
        entries.append({"name": label, "log": "checks/logs/%s.stdout.log" % name,
                        "exists": log.exists(),
                        "exit": (read_json(DELIV / "checks" / "logs" / (name + ".stdout.log")) or {}) if False else None,
                        "tail": tail(name)})
    # exits come from OPERATIONS.jsonl (authoritative)
    ops = [json.loads(l) for l in (DELIV / "OPERATIONS.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    by_name = {o["name"]: o for o in ops}
    for entry, name in zip(entries, ("pub-get", "analyze", "runtime")):
        if name in by_name:
            entry["exit"] = by_name[name]["exit"]
            entry["seconds"] = by_name[name]["seconds"]
    logic = logs / "logic.stdout.log"
    logic_exit = None
    logic_tail = None
    logic_summary = None
    if logic.exists() and logic.stat().st_size:
        raw = logic.read_bytes()
        summary_marker = "逻辑测试：".encode("gbk")  # PS writes its own lines in the console codepage
        if summary_marker in raw:
            idx = raw.rfind(summary_marker)
            logic_summary = raw[idx:].split(b"\r")[0].split(b"\n")[0].decode("gbk", "replace")
            logic_exit = 0 if "全部通过" in logic_summary else 1
            logic_tail = logic_summary
        else:
            logic_exit = None
            logic_tail = "summary line not present yet (runner still running or killed)"
    entries.append({"name": "full logic runner", "log": "checks/logs/logic.stdout.log",
                    "exists": logic.exists(), "exit": logic_exit, "tail": logic_tail,
                    "summary": logic_summary})
    negatives = read_json(DELIV / "checks" / "NEGATIVES.json") or {}
    shapes = read_json(DELIV / "checks" / "ARCHIVED-UI-SHAPES.json") or {}
    leader = read_json(DELIV / "checks" / "LEADER-PROBES-REPLAY.json") or {}
    oldver = read_json(DELIV / "checks" / "OLD-DELIVERY-VERIFICATION.json") or {}
    checks = {
        "classification": "FACT: exits and counts copied from logs; environment notes are INFERENCE where marked",
        "commands": entries,
        "sourceVerification": read_json(DELIV / "checks" / "SOURCE-VERIFICATION.json"),
        "dispatchVerification": read_json(DELIV / "checks" / "DISPATCH-VERIFY.json"),
        "noDeviceNegativeSuite": {"tests": negatives.get("tests"), "passed": negatives.get("passed"),
                                   "realSubprocessCalls": negatives.get("realSubprocessCalls"),
                                   "report": "checks/NEGATIVES.json"},
        "archivedShapeAssertions": {"allAssertionsPass": shapes.get("allAssertionsPass"),
                                    "failed": [c["name"] for c in shapes.get("assertions", []) if not c.get("ok")]},
        "leaderProbeReplay": {"scriptSources": leader.get("scriptSources"),
                               "gateAllowedOnStaleLayout": (leader.get("results", {}).get("failedLayoutStaleSendGate", {}) or {}).get("gateResult"),
                               "aStatusWithoutFinal": (leader.get("results", {}).get("A-no-assistant-final", {}) or {}).get("status"),
                               "bStatusStillRunning": (leader.get("results", {}).get("B-still-running", {}) or {}).get("status")},
        "oldDeliveryVerification": {"onlyKnownMismatch": oldver.get("onlyKnownMismatch"),
                                    "mismatched": oldver.get("mismatched"),
                                    "report": "checks/OLD-DELIVERY-VERIFICATION.json"},
        "productPatch": "none: no reproducible product red case; no App code, truncation, timeout or feature changed",
        "environmentInference": "the two Windows asset tests are slow/hang under concurrent worker load; treated as INFERENCE, never as green",
    }
    (DELIV / "checks" / "CHECKS.json").write_text(json.dumps(checks, ensure_ascii=False, indent=1), encoding="utf-8")
    return checks


if __name__ == "__main__":
    sv = read_source_verification()
    inp = build_inputs()
    checks = build_checks()
    print(json.dumps({"sourceAllMatch": (sv or {}).get("allMatch"), "inputs": inp,
                      "checks": [(c["name"], c["exit"]) for c in checks["commands"]]}, ensure_ascii=False))
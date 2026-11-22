"""Offline independent DS6 R1 review. No ADB/device subprocess calls."""
import ast
import difflib
import hashlib
import importlib.util
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path("F:/workspace/pi-mobile")
BASE = ROOT / "docs/pi-1.5-handoff"
R1 = BASE / "deepseek-workers/DS6-after-lead16-R1"
PREP = BASE / "lead/ds5-ds6-prep-2026-11-06"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def seal(directory):
    manifest = directory / "SHA256.json"
    doc = load(manifest)
    rows = doc.get("rows") or [dict(path=k, **v) for k, v in doc["files"].items()]
    reads = []
    for _ in range(2):
        bad = []
        for row in rows:
            p = directory / row["path"]
            if not p.is_file():
                bad.append({"path": row["path"], "problem": "missing"})
                continue
            data = p.read_bytes()
            if sha(data) != row["sha256"] or len(data) != row["bytes"]:
                bad.append({"path": row["path"], "problem": "hash/bytes"})
        listed = {r["path"] for r in rows}
        actual = {p.relative_to(directory).as_posix() for p in directory.rglob("*") if p.is_file()}
        reads.append({"bad": bad, "extras": sorted(actual - listed - {"SHA256.json"}),
                      "listed": len(rows), "actual": len(actual), "manifestSha256": sha(manifest.read_bytes())})
    return {"path": str(directory), "reads": reads,
            "pass": all(not x["bad"] and not x["extras"] for x in reads)}


def tree(directory, keys):
    values = {k: sha((directory / k).read_bytes()) for k in keys}
    return {"files": len(values), "sha256": sha(json.dumps(values, sort_keys=True).encode("utf-8"))}


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def main():
    env = {k: os.environ.get(k) for k in ["TEMP", "TMP", "TMPDIR", "PI_ANDROID_WORKSPACE_ROOT"]}
    assert all(Path(env[k]).resolve() == Path("D:/PiAndroidTemp/temp").resolve() for k in ["TEMP", "TMP", "TMPDIR"])
    report = {"classification": "FACT: independent read-only archive review; tests are OFFLINE_SIMULATED",
              "environment": env, "noDeviceCalls": True}
    report["deliveries"] = [seal(BASE / "deepseek-workers" / x) for x in
                             ["DS6-after-lead16", "DS6-after-lead16-R1", "DS-R-05"]]
    arc = load(R1 / "checks/ARCHIVE-HASHES.json")
    rows = arc["dumpFiles"] + arc["archiveFiles"] + [arc["commandLog"], arc["launchOriginal"]]
    checks = []
    for row in rows:
        data = Path(row["path"]).read_bytes()
        checks.append({"path": row["path"], "pass": sha(data) == row["sha256"] and len(data) == row["bytes"]})
    report["archiveReferences"] = checks
    counts = []
    for row in arc["dumpFiles"]:
        data = load(Path(row["path"]))
        counts.append({"path": row["path"], "windows": len(data),
                       "totalNodes": sum(len(w.get("content", [])) for w in data),
                       "applicationNodes": sum(len(w.get("content", [])) for w in data if w.get("type") == "APPLICATION"),
                       "piPocketNodes": sum(len(w.get("content", [])) for w in data if w.get("window-title") == "PiPocket")})
    report["dumpRecalculation"] = counts
    identities = load(PREP / "SCRIPT-IDENTITIES.json")
    report["scriptTree"] = tree(PREP / "accepted-scripts", identities["scriptFiles"])
    tests = BASE / "deepseek-workers/DS3-after-lead16-R3b/tests"
    report["testsTree"] = tree(tests, [p.relative_to(tests).as_posix() for p in tests.rglob("*") if p.is_file()])
    recipe = load(R1 / "checks/TREE-HASH-RECIPE.json")
    assert report["scriptTree"]["sha256"] == recipe["expected"]["scriptTreeSha256"]
    assert report["testsTree"]["sha256"] == recipe["expected"]["authorTestsTreeSha256"]
    ops = [json.loads(s) for s in (R1 / "OPERATIONS.jsonl").read_text(encoding="utf8").splitlines()]
    log_checks = []
    for row in ops:
        for kind in ["stdout", "stderr"]:
            if row.get(kind + "Log"):
                p = R1 / row[kind + "Log"]
                log_checks.append({"op": row["op"], "kind": kind, "pass": sha(p.read_bytes()) == row[kind + "Sha256"]})
    report["operationLogs"] = log_checks
    report["cleanupStructuredDetail"] = ops[-1]["detail"]
    report["cleanupPathCurrentlyAbsent"] = not Path(ops[-1]["detail"]["taskRoot"]).exists()
    report["reviewerP3_02Qualification"] = "OPERATIONS argv placeholder remains, but exact cleanup path/count/bytes ALREADY exist in its detail object; no new claim of missing structured fields."
    report["deviceVisibility"] = {"scope": "R1 archived sample only, NOT checked live by this reviewer",
                                  "record": load(R1 / "checks/DEVICE-STATE-R1.json")}

    old_path, new_path = R1 / "templates/collect-preflight.py", HERE / "collect-preflight.py"
    old, new = old_path.read_text(encoding="utf8"), new_path.read_text(encoding="utf8")
    before, after = module(old_path, "old_collect"), module(new_path, "new_collect")
    gate = next(n.value for n in ast.walk(ast.parse(old)) if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == "gate" for t in n.targets))
    old_gate = lambda r: eval(compile(ast.Expression(gate), "old actual gate", "eval"), {"rec": r})
    # These are explicitly controlled negative observations for the actual old gate expression.
    foreign = {"androidCliFacts": {"appNodes": 8, "hasEditText": True, "descs": []},
               "screenshot": {"error": "capture failed"}, "foreground": "com.miui.home"}
    report["oldGateControlledCounterexample"] = {"inputs": foreign, "observedGate": old_gate(foreign),
                                                "expected": False, "scope": "OFFLINE_SIMULATED gate replay"}
    assert old_gate(foreign) is True
    package = "com.pipocket.pipoc.ds6probe.debug"
    facts = {"appNodes": 8, "hasComposer": True, "hasSend": True, "navLabels": ["引擎", "设置"]}
    screenshot = {"valid": True, "size": [3200, 2136]}
    cases = []
    def check(name, fs=facts, pre=package, post=package, shot=screenshot, commands=True, expected=False):
        values = after.collection_checks(fs, package, pre, post, shot, commands)
        observed = all(values.values())
        assert observed == expected, (name, values)
        cases.append({"id": name, "expected": expected, "actual": observed, "checks": values})
    check("controlled_machine_ready_still_visual_pending", expected=True)
    check("foreign_foreground_before", pre="com.miui.home")
    check("foreign_foreground_after", post="com.miui.home")
    check("capture_failed", shot={"valid": False})
    check("unexpected_dimensions", shot={"valid": True, "size": [1200, 800]})
    check("command_nonzero", commands=False)
    for key, value in [("appNodes", 7), ("hasComposer", False), ("hasSend", False), ("navLabels", ["引擎"])]:
        fs = dict(facts, **{key: value})
        check("missing_" + key, fs=fs)
    foreign_xml = '<hierarchy><node package="com.other" class="android.widget.EditText" content-desc="发送"/></hierarchy>'
    assert after.xml_facts(foreign_xml, package)["appNodes"] == 0
    check("foreign_xml_no_target_nodes", fs=after.xml_facts(foreign_xml, package))
    for row in arc["dumpFiles"]:
        data = load(Path(row["path"]))
        assert sum(len(w.get("content", [])) for w in data if w.get("type") == "APPLICATION") == 5
    original_png = Path(arc["launchOriginal"]["path"]).read_bytes()
    assert after.png_size(original_png) == (3200, 2136)
    for payload in [b"", original_png[:24], original_png[:-3], b"not a PNG"]:
        try:
            after.png_size(payload)
        except ValueError:
            pass
        else:
            raise AssertionError("corrupt screenshot accepted")
    assert after.focus_package("mCurrentFocus=Window{a u0 " + package + "/.MainActivity}") == package
    assert after.focus_package("mCurrentFocus=Window{a u0 " + package + ".foreign/.MainActivity}") != package
    assert after.focus_package("mCurrentFocus=null") is None
    report["overlayTests"] = {"classification": "OFFLINE_SIMULATED; not Android/device proof",
                              "gateCases": cases, "pngArchiveSize": [3200, 2136], "corruptPngRejections": 4,
                              "focusCases": 3, "archivedLowNodeLayoutsRejected": 5}
    assert not any(s in new for s in ["start-server", "kill-server", '"input"', '"install"', '"am"'])
    ast.parse(new)
    patch_text = "".join(difflib.unified_diff(old.splitlines(True), new.splitlines(True),
                         fromfile="a/templates/collect-preflight.py", tofile="b/templates/collect-preflight.py"))
    (HERE / "collect-preflight.patch").write_text(patch_text, encoding="utf8", newline="")
    report["overlay"] = {"beforeSha256": sha(old_path.read_bytes()), "afterSha256": sha(new_path.read_bytes()),
                          "patchSha256": sha((HERE / "collect-preflight.patch").read_bytes()),
                          "syntaxPass": True, "scope": "diagnostic template only; native XML exact-package gate; visual pending; Dart unknown"}
    assert all(d["pass"] for d in report["deliveries"])
    assert all(x["pass"] for x in checks + log_checks)
    report["pass"] = True
    (HERE / "INDEPENDENT-REVIEW.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8")
    print(json.dumps({"pass": True, "deliveries": [(d["path"], d["reads"][0]["listed"]) for d in report["deliveries"]],
                      "gateCases": len(cases), "archiveReferences": len(checks), "logs": len(log_checks)}, ensure_ascii=False))


if __name__ == "__main__":
    main()

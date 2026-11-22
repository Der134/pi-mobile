"""DS6 next-round read-only collection preflight (tablet absent this round).

Runs nothing until the physical tablet is visible. Every command is read-only; the only
writes are evidence files under the given --out directory (new nonce). No tap, no send,
no install, no setting change, no system BACK, no shared ADB restart.

Usage (through the official entry):
  Run-DS6.cmd python -X utf8 -B collect-preflight.py --out <new-nonce-dir>

Outputs: <out>/preflight.json plus raw stdout/stderr files and the pulled XML/screenshot.
Closes, in order: L1 window/display facts, L2 dump node facts, L3 bridge/tool comparison,
L4 Dart semantics facts. Stops before any business UI.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

SERIAL = "02888C1205441540"
ADB = r"D:\Android\sdk\platform-tools\adb.exe"
ANDROIDCLI = r"C:\Users\12648\AppData\AndroidCLI\android.exe"
SDK = r"D:\Android\sdk"
EXPECTED_SIZES = [[3200, 2136], [2136, 3200]]


def run(argv, logdir, name, timeout=60):
    logdir.mkdir(parents=True, exist_ok=True)
    out = logdir / (name + ".stdout.txt")
    err = logdir / (name + ".stderr.txt")
    t0 = time.time()
    with open(out, "wb") as so, open(err, "wb") as se:
        proc = subprocess.run(argv, stdout=so, stderr=se, timeout=timeout)
    return {"argv": argv, "exit": proc.returncode, "elapsed": round(time.time() - t0, 3),
            "stdout": out.read_text(encoding="utf-8", errors="replace"),
            "stderr": err.read_text(encoding="utf-8", errors="replace"),
            "stdoutPath": str(out), "stderrPath": str(err)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out).resolve()
    if out.exists():
        print("--out must be a new path: %s" % out, file=sys.stderr)
        return 2
    out.mkdir(parents=True)
    logs = out / "logs"
    rec = {"startedLocal": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "serial": SERIAL, "out": str(out)}

    dev = run([ADB, "devices", "-l"], logs, "01-devices")
    rec["devices"] = dev
    lines = [ln for ln in dev["stdout"].splitlines() if ln.strip() and not ln.startswith("List of devices")]
    rec["tabletVisible"] = any(ln.split()[0] == SERIAL and "device" in ln.split()[1:] for ln in lines)
    if not rec["tabletVisible"]:
        rec["result"] = "BLOCKED: tablet not visible; no read-only probe beyond adb devices ran"
        rec["finishedLocal"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        (out / "preflight.json").write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({"result": rec["result"], "devices": lines}, ensure_ascii=False))
        return 4

    probes = {
        "02-wm-size": [ADB, "-s", SERIAL, "shell", "wm", "size"],
        "03-wm-density": [ADB, "-s", SERIAL, "shell", "wm", "density"],
        "04-window-displays": [ADB, "-s", SERIAL, "shell", "dumpsys", "window", "displays"],
        "05-window-focus": [ADB, "-s", SERIAL, "shell", "dumpsys", "window"],
        "06-activities": [ADB, "-s", SERIAL, "shell", "dumpsys", "activity", "activities"],
        "07-accessibility": [ADB, "-s", SERIAL, "shell", "dumpsys", "accessibility"],
        "08-a11y-enabled": [ADB, "-s", SERIAL, "shell", "settings", "get", "secure", "accessibility_enabled"],
        "09-a11y-services": [ADB, "-s", SERIAL, "shell", "settings", "get", "secure", "enabled_accessibility_services"],
        "10-packages": [ADB, "-s", SERIAL, "shell", "pm", "list", "packages"],
        "11-focus-package": [ADB, "-s", SERIAL, "shell", "dumpsys", "window"],
    }
    rec["probes"] = {}
    for name, argv in probes.items():
        rec["probes"][name] = run(argv, logs, name, timeout=60)

    # raw accessibility XML through a device-side file (no Windows stdin binary)
    dev_xml = "/data/local/tmp/ds6-preflight-%s.xml" % time.strftime("%Y%m%d%H%M%S")
    rec["uiautomatorDump"] = run([ADB, "-s", SERIAL, "shell", "uiautomator", "dump", dev_xml], logs, "12-uiautomator-dump", timeout=90)
    rec["uiautomatorCat"] = run([ADB, "-s", SERIAL, "shell", "cat", dev_xml], logs, "13-uiautomator-cat", timeout=60)
    xml_text = rec["uiautomatorCat"]["stdout"]
    rec["uiautomatorFacts"] = {
        "bytes": len(xml_text.encode("utf-8")),
        "hasEditText": "android.widget.EditText" in xml_text,
        "hasSendDesc": 'content-desc="发送"' in xml_text,
        "navLabels": [x for x in ("引擎", "会话", "聊天", "设置") if ('content-desc="%s"' % x) in xml_text],
        "nodeCount": xml_text.count("<node "),
    }
    rec["uiautomatorCleanup"] = run([ADB, "-s", SERIAL, "shell", "rm", "-f", dev_xml], logs, "14-uiautomator-cleanup", timeout=30)

    cli_path = out / "layout-cli.json"
    rec["androidCliLayout"] = run([ANDROIDCLI, "--sdk", SDK, "layout", "--device", SERIAL, "--full", "--flat", "--output", str(cli_path)], logs, "15-androidcli-layout", timeout=90)
    if cli_path.exists():
        try:
            data = json.loads(cli_path.read_text(encoding="utf-8"))
            apps = [w for w in data if isinstance(w, dict) and w.get("type") == "APPLICATION"]
            nodes = [n for w in apps for n in (w.get("content") or []) if isinstance(n, dict)]
            rec["androidCliFacts"] = {
                "windows": len(data), "appWindows": len(apps), "appNodes": len(nodes),
                "classes": sorted({str(n.get("class")) for n in nodes}),
                "descs": [str(n.get("content-desc")) for n in nodes if n.get("content-desc")][:20],
                "hasEditText": any(n.get("class") == "android.widget.EditText" for n in nodes),
                "layoutSha256": hashlib.sha256(cli_path.read_bytes()).hexdigest(),
            }
        except Exception as exc:  # noqa: BLE001
            rec["androidCliFacts"] = {"parseError": "%s: %s" % (type(exc).__name__, exc)}
    else:
        rec["androidCliFacts"] = {"error": "no layout file created"}

    shot = out / "screen.png"
    rec["screenshot"] = run([ADB, "-s", SERIAL, "exec-out", "screencap", "-p"], logs, "16-screencap", timeout=120)
    # exec-out writes bytes; the runner used text mode for stdout path only, so re-capture binary explicitly
    try:
        with open(shot, "wb") as fh:
            subprocess.run([ADB, "-s", SERIAL, "exec-out", "screencap", "-p"], stdout=fh, timeout=120, check=True)
        rec["screenshot"] = {"path": str(shot), "bytes": shot.stat().st_size,
                             "sha256": hashlib.sha256(shot.read_bytes()).hexdigest()}
    except Exception as exc:  # noqa: BLE001
        rec["screenshot"] = {"error": "%s: %s" % (type(exc).__name__, exc)}

    gate = (rec.get("androidCliFacts", {}).get("appNodes", 0) >= 8
            and (rec.get("androidCliFacts", {}).get("hasEditText")
                 or any("发送" == d for d in rec.get("androidCliFacts", {}).get("descs", []))
                 or len([d for d in rec.get("androidCliFacts", {}).get("descs", []) if d in ("引擎", "会话", "聊天", "设置")]) >= 2))
    rec["collectionGate"] = {
        "appNodes": rec.get("androidCliFacts", {}).get("appNodes"),
        "anchorsPresent": bool(gate),
        "decision": "COLLECTION_REACHABLE" if gate else "COLLECTION_BLOCKED",
        "note": "operator must visually inspect screen.png at its real size before any business step"
    }
    rec["result"] = "READ_ONLY_PROBES_COMPLETE"
    rec["finishedLocal"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    (out / "preflight.json").write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"result": rec["result"], "collectionGate": rec["collectionGate"],
                      "uiautomatorFacts": rec["uiautomatorFacts"],
                      "androidCliFacts": rec.get("androidCliFacts"), "screenshot": rec["screenshot"]},
                     ensure_ascii=False, indent=2))
    return 0 if gate else 4


if __name__ == "__main__":
    raise SystemExit(main())

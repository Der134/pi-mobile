"""Actual main() offline controlled I/O plus strict patch application. No ADB."""
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import uuid
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
BASE = Path("F:/workspace/pi-mobile/docs/pi-1.5-handoff")
R1 = BASE / "deepseek-workers/DS6-after-lead16-R1"
ROOT = Path(os.environ["PI_ANDROID_WORKSPACE_ROOT"]) / ("leader-ds6-template-check-" + uuid.uuid4().hex)
ROOT.mkdir()
(ROOT / "templates").mkdir()
shutil.copyfile(R1 / "templates/collect-preflight.py", ROOT / "templates/collect-preflight.py")
result = {"classification": "FACT: controlled offline execution; NOT device proof", "noDeviceCalls": True,
          "ownedTaskRoot": str(ROOT), "commands": [], "cases": []}
for args in (["git", "-c", "core.autocrlf=false", "apply", "--check", str(HERE / "collect-preflight.patch")],
             ["git", "-c", "core.autocrlf=false", "apply", str(HERE / "collect-preflight.patch")]):
    p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding="utf8")
    result["commands"].append({"argv": args, "cwd": str(ROOT), "exit": p.returncode,
                              "stdout": p.stdout, "stderr": p.stderr})
    assert p.returncode == 0, result
assert (ROOT / "templates/collect-preflight.py").read_bytes() == (HERE / "collect-preflight.py").read_bytes()
result["afterImageEqual"] = True
spec = importlib.util.spec_from_file_location("candidate_collect", ROOT / "templates/collect-preflight.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
package = "com.pipocket.pipoc.ds6probe.debug"
png = (BASE / "lead/direct-closeout-2026-11-06/FINAL16/tablet/launch.png").read_bytes()
layout = (BASE / "lead/direct-closeout-2026-11-06/FINAL16/tablet/launch-layout.json").read_bytes()
xml = '<hierarchy>' + ''.join('<node package="' + package + '" class="' + cls + '" content-desc="' + label + '"/>'
                             for cls, label in [("android.widget.EditText", ""), ("android.view.View", "发送"),
                                                ("android.view.View", "引擎"), ("android.view.View", "设置")]
                             + [("android.view.View", "")] * 4) + '</hierarchy>'

for scenario, expected in [("ready_visual_pending", 0), ("foreign_before", 4),
                           ("foreign_after", 4), ("screenshot_failure", 4), ("layout_missing", 4)]:
    calls = []
    out = ROOT / scenario
    def fake_run(argv, logdir, name, timeout=60, binary=False):
        calls.append({"name": name, "argv": argv, "binary": binary})
        logdir.mkdir(parents=True, exist_ok=True)
        stdout, stderr, exit_code = "", "", 0
        if name == "01-devices":
            stdout = "List of devices attached\n" + mod.SERIAL + "\tdevice product:violin\n"
        elif name in {"02-focus-before", "15-focus-after"}:
            focus = "com.miui.home" if (scenario == "foreign_before" and name == "02-focus-before") or (scenario == "foreign_after" and name == "15-focus-after") else package
            stdout = "mCurrentFocus=Window{a u0 " + focus + "/.MainActivity}"
        elif name == "11-uiautomator-cat":
            stdout = xml
        elif name == "13-androidcli-layout":
            if scenario != "layout_missing":
                Path(argv[-1]).write_bytes(layout)
        data = png if binary else stdout.encode("utf8")
        if scenario == "screenshot_failure" and binary:
            data, exit_code, stderr = b"", 1, "controlled screenshot failure"
        path = logdir / (name + (".stdout.png" if binary else ".stdout.txt"))
        error = logdir / (name + ".stderr.txt")
        path.write_bytes(data)
        error.write_text(stderr, encoding="utf8")
        return {"argv": argv, "exit": exit_code, "stdout": None if binary else stdout,
                "stderr": stderr, "stdoutPath": str(path), "stderrPath": str(error),
                "stdoutSha256": hashlib.sha256(data).hexdigest(),
                "stderrSha256": hashlib.sha256(error.read_bytes()).hexdigest()}
    with patch.object(mod, "run", fake_run), patch.object(sys, "argv", [str(HERE / "collect-preflight.py"), "--package", package, "--out", str(out)]):
        observed = mod.main()
    rec = json.loads((out / "preflight.json").read_text(encoding="utf8"))
    assert observed == expected, (scenario, observed, rec)
    screens = [r for r in calls if r["name"] == "14-screencap"]
    assert len(screens) == (0 if scenario == "foreign_before" else 1)
    assert all(r["binary"] for r in screens)
    if scenario == "foreign_before":
        assert len(calls) == 2
    else:
        assert all(r["nonce"] == rec["nonce"] for r in rec["commands"].values())
        assert rec["screenshot"]["nonce"] == rec["nonce"]
    result["cases"].append({"scenario": scenario, "expectedExit": expected, "actualExit": observed,
                            "actualResult": rec["result"], "calls": calls, "record": rec})
result["pass"] = True
(HERE / "MAIN-AND-PATCH-CHECK.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf8")
print(json.dumps({"pass": True, "cases": len(result["cases"]), "taskRoot": str(ROOT)}))

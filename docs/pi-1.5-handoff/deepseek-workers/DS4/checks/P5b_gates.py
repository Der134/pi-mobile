#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""P5b: real gates on the rebuilt 602-file source: pub get (offline), dart
analyze (text gate), and the two accepted runtime component tests."""
import json, os, subprocess, sys, time

T = r"C:\Users\12648\AppData\Local\Temp\pi-ds4-20261105-150923"
REPO = os.path.join(T, "repo")
APP = os.path.join(REPO, "app")
FIX = os.path.join(T, "fixtures")
OUT = os.path.join(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4\checks")
os.makedirs(OUT, exist_ok=True)
FLUTTER = r"F:\flutter-sdk\bin\flutter.bat"
DART = r"F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe"
base_env = dict(os.environ, CI="true", DART_SUPPRESS_ANALYTICS="true",
                FLUTTER_SUPPRESS_ANALYTICS="true", PUB_CACHE=r"C:\Users\12648\AppData\Local\Pub\Cache",
                C4_MODEL_FIX_ROOT=FIX, C4_PROVIDER_FIX_ROOT=FIX,
                TEMP=os.path.join(T, "tmp"), TMP=os.path.join(T, "tmp"), TMPDIR=os.path.join(T, "tmp"))

def run(name, argv, cwd, timeout=900):
    started = time.time()
    p = subprocess.run(argv, cwd=cwd, env=base_env, capture_output=True, text=True, timeout=timeout)
    secs = round(time.time() - started, 3)
    open(os.path.join(OUT, f"P5b-{name}.stdout.txt"), "w", encoding="utf-8").write(p.stdout)
    open(os.path.join(OUT, f"P5b-{name}.stderr.txt"), "w", encoding="utf-8").write(p.stderr)
    rec = {"name": name, "argv": argv, "cwd": cwd, "exit": p.returncode, "seconds": secs,
           "stdoutTail": p.stdout[-2500:], "stderrTail": p.stderr[-1500:]}
    print(json.dumps({"name": name, "exit": p.returncode, "seconds": secs}), flush=True)
    return rec, p

res = {"classification": "FACT", "gates": []}
# 1. pub get offline, lockfile must not change
lock = os.path.join(APP, "pubspec.lock")
import hashlib
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
lock_before = sha(lock)
rec, p = run("pub-get", [FLUTTER, "--no-version-check", "pub", "get", "--offline", "--enforce-lockfile"], APP)
rec["lockUnchanged"] = sha(lock) == lock_before
res["gates"].append(rec)
if p.returncode != 0:
    json.dump(res, open(os.path.join(OUT, "P5b-gates.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    sys.exit(1)

# 2. analyze with text gate
rec, p = run("analyze", [DART, "analyze"], APP)
text = (p.stdout + p.stderr)
rec["noIssuesFound"] = "No issues found!" in text
rec["noErrorCodes"] = " error •" not in text and " error -" not in text
res["gates"].append(rec)

# 3. two accepted runtime component tests
rec, p = run("widget-tests", [FLUTTER, "--no-version-check", "test", "--no-pub", "--no-test-assets",
                               "--reporter", "expanded",
                               "test/runtime/model_picker_lifecycle_test.dart",
                               "test/runtime/provider_form_lifecycle_test.dart"], APP)
rec["allPassed"] = p.returncode == 0 and "All tests passed!" in (p.stdout + p.stderr)
res["gates"].append(rec)

res["checks"] = {
    "pubGetExit0": res["gates"][0]["exit"] == 0,
    "lockUnchanged": res["gates"][0]["lockUnchanged"],
    "analyzeExit0": res["gates"][1]["exit"] == 0,
    "analyzeTextNoIssues": res["gates"][1]["noIssuesFound"],
    "widgetTestsExit0": res["gates"][2]["exit"] == 0,
    "widgetTestsAllPassed": res["gates"][2]["allPassed"],
}
res["pass"] = all(res["checks"].values())
res["failedChecks"] = [k for k, v in res["checks"].items() if not v]
json.dump(res, open(os.path.join(OUT, "P5b-gates.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps({"pass": res["pass"], "failed": res["failedChecks"], "checks": res["checks"]}, ensure_ascii=False))
sys.exit(0 if res["pass"] else 1)

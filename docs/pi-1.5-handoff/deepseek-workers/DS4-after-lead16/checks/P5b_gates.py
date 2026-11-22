#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""P5b (DS4-after-lead16): real gates on the FINAL 622-file candidate source:
offline pub get, dart analyze, and the accepted C4 provider/model component
tests (real SettingsManager + real ConfigStore passthrough writes)."""
import hashlib, json, os, subprocess, sys, time

T = r"C:\Users\12648\AppData\Local\Temp\ds4a16-20261106-7f3a9c"
APP = os.path.join(T, "repo", "app")
FIX = os.path.join(T, "fixtures")
OUT = r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16\checks"
os.makedirs(OUT, exist_ok=True)
FLUTTER = r"F:\flutter-sdk\bin\flutter.bat"
DART = r"F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe"
base_env = dict(os.environ, CI="true", DART_SUPPRESS_ANALYTICS="true",
                FLUTTER_SUPPRESS_ANALYTICS="true", PUB_CACHE=r"C:\Users\12648\AppData\Local\Pub\Cache",
                C4_MODEL_FIX_ROOT=FIX, C4_PROVIDER_FIX_ROOT=FIX,
                TEMP=os.path.join(T, "tmp"), TMP=os.path.join(T, "tmp"), TMPDIR=os.path.join(T, "tmp"))
os.makedirs(os.path.join(T, "tmp"), exist_ok=True)

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def run(name, argv, cwd, timeout=1200):
    started = time.time()
    p = subprocess.run(argv, cwd=cwd, env=base_env, capture_output=True, text=True, timeout=timeout)
    secs = round(time.time() - started, 3)
    open(os.path.join(OUT, f"P5b-{name}.stdout.txt"), "w", encoding="utf-8").write(p.stdout)
    open(os.path.join(OUT, f"P5b-{name}.stderr.txt"), "w", encoding="utf-8").write(p.stderr)
    rec = {"name": name, "argv": argv, "cwd": cwd, "exit": p.returncode, "seconds": secs,
           "stdoutTail": p.stdout[-3000:], "stderrTail": p.stderr[-2000:]}
    print(json.dumps({"name": name, "exit": p.returncode, "seconds": secs}), flush=True)
    return rec, p

res = {"classification": "FACT", "gates": [], "source": {
    "root": T + r"\repo", "files": sum(len(f) for _, _, f in os.walk(os.path.join(T, "repo")))},
    "fixtures": {"fixtureEngineSha256": sha(os.path.join(FIX, "fixture-engine.js")),
                 "modelsSeedSha256": sha(os.path.join(FIX, "models.seed.json"))}}
lock = os.path.join(APP, "pubspec.lock")
lock_before = sha(lock)
rec, p = run("pub-get", [FLUTTER, "--no-version-check", "pub", "get", "--offline", "--enforce-lockfile"], APP)
rec["lockUnchanged"] = sha(lock) == lock_before
res["gates"].append(rec)
if p.returncode != 0:
    json.dump(res, open(os.path.join(OUT, "P5b-gates.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    sys.exit(1)
rec, p = run("analyze", [DART, "analyze"], APP)
text = p.stdout + p.stderr
rec["noIssuesFound"] = "No issues found!" in text
rec["noErrorCodes"] = " error •" not in text and " error -" not in text
res["gates"].append(rec)
rec, p = run("widget-tests", [FLUTTER, "--no-version-check", "test", "--no-pub", "--no-test-assets",
                               "--reporter", "expanded",
                               "test/runtime/model_picker_lifecycle_test.dart",
                               "test/runtime/provider_form_lifecycle_test.dart"], APP)
rec["allPassed"] = p.returncode == 0 and "All tests passed!" in (p.stdout + p.stderr)
res["gates"].append(rec)
# verify fixture passthrough wiring, not skip
src = open(os.path.join(APP, "test/runtime/provider_form_lifecycle_test.dart"), encoding="utf-8").read()
src2 = open(os.path.join(APP, "test/runtime/model_picker_lifecycle_test.dart"), encoding="utf-8").read()
override = open(os.path.join(APP, "test/runtime/settings_override.dart"), encoding="utf-8").read()
res["fixtureBoundary"] = {
    "providerTestUsesPassthrough": "debugSettingsTransactionOverride = passthroughSettingsTransaction" in src,
    "modelTestUsesPassthrough": "debugSettingsTransactionOverride = passthroughSettingsTransaction" in src2,
    "skipTransactionUsedInTests": ("skipSettingsTransaction" in src) or ("skipSettingsTransaction" in src2),
    "passthroughDoesRealAtomicWrite": ("ConfigStore.readText" in override and "ConfigStore.atomicWrite" in override),
    "passthroughBody": override[override.index("Future<void> passthroughSettingsTransaction"):][:400],
}
res["checks"] = {
    "pubGetExit0": res["gates"][0]["exit"] == 0,
    "lockUnchanged": res["gates"][0]["lockUnchanged"],
    "analyzeExit0": res["gates"][1]["exit"] == 0,
    "analyzeTextNoIssues": res["gates"][1]["noIssuesFound"],
    "widgetTestsExit0": res["gates"][2]["exit"] == 0,
    "widgetTestsAllPassed": res["gates"][2]["allPassed"],
    "fixturesArePassthroughNotSkip": res["fixtureBoundary"]["providerTestUsesPassthrough"] and res["fixtureBoundary"]["modelTestUsesPassthrough"] and not res["fixtureBoundary"]["skipTransactionUsedInTests"],
    "analyzeZeroErrorCodes": res["gates"][1]["noErrorCodes"],
}
res["pass"] = all(res["checks"].values())
res["failedChecks"] = [k for k, v in res["checks"].items() if not v]
json.dump(res, open(os.path.join(OUT, "P5b-gates.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps({"pass": res["pass"], "failed": res["failedChecks"], "checks": res["checks"]}, ensure_ascii=False))
sys.exit(0 if res["pass"] else 1)

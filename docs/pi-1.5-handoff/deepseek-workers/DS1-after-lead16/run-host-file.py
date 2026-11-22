#!/usr/bin/env python3
"""Run ONE original host file in its own fresh process (same argv shape as the leader's run).
argv: <tempRoot> <suiteName> <fileUnderTestHost> <evidenceDir>
"""
import datetime, json, os, subprocess, sys, time

TEMP = os.path.normpath(sys.argv[1]); NAME = sys.argv[2]
FILE = sys.argv[3]; EVID = os.path.normpath(sys.argv[4])
ROOT = os.path.join(TEMP, NAME)
APP = os.path.join(ROOT, "repo", "app")
NODE = "D:/Programs/nodejs/node.exe"
ENGINE = os.path.join(ROOT, "engine", "pi-apk")
os.makedirs(EVID, exist_ok=True)
env = {k: v for k, v in os.environ.items() if not any(
    s in k.upper() for s in ["TOKEN", "SECRET", "API_KEY", "CREDENTIAL"])}
env.update({
    "TEMP": os.path.join(ROOT, "test-temp"), "TMP": os.path.join(ROOT, "test-temp"),
    "TMPDIR": os.path.join(ROOT, "test-temp"),
    "DART_SUPPRESS_ANALYTICS": "true", "FLUTTER_SUPPRESS_ANALYTICS": "true",
    "PUB_CACHE": os.path.join(os.environ.get("LOCALAPPDATA", ""), "Pub", "Cache"),
    "C1_R2_SUPPORT": os.path.join(ROOT, "c1-support"),
    "C1_R2_EVIDENCE": os.path.join(ROOT, "c1-evidence"),
    "DS1_NODE": NODE, "DS1_PI_CLI": os.path.join(ENGINE, "dist/bundle/cli.js"),
    "DS1_PI_SM": os.path.join(ENGINE, "dist/core/settings-manager.js"),
    "DS1R2_ROOT": os.path.join(ROOT, "fixtures"), "DS1R2_NODE": NODE,
    "DS1_EXCEPTION_ROOT": os.path.join(ROOT, "legacy-repro"), "DS1_EXCEPTION_NODE": NODE,
    "DS1_EXCEPTION_RESULT": os.path.join(EVID, "DS1-EXCEPTION-PROOF.json"),
    "DS1_CLOSEOUT_ROOT": ROOT, "DS1_CLOSEOUT_NODE": NODE, "DS1_CLOSEOUT_PHASE": "ds1perfile",
    "DS1_AUTH_PHASE": "ds1perfile", "DS1_AUTH_CREATE_PHASE": "ds1perfile",
    "DS1_CREATE_PHASE": "ds1perfile",
})
argv = ["F:/flutter-sdk/bin/flutter.bat", "test", "--no-pub", "--machine",
        "--concurrency=1", "test/host/" + FILE]
PLAIN = os.environ.get("ONE_PLAIN_NAME") or (sys.argv[5] if len(sys.argv) > 5 else "")
if PLAIN:
    argv += ["--plain-name", PLAIN]
tag = FILE.replace(".dart", "") + ("__" + PLAIN.replace(" ", "-").replace("/", "-")[:60] if PLAIN else "")
outp = os.path.join(EVID, "perfile-" + tag + ".stdout.jsonl")
errp = os.path.join(EVID, "perfile-" + tag + ".stderr")
started = datetime.datetime.now().astimezone().isoformat()
tick = time.monotonic()
with open(outp, "wb") as a, open(errp, "wb") as b:
    p = subprocess.Popen(argv, cwd=APP, env=env, stdout=a, stderr=b, creationflags=0x08000000)
    try:
        code = p.wait(timeout=900)
    except subprocess.TimeoutExpired:
        p.kill()
        code = -999
seconds = time.monotonic() - tick
json.dump({"argv": argv, "cwd": APP, "startedAt": started, "seconds": seconds, "exit": code,
           "file": FILE, "roots": {"temp": TEMP, "suite": ROOT},
           "env": {k: env[k] for k in sorted(env) if k.startswith(("DS1", "C1_R2"))}},
          open(os.path.join(EVID, "perfile-" + tag + "-COMMAND.json"), "w", encoding="utf-8"),
          indent=2, ensure_ascii=False)
print(json.dumps({"file": FILE, "exit": code, "seconds": round(seconds, 1)}))

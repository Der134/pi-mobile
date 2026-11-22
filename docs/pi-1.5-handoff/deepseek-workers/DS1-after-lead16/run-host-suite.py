#!/usr/bin/env python3
"""Re-run the ORIGINAL 9 host files (34 visible cases) on the final candidate bytes.

Same argv shape as the leader's FINAL16 host run, same per-case gates (nothing enlarged),
same fixture semantics; only the roots point at this worker's own TEMP.
argv: <tempRoot> <suiteName> <evidenceDir> [extra flutter args...]
"""
import datetime, hashlib, json, os, subprocess, sys, time

TEMP = os.path.normpath(sys.argv[1]); NAME = sys.argv[2]; EVID = os.path.normpath(sys.argv[3])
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
    "DS1_CLOSEOUT_ROOT": ROOT, "DS1_CLOSEOUT_NODE": NODE, "DS1_CLOSEOUT_PHASE": "ds1final",
    "DS1_AUTH_PHASE": "ds1final", "DS1_AUTH_CREATE_PHASE": "ds1final",
    "DS1_CREATE_PHASE": "ds1final",
})
names = ["test/host/" + f for f in sorted(os.listdir(os.path.join(APP, "test", "host")))
         if f.endswith(".dart")]
argv = ["F:/flutter-sdk/bin/flutter.bat", "test", "--no-pub", "--machine",
        "--concurrency=1", *names, *sys.argv[4:]]
outp = os.path.join(EVID, "host.stdout.jsonl")
errp = os.path.join(EVID, "host.stderr")
started = datetime.datetime.now().astimezone().isoformat()
tick = time.monotonic()
with open(outp, "wb") as a, open(errp, "wb") as b:
    p = subprocess.Popen(argv, cwd=APP, env=env, stdout=a, stderr=b, creationflags=0x08000000)
    code = p.wait(timeout=1800)
seconds = time.monotonic() - tick
json.dump({"argv": argv, "cwd": APP, "startedAt": started, "seconds": seconds, "exit": code,
           "fileCount": len(names), "roots": {"temp": TEMP, "suite": ROOT},
           "env": {k: env[k] for k in sorted(env) if k.startswith(("DS1", "C1_R2"))}},
          open(os.path.join(EVID, "host-COMMAND.json"), "w", encoding="utf-8"), indent=2,
          ensure_ascii=False)
print(json.dumps({"exit": code, "seconds": round(seconds, 3), "files": len(names)}))

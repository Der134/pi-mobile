#!/usr/bin/env python3
"""Run ONE original host case in its own new process with an in-process observer.

Reproduces the leader's failing case with the ORIGINAL test file bytes and the ORIGINAL
120 s gate: no timeout is enlarged, no assertion removed, no asset shrunk.
Observer uses psutil (no shell spawning) and two cadences so measurement overhead is bounded:
  - cheap phase/existence signals + process CPU every 250 ms
  - full recursive file/byte walk every 2 s (labelled walk=true)
argv: <mode> <tempRoot> <expName> <evidenceDir>
"""
import datetime, hashlib, json, os, subprocess, sys, threading, time
import psutil

MODE = sys.argv[1]
TEMP_ROOT = os.path.normpath(sys.argv[2])
EXP_NAME = sys.argv[3]
EVID = os.path.normpath(sys.argv[4])
ROOT = os.path.normpath(os.path.join(TEMP_ROOT, EXP_NAME))
REPO_APP = os.path.join(ROOT, "repo", "app")
NODE = r"D:\Programs\nodejs\node.exe"
FLUTTER = r"F:\flutter-sdk\bin\flutter.bat"
os.makedirs(EVID, exist_ok=True)

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

env = {k: v for k, v in os.environ.items() if not any(
    s in k.upper() for s in ["TOKEN", "SECRET", "API_KEY", "CREDENTIAL"])}
env.update({"PUB_CACHE": os.path.join(os.environ.get("LOCALAPPDATA", ""), "Pub", "Cache"),
            "DART_SUPPRESS_ANALYTICS": "true", "FLUTTER_SUPPRESS_ANALYTICS": "true",
    "PUB_CACHE": os.path.join(os.environ.get("LOCALAPPDATA", ""), "Pub", "Cache")})
if MODE == "r2-fresh":
    env["DS1R2_ROOT"] = os.path.join(ROOT, "fixtures")
    env["DS1R2_NODE"] = NODE
    names = ["test/host/ds1_r2_exception_host.dart"]
    plain = "fresh case fresh keeps the common settings lock contract"
    support = json.load(open(os.path.join(ROOT, "fixtures", "cases.json"), encoding="utf-8"))["cases"][0]["support"]
elif MODE == "probe-budget":
    env["DS1_PROBE_ROOT"] = ROOT
    env["DS1_PROBE_NODE"] = NODE
    env["DS1_PROBE_OUT"] = os.path.join(EVID, "probe1.json")
    names = ["test/probe/ds1_budget_probe_test.dart"]
    plain = None
    support = os.path.join(ROOT, "probe-first-save", "support")
elif MODE == "probe-guard":
    env["DS1_PROBE_ROOT"] = ROOT
    env["DS1_PROBE_NODE"] = NODE
    env["DS1_PROBE_OUT"] = os.path.join(EVID, "probe2.json")
    names = ["test/probe/ds1_guard_probe_test.dart"]
    plain = None
    support = os.path.join(ROOT, "probeA", "support")
elif MODE in ("orphan-attempt", "orphan-recover"):
    env["DS1_ORPHAN_ROOT"] = ROOT
    env["DS1_ORPHAN_SUPPORT"] = os.path.join(TEMP_ROOT, "repro4-closeout", "repro-first-save", "support")
    env["DS1_ORPHAN_MODE"] = "attempt" if MODE == "orphan-attempt" else "recover"
    env["DS1_ORPHAN_OUT"] = os.path.join(EVID, MODE + "-" + EXP_NAME + ".json")
    names = ["test/probe/ds1_orphan_probe_test.dart"]
    plain = None
    support = env["DS1_ORPHAN_SUPPORT"]
    env["DS1_PROBE_ROOT"] = ROOT
elif MODE == "flush-attribution":
    names = []
    plain = None
    support = os.path.join(ROOT, "attrib")
elif MODE == "closeout-first-save":
    env["DS1_CLOSEOUT_ROOT"] = ROOT
    env["DS1_CLOSEOUT_NODE"] = NODE
    env["DS1_CLOSEOUT_PHASE"] = "repro"
    names = ["test/host/leader_settings_closeout_test.dart"]
    plain = "first save prepares bundled runtime then takes the common lock"
    support = os.path.join(ROOT, "repro-first-save", "support")
else:
    raise ValueError(MODE)
env.update({"TEMP": os.path.join(ROOT, "test-temp"), "TMP": os.path.join(ROOT, "test-temp"),
            "TMPDIR": os.path.join(ROOT, "test-temp")})
os.makedirs(env["TEMP"], exist_ok=True)

if MODE == "flush-attribution":
    argv = ["F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe",
            "run", "tool/ds1_flush_probe.dart", REPO_APP,
            os.path.join(ROOT, "attrib"), "1500"]
elif plain is None:
    argv = [FLUTTER, "test", "--no-pub", "--machine", "--concurrency=1", *names]
else:
    argv = [FLUTTER, "test", "--no-pub", "--machine", "--concurrency=1", *names,
            "--plain-name", plain]
out_path = os.path.join(EVID, MODE + "-" + EXP_NAME + ".stdout.jsonl")
err_path = os.path.join(EVID, MODE + "-" + EXP_NAME + ".stderr")
obs_path = os.path.join(EVID, MODE + "-" + EXP_NAME + "-OBSERVE.jsonl")
cmd_path = os.path.join(EVID, MODE + "-" + EXP_NAME + "-COMMAND.json")
started = datetime.datetime.now().astimezone().isoformat()
tick = time.monotonic()
WALK_EVERY = 0.0 if MODE in ("probe-guard", "orphan-attempt", "orphan-recover") else 2.0
samples = []
stop = threading.Event()

def walk_stats(path):
    files = dirs = 0
    total = 0
    newest = 0.0
    try:
        for base, sub, fs in os.walk(path):
            dirs += len(sub)
            for name in fs:
                files += 1
                try:
                    st = os.stat(os.path.join(base, name))
                    total += st.st_size
                    newest = max(newest, st.st_mtime)
                except OSError:
                    pass
    except OSError:
        return None
    return {"files": files, "dirs": dirs, "bytes": total,
            "newestEpoch": round(newest, 3),
            "newestAgeMs": round((time.time() - newest) * 1000) if newest else None}

def phases(sup):
    out = {}
    if not os.path.isdir(sup):
        return {"supportExists": False}
    out["supportExists"] = True
    for entry in os.listdir(sup):
        if entry.startswith(".engine-assets-staging-"):
            st = os.path.join(sup, entry)
            out["staging"] = entry
            out["stagingPiInstalled"] = os.path.exists(os.path.join(st, "pi-apk", ".installed"))
            out["stagingNpmInstalled"] = os.path.exists(os.path.join(st, "npm", ".installed"))
            for sub in ("pi-apk", "npm"):
                p = os.path.join(st, sub)
                if os.path.isdir(p):
                    try:
                        out["stagingTop_" + sub] = len(os.listdir(p))
                    except OSError:
                        pass
    out["destPiApk"] = os.path.isdir(os.path.join(sup, "pi-apk"))
    out["destNpm"] = os.path.isdir(os.path.join(sup, "npm"))
    out["nodeLibs"] = os.path.isdir(os.path.join(sup, "node_libs"))
    out["activeMarker"] = os.path.exists(os.path.join(sup, ".engine-assets-active.json"))
    out["journal"] = os.path.exists(os.path.join(sup, ".engine-assets-journal.json"))
    out["lockDir"] = os.path.exists(os.path.join(sup, "pihome", "settings.json.lock"))
    s = os.path.join(sup, "pihome", "settings.json")
    if os.path.exists(s):
        b = open(s, "rb").read()
        out["settingsBytes"] = len(b)
        out["settingsSha16"] = hashlib.sha256(b).hexdigest()[:16]
    return out

def cpu_ms(root_pid):
    total = 0.0
    n = 0
    seen = {}
    try:
        root = psutil.Process(root_pid)
        pids = [root] + root.children(recursive=True)
        for pr in pids:
            try:
                ct = pr.cpu_times()
                u = (ct.user + ct.system) * 1000.0
                total += u
                n += 1
                seen[pr.pid] = {"name": pr.name(), "cpuMs": round(u), "rss": pr.memory_info().rss}
            except psutil.Error:
                pass
    except psutil.Error:
        pass
    return round(total), n, seen

def observer(root_pid):
    i, last_walk, last_walk_path = 0, 0.0, None
    while not stop.is_set():
        i += 1
        now = time.monotonic()
        cpu, nproc, seen = cpu_ms(root_pid)
        rec = {"i": i, "tMs": round((now - tick) * 1000),
               "wall": datetime.datetime.now().astimezone().isoformat(timespec="milliseconds"),
               "cpuMsTotal": cpu, "cpuProcs": nproc,
               "procs": {k: v for k, v in list(seen.items())[:12]},
               "phases": phases(support)}
        # A recursive walk holds directory handles; on Windows that can make the product's
        # staging->dest rename fail with ERROR_ACCESS_DENIED. Only walk where no commit
        # rename is expected, and never during the install-performing probes.
        if WALK_EVERY and now - last_walk >= WALK_EVERY:
            rec["walk"] = walk_stats(support)
            last_walk = now
        samples.append(rec)
        with open(obs_path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        stop.wait(0.25)

with open(out_path, "wb") as a, open(err_path, "wb") as b:
    p = subprocess.Popen(argv, cwd=REPO_APP, env=env, stdout=a, stderr=b,
                         creationflags=0x08000000)  # CREATE_NO_WINDOW
    th = threading.Thread(target=observer, args=(p.pid,), daemon=True)
    th.start()
    t0 = tick
    try:
        code = p.wait(timeout=1500)
    except subprocess.TimeoutExpired:
        p.kill()
        code = -999
    stop.set()
    th.join(timeout=20)
seconds = time.monotonic() - t0
json.dump({"mode": MODE, "exp": EXP_NAME, "argv": argv, "cwd": REPO_APP, "env": {
               k: env[k] for k in ("DS1R2_ROOT", "DS1R2_NODE", "DS1_CLOSEOUT_ROOT",
                                   "DS1_CLOSEOUT_NODE", "DS1_CLOSEOUT_PHASE") if k in env},
           "startedAt": started, "seconds": seconds, "exit": code,
           "supportWatched": support,
           "probeSink": env.get("DS1_PROBE_OUT") or env.get("DS1_ORPHAN_OUT"),
           "testFileSha256": {n: (sha(os.path.join(REPO_APP, n)) if os.path.exists(os.path.join(REPO_APP, n)) else None) for n in names}},
          open(cmd_path, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
with open(obs_path, "w", encoding="utf-8") as f:
    for s in samples:
        f.write(json.dumps(s, ensure_ascii=False) + "\n")

events = []
for line in open(out_path, encoding="utf-8", errors="replace"):
    line = line.strip()
    if not line:
        continue
    try:
        v = json.loads(line)
    except json.JSONDecodeError:
        continue
    if isinstance(v, dict):
        events.append(v)
rt0 = next((e.get("time") for e in events if e.get("type") == "start"), 0)
tests, errs, prints = {}, [], []
for e in events:
    ty = e.get("type")
    if ty == "testStart":
        tests[e["test"]["id"]] = {"name": e["test"]["name"], "runnerStartMs": e.get("time", 0) - rt0}
    elif ty == "testDone":
        tests.setdefault(e["testID"], {}).update(result=e["result"], hidden=e.get("hidden"),
                                                 skipped=e.get("skipped"),
                                                 runnerEndMs=e.get("time", 0) - rt0)
    elif ty == "error":
        errs.append({"testID": e.get("testID"), "error": e.get("error"),
                     "isFailure": e.get("isFailure"), "runnerMs": e.get("time", 0) - rt0})
    elif ty == "print":
        prints.append({"testID": e.get("testID"), "runnerMs": e.get("time", 0) - rt0,
                       "message": e.get("message")})
res = {"mode": MODE, "exp": EXP_NAME, "exit": code, "processSeconds": round(seconds, 3),
       "runnerStartedAt": started, "supportWatched": support,
       "counts": {k: sum(1 for v in tests.values() if not v.get("hidden") and v.get("result") == k)
                  for k in ["success", "failure", "error"]},
       "tests": list(tests.values()), "errors": errs, "prints": prints,
       "samples": len(samples),
       "lastSample": samples[-1] if samples else None}
json.dump(res, open(os.path.join(EVID, MODE + "-" + EXP_NAME + "-RESULT.json"), "w",
                    encoding="utf-8"), indent=2, ensure_ascii=False)
print(json.dumps({"mode": MODE, "exp": EXP_NAME, "exit": code,
                  "seconds": round(seconds, 1), "counts": res["counts"],
                  "errors": [e["error"][:200] for e in errs]}, ensure_ascii=False))

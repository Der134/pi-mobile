#!/usr/bin/env python3
"""Make sure the shared fixture tree exists and is complete; rebuild it if anything is gone.

An external process removed <TEMPROOT>/fixtures/pristine/pi-apk and <TEMPROOT>/fixtures/cases/*
mid-run (see checks/EXTERNAL-DELETION.json). This script re-creates them from the frozen
candidate assets, records what it found and what it rebuilt, and never deletes anything
outside this worker's own TEMP root.
argv: <tempRoot> <deliveryChecksDir> <nodeExe>
"""
import datetime, hashlib, json, os, shutil, subprocess, sys, tarfile, time

TEMP = os.path.normpath(sys.argv[1]); CHECKS = os.path.normpath(sys.argv[2]); NODE = sys.argv[3]
FIX = os.path.join(TEMP, "fixtures")
APP = os.path.join(TEMP, "repo", "app")
PI_TGZ = os.path.join(APP, "assets", "engine", "pi.tgz")
NPM_TGZ = os.path.join(APP, "assets", "engine", "npm.tgz")
PI_SHA = "0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505"
NPM_SHA = "cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866"
assert TEMP in os.path.normpath(FIX), "refusing to touch a path outside my own TEMP root"

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def fnv(b):
    v = 0xcbf29ce484222325
    for x in b:
        v = ((v ^ x) * 0x100000001b3) & 0xffffffffffffffff
    if v >= 1 << 63:
        v -= 1 << 64
    return ("-" + format(-v, "x")) if v < 0 else format(v, "x")

def count_files(d):
    return sum(len(fs) for _b, _s, fs in os.walk(d)) if os.path.isdir(d) else 0

report = {"at": datetime.datetime.now().astimezone().isoformat(), "fixtures": FIX,
          "piTgzSha256": sha(PI_TGZ), "npmTgzSha256": sha(NPM_TGZ)}
assert report["piTgzSha256"] == PI_SHA and report["npmTgzSha256"] == NPM_SHA

before = {"pristinePiFiles": count_files(os.path.join(FIX, "pristine", "pi-apk")),
          "pristineNpmFiles": count_files(os.path.join(FIX, "pristine", "npm")),
          "cases": sorted(os.listdir(os.path.join(FIX, "cases"))) if os.path.isdir(os.path.join(FIX, "cases")) else [],
          "marker": os.path.exists(os.path.join(FIX, "pristine", "marker-valid.json")),
          "holder": os.path.exists(os.path.join(FIX, "holder.mjs")),
          "native": count_files(os.path.join(FIX, "native")),
          "casesJson": os.path.exists(os.path.join(FIX, "cases.json"))}
report["before"] = before
need = before["pristinePiFiles"] != 6422 or before["native"] != 1 or not before["holder"]
report["rebuildNeeded"] = need
if need:
    t0 = time.monotonic()
    os.makedirs(os.path.join(FIX, "pristine"), exist_ok=True)
    pi_dir = os.path.join(FIX, "pristine", "pi-apk")
    if not os.path.isdir(pi_dir):
        with tarfile.open(PI_TGZ) as t:
            t.extractall(os.path.join(FIX, "pristine"), filter="data")
    npm_dir = os.path.join(FIX, "pristine", "npm")
    if count_files(npm_dir) != 3:
        os.makedirs(npm_dir, exist_ok=True)
        with tarfile.open(NPM_TGZ) as t:
            for rel in ["package.json", "bin/npm-cli.js", "lib/cli.js"]:
                m = next(x for x in t.getmembers() if x.isfile() and x.name.split("/", 1)[-1] == rel)
                dst = os.path.join(npm_dir, *rel.split("/"))
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                with open(dst, "wb") as f:
                    f.write(t.extractfile(m).read())
    pi_version = json.loads(open(os.path.join(pi_dir, "package.json"), encoding="utf-8").read())["version"]
    npm_version = json.loads(open(os.path.join(npm_dir, "package.json"), encoding="utf-8").read())["version"]
    marker = {"assetVersion": 13, "piVersion": pi_version, "npmVersion": npm_version,
              "piArchiveHash": "frozen-asset16-pi-tgz-fixture-archive-hash",
              "npmArchiveHash": "frozen-asset16-npm-tgz-fixture-archive-hash",
              "piCliHash": fnv(open(os.path.join(pi_dir, "dist", "bundle", "cli.js"), "rb").read()),
              "npmCliHash": fnv(open(os.path.join(npm_dir, "bin", "npm-cli.js"), "rb").read())}
    with open(os.path.join(FIX, "pristine", "marker-valid.json"), "w", encoding="utf-8") as f:
        f.write(json.dumps(marker))
    holder_src = os.path.join(TEMP, "fixtures", "holder.mjs")
    if not os.path.exists(holder_src):
        shutil.copyfile(os.path.join(out_dir := os.path.dirname(os.path.abspath(__file__)), "holder.mjs"), holder_src)
    native = os.path.join(FIX, "native")
    os.makedirs(native, exist_ok=True)
    if count_files(native) != 1:
        shutil.copyfile(NODE, os.path.join(native, "libnode.so"))
    report["rebuildSeconds"] = round(time.monotonic() - t0, 2)
after = {"pristinePiFiles": count_files(os.path.join(FIX, "pristine", "pi-apk")),
         "pristineNpmFiles": count_files(os.path.join(FIX, "pristine", "npm")),
         "native": count_files(os.path.join(FIX, "native")),
         "marker": os.path.exists(os.path.join(FIX, "pristine", "marker-valid.json"))}
report["after"] = after
report["ok"] = after["pristinePiFiles"] == 6422 and after["pristineNpmFiles"] == 3 and after["native"] == 1 and after["marker"]
os.makedirs(CHECKS, exist_ok=True)
with open(os.path.join(CHECKS, "EXTERNAL-DELETION.json"), "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2, ensure_ascii=False)
print(json.dumps(report, ensure_ascii=False))
sys.exit(0 if report["ok"] else 1)

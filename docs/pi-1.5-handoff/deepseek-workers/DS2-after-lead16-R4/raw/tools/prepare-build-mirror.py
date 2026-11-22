#!/usr/bin/env python
"""P7-1: build an isolated build mirror of src/app with a unique debug identity.

Mirror copies the corrected source (build inputs only), applies the documented
build-only debug identity overlay (applicationIdSuffix .ds2r4.debug, synthetic
unused release placeholders, machine-local local.properties), and records a source
manifest so the built APK can be traced back to exactly these bytes.

The product source in src/app is NOT modified by this step.
"""
import hashlib
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src", "app")
MIRROR = os.path.join(ROOT, "work", "build-mirror", "app")
OUT = os.path.join(ROOT, "checks", "P7-mirror.json")
SRC_MANIFEST = os.path.join(ROOT, "work", "build-mirror", "SOURCE-MANIFEST.json")
SKIP_DIRS = {"build", ".dart_tool", ".gradle", ".gradle-stale", ".gradle-home",
             ".gradle-home-b", ".idea"}
SKIP_FILES = {"key.properties", "local.properties"}
PACKAGE = "com.pipocket.pipoc.ds2r4.debug"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def main():
    problems = []
    if os.path.isdir(MIRROR) and os.listdir(MIRROR):
        shutil.rmtree(MIRROR)
    os.makedirs(os.path.join(ROOT, "work", "build-mirror"), exist_ok=True)
    rows = []
    for base, dirs, files in os.walk(SRC):
        rel_base = os.path.relpath(base, SRC)
        parts = [] if rel_base == "." else rel_base.split(os.sep)
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".gradle")]
        target_dir = os.path.join(MIRROR, *parts)
        os.makedirs(target_dir, exist_ok=True)
        for name in files:
            if name in SKIP_FILES:
                continue
            src = os.path.join(base, name)
            rel = os.path.relpath(src, SRC).replace(os.sep, "/")
            dst = os.path.join(MIRROR, rel.replace("/", os.sep))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
            rows.append({"path": rel, "bytes": os.path.getsize(src),
                         "sha256": sha256_file(src)})
    out = {"mirror": MIRROR, "sourceFiles": len(rows), "problems": problems,
           "package": PACKAGE, "overlays": {}}
    with open(SRC_MANIFEST, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"source": SRC, "files": rows}, f, ensure_ascii=False)
        f.write("\n")
    # 1. build-only debug identity overlay
    gradle = os.path.join(MIRROR, "android", "app", "build.gradle.kts")
    with open(gradle, "rb") as f:
        before = f.read()
    needle = b'applicationIdSuffix = ".debug"'
    if before.count(needle) != 1:
        problems.append("applicationIdSuffix needle count != 1")
    after = before.replace(needle, b'applicationIdSuffix = ".ds2r4.debug"')
    with open(gradle, "wb") as f:
        f.write(after)
    out["overlays"]["android/app/build.gradle.kts"] = {
        "beforeSha256": hashlib.sha256(before).hexdigest(),
        "afterSha256": hashlib.sha256(after).hexdigest(),
        "change": "debug applicationIdSuffix .debug -> .ds2r4.debug (build-only)",
    }
    # 2. synthetic unused release placeholders (never real credentials)
    key_config = os.path.join(MIRROR, "android", "key.properties")
    if os.path.exists(key_config):
        problems.append("mirror unexpectedly has key.properties")
    with open(key_config, "w", encoding="utf-8", newline="\n") as f:
        f.write("keyAlias=unused-debug-build\nkeyPassword=unused-debug-build\n"
                "storeFile=unused-release.keystore\nstorePassword=unused-debug-build\n")
    out["overlays"]["android/key.properties"] = {
        "syntheticUnusedPlaceholders": True,
        "realCredentials": False,
    }
    # 3. machine-local SDK configuration (omitted from the sealed source)
    local_props = os.path.join(MIRROR, "android", "local.properties")
    with open(local_props, "w", encoding="utf-8", newline="\n") as f:
        f.write("sdk.dir=D:/Android/sdk\nflutter.sdk=F:/flutter-sdk\n")
    out["overlays"]["android/local.properties"] = {
        "sdkDir": "D:/Android/sdk", "flutterSdk": "F:/flutter-sdk",
        "machineLocal": True,
    }
    out["sourceManifest"] = SRC_MANIFEST
    out["ok"] = not problems
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps({
        "result": OUT,
        "mirror": MIRROR,
        "sourceFiles": len(rows),
        "package": PACKAGE,
        "overlays": out["overlays"],
        "problems": problems,
    }, ensure_ascii=False, indent=2))
    sys.exit(0 if not problems else 1)


if __name__ == "__main__":
    main()

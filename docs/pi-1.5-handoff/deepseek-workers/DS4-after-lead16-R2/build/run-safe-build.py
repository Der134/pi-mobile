
#!/usr/bin/env python
"""Safe wrapper for the official BUNDLE-V2 build entry.

The official build-current-runtime-bundle.mjs starts with rmSync(dist/bundle).
This wrapper checks every required input exists (and records hashes) BEFORE
invoking it, so a missing companion/input can never leave the engine tree with
its bundle deleted.

Usage: run-safe-build.py <pi-apk-dir> <esbuild-dir>
"""
import hashlib, json, os, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
OFFICIAL = HERE / "build-current-runtime-bundle.mjs"
COMPANION = HERE / "official-oauth-load.ts"
NODE = os.environ.get("DS4_NODE", r"D:/Programs/nodejs/node.exe")
sha = lambda b: hashlib.sha256(b).hexdigest()

def main():
    if len(sys.argv) != 3:
        print("usage: run-safe-build.py <pi-apk-dir> <esbuild-dir>", file=sys.stderr)
        return 2
    apk = Path(sys.argv[1]).resolve()
    esbuild = Path(sys.argv[2]).resolve()
    required = [
        OFFICIAL, COMPANION, apk / "dist/cli.js", apk / "dist/index.js", apk / "dist/rpc-entry.js",
        apk / "dist/utils/image-resize-worker.js", apk / "dist/extensions/codemode/worker.js",
        apk / "node_modules/@earendil-works/pi-ai/dist/api/bedrock-converse-stream.js",
        apk / "node_modules/@earendil-works/pi-ai/dist/auth/oauth/anthropic.js",
        apk / "node_modules/@earendil-works/pi-ai/dist/api/bedrock-converse-stream.lazy.js",
        apk / "node_modules/@earendil-works/pi-ai/dist/auth/oauth/load.js",
        esbuild / "package.json",
    ]
    record = {"at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "argv": sys.argv, "cwd": os.getcwd(),
              "apk": str(apk), "esbuild": str(esbuild), "inputs": []}
    missing = []
    for p in required:
        entry = {"path": str(p), "exists": p.is_file(), "sha256": (sha(p.read_bytes()) if p.is_file() else None)}
        record["inputs"].append(entry)
        if not entry["exists"]:
            missing.append(str(p))
    record["missing"] = missing
    (HERE / "PREFLIGHT-LATEST.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    if missing:
        print("PREFLIGHT FAILED, build not started: " + "; ".join(missing), file=sys.stderr)
        return 1
    print("preflight ok: " + str(len(required)) + " inputs present; starting official build")
    r = subprocess.run([NODE, str(OFFICIAL), str(apk), str(esbuild)], cwd=HERE)
    return r.returncode

if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python
"""P10: install a local fixture file into the App's extensions dir and verify sha256.

Usage: python install-fixture.py <local ts file>
"""
import base64
import hashlib
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
ADB = r"D:\Android\sdk\platform-tools\adb.exe"
SERIAL = "emulator-5608"
PKG = "com.pipocket.pipoc.ds2r4.debug"
OUT = os.path.join(ROOT, "checks", "P10-fixture-install.json")
TARGET = "files/pihome/extensions/matrix-faux.ts"


def adb(args, timeout=180):
    cp = subprocess.run([ADB, "-s", SERIAL] + args, stdin=subprocess.DEVNULL,
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
    return {"exit": cp.returncode,
            "stdout": cp.stdout.decode("utf-8", "replace"),
            "stderr": cp.stderr.decode("utf-8", "replace")}


def run_as(cmd, timeout=180):
    return adb(["shell", "run-as %s sh -c '%s'" % (PKG, cmd.replace("'", "'\"'\"'"))],
               timeout=timeout)


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: install-fixture.py <file>")
    path = sys.argv[1]
    data = open(path, "rb").read()
    sha = hashlib.sha256(data).hexdigest()
    b64 = base64.b64encode(data).decode("ascii")
    run_as("mkdir -p files/pihome/extensions", timeout=60)
    run_as(": > " + TARGET, timeout=60)
    run_as("printf '%%s' '%s' | base64 -d > %s" % (b64, TARGET), timeout=180)
    got = (run_as("sha256sum " + TARGET, timeout=60)["stdout"] or "").strip().split(" ")[0]
    size = (run_as("wc -c " + TARGET, timeout=60)["stdout"] or "").strip()
    result = {"local": path, "bytes": len(data), "sha256": sha,
              "deviceSha256": got, "deviceBytes": size,
              "match": got == sha, "target": TARGET}
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if result["match"] else 1)


if __name__ == "__main__":
    main()

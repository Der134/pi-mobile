#!/usr/bin/env python
"""Round-5: put the sealed R2 fixture files (sample.initial.ts + tsconfig.json) into the
real project workspace so TypeScript actually reports TS6133 (noUnusedLocals) and the
fixture can obtain an identity. Test workspace only; sealed inputs are read-only."""
import hashlib
import json
import os
import shutil
import subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
ADB = r"D:\Android\sdk\platform-tools\adb.exe"
SERIAL = "emulator-5608"
PKG = "com.pipocket.pipoc.ds2r4.debug"
PROJECT = "/storage/emulated/0/Android/data/%s/files/project-ds2r4" % PKG
SRC = r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS2-R2\ds6\fixture"
STAGE = os.path.join(ROOT, "work", "project-fixtures")
OUT = os.path.join(ROOT, "checks", "P10-project-fixtures.json")
FILES = ("sample.initial.ts", "tsconfig.json")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def adb(args, timeout=180):
    cp = subprocess.run([ADB, "-s", SERIAL] + args, stdin=subprocess.DEVNULL,
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
    return {"exit": cp.returncode, "stdout": cp.stdout.decode("utf-8", "replace"),
            "stderr": cp.stderr.decode("utf-8", "replace")}


def main():
    os.makedirs(STAGE, exist_ok=True)
    out = {"files": {}, "problems": []}
    for name in FILES:
        src = os.path.join(SRC, name)
        dst = os.path.join(STAGE, name)
        shutil.copyfile(src, dst)
        push = adb(["push", dst, "%s/%s" % (PROJECT, name)], timeout=180)
        device_sha = adb(["shell", "sha256sum %s/%s" % (PROJECT, name)], timeout=60)["stdout"]
        got = device_sha.strip().split(" ")[0] if device_sha.strip() else ""
        want = sha256_file(dst)
        out["files"][name] = {"src": src, "bytes": os.path.getsize(dst),
                             "sha256": want, "deviceSha256": got,
                             "match": got == want, "pushExit": push["exit"]}
        if got != want:
            out["problems"].append("mismatch:" + name)
    # also update sample.ts from the new initial so the fixture restore target is identical
    adb(["shell", "cp %s/sample.initial.ts %s/sample.ts" % (PROJECT, PROJECT)], timeout=60)
    out["sampleSha"] = adb(["shell", "sha256sum %s/sample.ts" % PROJECT], timeout=60)["stdout"]
    out["ok"] = not out["problems"]
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps(out, ensure_ascii=False, indent=2))
    raise SystemExit(0 if out["ok"] else 1)


if __name__ == "__main__":
    main()

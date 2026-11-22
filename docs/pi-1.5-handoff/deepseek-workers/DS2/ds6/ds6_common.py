"""DS6 shared helpers: fail-closed expectation loading and adb access.

DS2 handoff. No device operation is performed by importing this module.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys


class Blocked(Exception):
    """Raised when a pre-condition cannot be proven; callers must record UNKNOWN, never PASS."""


def load_expect(path):
    with open(path, encoding="utf-8") as f:
        exp = json.load(f)
    required = ["candidateApkSha256", "candidateApkKind", "assetTgzSha256",
                "assetManifestSha256", "nativeLibSha256", "lensBundleFiles",
                "lensManifestVersion", "piLensVersion", "lensToolCount"]
    missing = [k for k in required if not exp.get(k)]
    if missing:
        raise Blocked("EXPECTED.json missing required values: " + ", ".join(missing))
    return exp


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def find_adb(explicit=None):
    if explicit:
        return explicit
    found = shutil.which("adb")
    if found:
        return found
    for cand in [r"D:\Android\sdk\platform-tools\adb.exe",
                 r"C:\Android\sdk\platform-tools\adb.exe"]:
        if os.path.isfile(cand):
            return cand
    raise Blocked("adb not found; pass --adb")


class Device:
    def __init__(self, adb, serial, package, log_dir):
        self.adb = adb
        self.serial = serial
        self.package = package
        self.log_dir = log_dir
        os.makedirs(log_dir, exist_ok=True)
        self.calls = []

    def run(self, argv, timeout=60, stdin=None, check=None):
        full = [self.adb, "-s", self.serial] + argv
        p = subprocess.run(full, input=stdin, capture_output=True, timeout=timeout)
        self.calls.append({"argv": full, "exit": p.returncode,
                           "stdoutBytes": len(p.stdout), "stderrBytes": len(p.stderr)})
        if check is not None and p.returncode != check:
            raise Blocked("command failed (%d): %s" % (p.returncode, " ".join(argv)))
        return p

    def shell(self, command, timeout=60, stdin=None):
        return self.run(["shell", command], timeout=timeout, stdin=stdin)

    def run_as(self, command, timeout=90, stdin=None):
        return self.run(["shell", "run-as", self.package, "sh", "-c", command],
                        timeout=timeout, stdin=stdin)

    def prop(self, key):
        return self.shell("getprop " + key).stdout.decode("utf-8", "replace").strip()

    def dump_calls(self, name):
        path = os.path.join(self.log_dir, name)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.calls, f, indent=1)
        return path


def record(path, payload):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)


def require_foreground(dev, package_suffix="pipocket"):
    out = dev.shell("dumpsys window | grep -E 'mCurrentFocus|mFocusedApp' | head -4").stdout.decode("utf-8", "replace")
    if package_suffix not in out:
        raise Blocked("foreground does not contain %r; refusing to input. raw=%r" % (package_suffix, out[:300]))
    return out

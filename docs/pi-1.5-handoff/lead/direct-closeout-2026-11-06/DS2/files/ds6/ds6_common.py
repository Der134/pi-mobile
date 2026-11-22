"""DS6-R1 shared helpers.

Strict input validation, run identity, device access and the mandatory in-run preflight.

Rules enforced here (P1 review fixes):
* every digest must be a real 64-char lowercase hex value; empty / null / placeholder
  (single repeated character) digests are rejected before any device command;
* serial, package, APK kind and version are explicit and mutually consistent;
* debug and formal (release/recovery) candidates can never be mixed: a debug candidate
  must live under a .debug package, a release/recovery candidate must not;
* the *actual installed* base.apk bytes are pulled/hashed from the device and compared
  with the declared local candidate; an unrelated installed APK cannot pass;
* every stage entry runs this preflight itself, bound to a fresh run id.

No device access is performed by importing this module.
"""
import hashlib
import json
import os
import posixpath
import re
import shutil
import struct
import subprocess
import time
import uuid

DIGEST_RE = re.compile(r"^[0-9a-f]{64}$")
SERIAL_RE = re.compile(r"^[A-Za-z0-9._:-]{4,64}$")
VERSION_RE = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+([-+][0-9A-Za-z.-]+)?$")
PACKAGE_RE = re.compile(r"^[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)+$")
KINDS = ("debug", "release", "recovery")
DIGEST_FIELDS = (
    "candidateApkSha256",
    "engineCliSha256",
    "libnodeSha256",
    "assetTgzSha256",
    "assetManifestSha256",
    "nativeLibSha256",
)


class InputRejected(Exception):
    """The provided inputs are invalid/unsafe. Exit code 2. No device action is performed."""

    exit_code = 2


class Blocked(Exception):
    """A precondition cannot be proven. Exit code 3. Callers must report UNKNOWN, never PASS."""

    exit_code = 3


def is_digest(value):
    if not isinstance(value, str) or DIGEST_RE.match(value) is None:
        return False
    return len(set(value)) > 1  # reject 64x repeated placeholder characters


def require_digest(mapping, key, source):
    value = mapping.get(key)
    if not is_digest(value):
        raise InputRejected(
            "%s: %s must be a real 64-char lowercase hex digest (got %r)"
            % (source, key, value)
        )
    return value


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def load_expect(path):
    """Load and fully validate EXPECTED.json. Raises InputRejected on any gap."""
    try:
        with open(path, encoding="utf-8") as f:
            exp = json.load(f)
    except Exception as exc:
        raise InputRejected("EXPECTED.json unreadable: %r" % (exc,))
    if not isinstance(exp, dict):
        raise InputRejected("EXPECTED.json must be an object")
    if "fixtureWorkspace" in exp:
        raise InputRejected(
            "fixtureWorkspace is not accepted: the workspace is created by the script "
            "under the app-owned ds6-probe/<run-id>/ directory"
        )
    for key in DIGEST_FIELDS:
        require_digest(exp, key, "EXPECTED.json")
    kind = exp.get("candidateApkKind")
    if kind not in KINDS:
        raise InputRejected("candidateApkKind must be one of %s" % (KINDS,))
    package = exp.get("packageName")
    if not isinstance(package, str) or PACKAGE_RE.match(package) is None:
        raise InputRejected("packageName missing or invalid: %r" % (package,))
    debug_pkg = package.endswith(".debug")
    if kind == "debug" and not debug_pkg:
        raise InputRejected(
            "debug candidate requires a .debug package, got %r (debug/formal must not mix)" % package
        )
    if kind != "debug" and debug_pkg:
        raise InputRejected(
            "%s candidate cannot use a .debug package (%r): debug/formal must not mix" % (kind, package)
        )
    serial = exp.get("serial")
    if not isinstance(serial, str) or SERIAL_RE.match(serial) is None:
        raise InputRejected("serial missing or invalid: %r" % (serial,))
    version_name = exp.get("candidateVersionName")
    if not isinstance(version_name, str) or VERSION_RE.match(version_name) is None:
        raise InputRejected("candidateVersionName missing or invalid: %r" % (version_name,))
    version_code = exp.get("candidateVersionCode")
    if not isinstance(version_code, int) or isinstance(version_code, bool) or version_code <= 0:
        raise InputRejected("candidateVersionCode must be a positive int: %r" % (version_code,))
    apk_path = exp.get("candidateApkPath")
    if not isinstance(apk_path, str) or not os.path.isfile(apk_path):
        raise InputRejected("candidateApkPath is not a readable file: %r" % (apk_path,))
    actual = sha256_file(apk_path)
    if actual != exp["candidateApkSha256"]:
        raise InputRejected(
            "local candidate APK bytes differ from candidateApkSha256 (%s != %s)"
            % (actual, exp["candidateApkSha256"])
        )
    lens_files = exp.get("lensBundleFiles")
    if not isinstance(lens_files, int) or isinstance(lens_files, bool) or not 1 <= lens_files <= 100000:
        raise InputRejected("lensBundleFiles invalid: %r" % (lens_files,))
    lens_version = exp.get("lensManifestVersion")
    if not isinstance(lens_version, int) or isinstance(lens_version, bool) or lens_version <= 0:
        raise InputRejected("lensManifestVersion invalid: %r" % (lens_version,))
    lens_tools = exp.get("lensToolCount")
    if not isinstance(lens_tools, int) or isinstance(lens_tools, bool) or lens_tools != 13:
        raise InputRejected("lensToolCount must be 13, got %r" % (lens_tools,))
    if exp.get("piLensVersion") != "4.4.8":
        raise InputRejected("piLensVersion must be 4.4.8, got %r" % (exp.get("piLensVersion"),))
    return exp


def new_run_id():
    return time.strftime("%Y%m%dT%H%M%S") + "-" + uuid.uuid4().hex[:10]


def png_size(data):
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        raise Blocked("screencap did not return a PNG")
    return struct.unpack(">II", data[16:24])


def find_adb(explicit=None):
    if explicit:
        return explicit
    found = shutil.which("adb")
    if found:
        return found
    for cand in (
        r"D:\Android\sdk\platform-tools\adb.exe",
        r"C:\Android\sdk\platform-tools\adb.exe",
    ):
        if os.path.isfile(cand):
            return cand
    raise Blocked("adb not found; pass --adb")


class Device:
    """Thin adb wrapper; records every command for audit/negative tests."""

    def __init__(self, adb, serial, package, log_dir):
        self.adb = adb
        self.serial = serial
        self.package = package
        self.log_dir = log_dir
        os.makedirs(log_dir, exist_ok=True)
        self.calls = []

    def run(self, argv, timeout=90, stdin=None, check=None):
        full = [self.adb, "-s", self.serial] + list(argv)
        proc = subprocess.run(full, input=stdin, capture_output=True, timeout=timeout)
        self.calls.append(
            {
                "argv": full,
                "exit": proc.returncode,
                "stdoutBytes": len(proc.stdout),
                "stdinBytes": len(stdin) if stdin is not None else 0,
            }
        )
        if check is not None and proc.returncode != check:
            raise Blocked("adb command failed (%d): %s" % (proc.returncode, " ".join(argv)))
        return proc

    def shell(self, command, timeout=90, stdin=None):
        return self.run(["shell", command], timeout=timeout, stdin=stdin)

    def run_as(self, command, timeout=120, stdin=None):
        return self.run(
            ["shell", "run-as", self.package, "sh", "-c", command],
            timeout=timeout,
            stdin=stdin,
        )

    def prop(self, key):
        return self.shell("getprop " + key).stdout.decode("utf-8", "replace").strip()

    def dump_calls(self, path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.calls, f, ensure_ascii=False, indent=1)
        return path


def require_foreground(dev, package):
    raw = dev.shell("dumpsys window | grep -E 'mCurrentFocus|mFocusedApp' | head -4")
    text = raw.stdout.decode("utf-8", "replace")
    lines = [line.strip() for line in text.splitlines() if re.match(r"mCurrentFocus\s*=", line.strip())]
    match = re.search(r"\bmCurrentFocus\s*=\s*Window\{[^{}\r\n]*\bu\d+\s+([A-Za-z0-9_.]+)/[^\s{}]+\s*\}$", lines[0]) if len(lines) == 1 else None
    if raw.returncode != 0 or match is None or match.group(1) != package:
        raise Blocked(
            "foreground is not the target package %r (refusing to input): %s"
            % (package, text[:300])
        )
    return text


def installed_apk(dev, exp):
    pm = dev.shell("pm path " + exp["packageName"]).stdout.decode("utf-8", "replace")
    if "package:" not in pm:
        raise Blocked("target package not installed: %s" % exp["packageName"])
    remote = pm.split("package:", 1)[1].splitlines()[0].strip()
    attempt = {}
    if exp["candidateApkKind"] == "debug":
        proc = dev.run_as("cat " + remote)
        if proc.returncode == 0 and proc.stdout:
            attempt = {
                "method": "run-as cat base.apk",
                "sha256": sha256_bytes(proc.stdout),
                "bytes": len(proc.stdout),
            }
    if not attempt:
        proc = dev.run(["exec-out", "cat", remote])
        if proc.returncode == 0 and proc.stdout:
            attempt = {
                "method": "adb exec-out cat base.apk",
                "sha256": sha256_bytes(proc.stdout),
                "bytes": len(proc.stdout),
            }
    if not attempt:
        raise Blocked(
            "cannot read installed base.apk bytes (%s); deep device evidence requires the "
            "debug candidate, or an audited export of the installed bytes" % exp["candidateApkKind"]
        )
    if attempt["sha256"] != exp["candidateApkSha256"]:
        raise Blocked(
            "installed base.apk differs from the declared candidate (%s != %s); wrong/other "
            "installed APK must not be tested" % (attempt["sha256"], exp["candidateApkSha256"])
        )
    return remote, attempt


def preflight(dev, exp, run, out_path):
    """Mandatory in-run preflight. Returns evidence dict or raises InputRejected/Blocked."""
    evidence = {
        "classification": "FACT",
        "runId": run["run_id"],
        "stage": run["stage"],
        "nonce": run["nonce"],
        "at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "serial": dev.serial,
        "packageName": exp["packageName"],
        "candidateApkKind": exp["candidateApkKind"],
    }
    devices = dev.run(["devices"]).stdout.decode("utf-8", "replace")
    if dev.serial not in devices:
        raise Blocked("serial %r is not attached" % dev.serial)
    tail = devices.split(dev.serial, 1)[1]
    if not tail.splitlines() or "device" not in tail.splitlines()[0]:
        raise Blocked("serial %r is not in state 'device': %s" % (dev.serial, devices))
    evidence["device"] = {
        "ro.serialno": dev.prop("ro.serialno"),
        "ro.product.cpu.abilist": dev.prop("ro.product.cpu.abilist"),
        "ro.build.version.sdk": dev.prop("ro.build.version.sdk"),
    }
    emu = dev.run(["emu", "avd", "name"])
    evidence["device"]["avd"] = (
        emu.stdout.decode("utf-8", "replace").strip() if emu.returncode == 0 else None
    )
    remote, installed = installed_apk(dev, exp)
    evidence["installedApk"] = {"remotePath": remote}
    evidence["installedApk"].update(installed)
    dumpsys = dev.shell(
        "dumpsys package %s | grep -E 'versionName|versionCode|firstInstallTime|lastUpdateTime' | head -6"
        % exp["packageName"]
    ).stdout.decode("utf-8", "replace")
    evidence["installedVersion"] = dumpsys.strip()
    if exp["candidateVersionName"] not in dumpsys:
        raise Blocked(
            "installed versionName does not match EXPECTED (%r not in %r)"
            % (exp["candidateVersionName"], dumpsys.strip()[:300])
        )
    if ("versionCode=%d" % exp["candidateVersionCode"]) not in dumpsys:
        raise Blocked(
            "installed versionCode does not match EXPECTED (%d not in %r)"
            % (exp["candidateVersionCode"], dumpsys.strip()[:300])
        )
    evidence["foreground"] = require_foreground(dev, exp["packageName"])
    shot = dev.shell("screencap -p").stdout
    width, height = png_size(shot)
    wm = dev.shell("wm size").stdout.decode("utf-8", "replace")
    match = re.search(r"(\d+)x(\d+)", wm)
    if match is None:
        raise Blocked("cannot parse wm size: %r" % wm)
    wm_w, wm_h = int(match.group(1)), int(match.group(2))
    if {width, height} != {wm_w, wm_h}:
        raise Blocked(
            "screenshot %dx%d does not match wm size %dx%d" % (width, height, wm_w, wm_h)
        )
    evidence["display"] = {
        "screenshot": [width, height],
        "wmSize": wm.strip(),
        "orientation": "portrait" if height >= width else "landscape",
    }
    evidence["verdict"] = "PASS"
    if out_path:
        save_json(out_path, evidence)
    return evidence


def app_files_root(dev):
    raw = dev.run_as("pwd").stdout.decode("utf-8", "replace").strip()
    if not raw.startswith("/"):
        raise Blocked(
            "run-as pwd failed; a debuggable (debug) candidate is required for app-private access: %r"
            % raw
        )
    return posixpath.normpath(raw) + "/files"


def _exists(dev, path):
    out = dev.run_as("test -e %s && echo yes || echo no" % path).stdout.decode("utf-8", "replace").strip()
    return out == "yes"


def _sha_device(dev, path):
    out = dev.run_as("sha256sum %s 2>/dev/null || true" % path).stdout.decode("utf-8", "replace").strip()
    return out.split()[0] if out else None


def resolve_paths(dev, exp):
    files = app_files_root(dev)
    pm = dev.shell("pm path " + exp["packageName"]).stdout.decode("utf-8", "replace")
    remote = pm.split("package:", 1)[1].splitlines()[0].strip()
    native_dir = remote.replace("base.apk", "lib/arm64")
    paths = {
        "files": files,
        "piHome": posixpath.join(files, "pihome"),
        "probeBase": posixpath.join(files, "ds6-probe"),
        "cli": posixpath.join(files, "pi-apk/dist/bundle/cli.js"),
        "lensRoot": posixpath.join(files, "pipocket-lens-assets"),
        "lensIndex": posixpath.join(files, "pipocket-lens-assets/npm/node_modules/pi-lens/dist/index.js"),
        "lensTools": posixpath.join(files, "pipocket-lens-assets/tools"),
        "binDir": posixpath.join(files, "pipocket-lens-bin"),
        "native": posixpath.join(native_dir, "libnode.so"),
        "nativeLibraryDir": native_dir,
    }
    checks = {
        "cli": _exists(dev, paths["cli"]),
        "lensIndex": _exists(dev, paths["lensIndex"]),
        "native": _exists(dev, paths["native"]),
    }
    if not all(checks.values()):
        raise Blocked("engine/lens paths missing on device: %s" % json.dumps(checks))
    paths["engineCliSha256"] = _sha_device(dev, paths["cli"])
    paths["libnodeSha256"] = _sha_device(dev, paths["native"])
    if paths["engineCliSha256"] != exp["engineCliSha256"]:
        raise Blocked(
            "device engine cli differs from EXPECTED (%s != %s)"
            % (paths["engineCliSha256"], exp["engineCliSha256"])
        )
    if paths["libnodeSha256"] != exp["libnodeSha256"]:
        raise Blocked(
            "device libnode differs from EXPECTED (%s != %s)"
            % (paths["libnodeSha256"], exp["libnodeSha256"])
        )
    return paths


def make_run(stage, out_dir, exp):
    run_id = new_run_id()
    run = {
        "run_id": run_id,
        "nonce": uuid.uuid4().hex,
        "stage": stage,
        "startedAt": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "outDir": os.path.join(out_dir, run_id),
        "serial": exp["serial"],
        "packageName": exp["packageName"],
        "apkKind": exp["candidateApkKind"],
        "apkSha256": exp["candidateApkSha256"],
    }
    os.makedirs(run["outDir"], exist_ok=True)
    save_json(os.path.join(run["outDir"], "run.json"), run)
    return run


SERIES_FILE = "app-series.json"


def make_series(exp, out_dir, fixture="matrix", fresh=False):
    """Create the persistent identity of one App test series.

    One series binds prepare/capture/verify/cleanup to the same nonce, device,
    package and APK. Fresh A/B/C get their own run identities inside the series
    (series["labels"]), never a new random series per stage.
    """
    out_dir = os.path.abspath(out_dir)
    series = {
        "classification": "FACT",
        "seriesId": new_run_id(),
        "run_id": new_run_id(),
        "nonce": uuid.uuid4().hex,
        "fixture": fixture,
        "fresh": bool(fresh),
        "serial": exp["serial"],
        "packageName": exp["packageName"],
        "apkKind": exp["candidateApkKind"],
        "apkSha256": exp["candidateApkSha256"],
        "createdAt": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "outDir": out_dir,
        "labels": {},
    }
    os.makedirs(out_dir, exist_ok=True)
    save_json(os.path.join(out_dir, SERIES_FILE), series)
    return series


def load_series(out_dir, exp, fixture=None, fresh=None):
    path = os.path.join(os.path.abspath(out_dir), SERIES_FILE)
    if not os.path.isfile(path):
        raise InputRejected("no prepared series at %s; run --stage prepare first" % path)
    try:
        with open(path, encoding="utf-8") as f:
            series = json.load(f)
    except Exception as exc:
        raise InputRejected("app series unreadable: %r" % (exc,))
    if not isinstance(series, dict):
        raise InputRejected("app series must be an object")
    for key in ("seriesId", "run_id", "nonce"):
        if not isinstance(series.get(key), str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}", series[key]):
            raise InputRejected("app series has an unsafe identity field: " + key)
    if series.get("fixture") not in ("matrix", "fresh") or series.get("fresh") is not (series["fixture"] == "fresh"):
        raise InputRejected("app series fixture/fresh identity is inconsistent")
    # Artifact copies can move; later saves must target the path actually supplied by
    # this invocation, never a stale or edited host path from the input JSON.
    series["outDir"] = os.path.abspath(out_dir)
    expected = {
        "serial": exp["serial"],
        "packageName": exp["packageName"],
        "apkKind": exp["candidateApkKind"],
        "apkSha256": exp["candidateApkSha256"],
    }
    for key, want in expected.items():
        if series.get(key) != want:
            raise InputRejected(
                "EXPECTED.json %s=%r does not match the prepared series %r"
                % (key, want, series.get(key))
            )
    if fixture is not None and series.get("fixture") != fixture:
        raise InputRejected(
            "series fixture %r is not %r" % (series.get("fixture"), fixture)
        )
    if fresh is not None and bool(series.get("fresh")) != bool(fresh):
        raise InputRejected("series fresh flag does not match the requested workflow")
    return series


def save_series(series):
    return save_json(os.path.join(series["outDir"], SERIES_FILE), series)


def new_stage_identity(series, label=None, fresh_stage=None):
    """Per-stage (or per-fresh-run) identity that belongs to one series.

    Matrix stages share the series run identity; fresh A/B/C each get their own
    run id + nonce while keeping the series id.
    """
    if label is None:
        return {
            "seriesId": series["seriesId"],
            "run_id": series["run_id"],
            "nonce": series["nonce"],
            "label": None,
            "freshStage": None,
        }
    identity = {
        "seriesId": series["seriesId"],
        "run_id": new_run_id(),
        "nonce": uuid.uuid4().hex,
        "label": label,
        "freshStage": fresh_stage,
        "createdAt": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    }
    series.setdefault("labels", {})[label] = identity
    save_series(series)
    return identity


def save_json(path, payload):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
    return path


def run_stage(stage, main_impl, argv=None):
    """Shared CLI tail: input/blocked failures become non-zero results, never PASS."""
    import argparse

    parser = argparse.ArgumentParser(prog=stage)
    parser.add_argument("--adb")
    parser.add_argument("--expect", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--report", required=True)
    args, rest = parser.parse_known_args(argv)
    result = {
        "classification": "FACT",
        "stage": stage,
        "channel": "device_script",
        "verdict": None,
    }
    try:
        exp = load_expect(args.expect)
        adb = find_adb(args.adb)
        run = make_run(stage, os.path.dirname(os.path.abspath(args.out)), exp)
        dev = Device(adb, exp["serial"], exp["packageName"], run["outDir"])
        pre = preflight(dev, exp, run, os.path.join(run["outDir"], "preflight.json"))
        result["runId"] = run["run_id"]
        result["preflight"] = {"verdict": pre["verdict"], "runId": pre["runId"]}
        result.update(main_impl(dev, exp, run, pre, rest) or {})
        if result.get("verdict") is None:
            # A stage that returns no verdict has not proven anything: never PASS.
            result["verdict"] = "FAILED"
            result["error"] = "stage returned no verdict"
    except InputRejected as exc:
        result["verdict"] = "REJECTED_INPUT"
        result["error"] = str(exc)
    except Blocked as exc:
        result["verdict"] = "BLOCKED"
        result["error"] = str(exc)
    save_json(args.report, result)
    print(json.dumps(result, ensure_ascii=False, indent=1))
    if result.get("verdict") == "PASS":
        return 0
    return InputRejected.exit_code if result.get("verdict") == "REJECTED_INPUT" else Blocked.exit_code

#!/usr/bin/env python3
"""DS6 managed lens asset evidence: tree identity, native links, repair, timeout cleanup.

Modes:
  inspect        read-only: file count, marker, sample hashes, link targets, residuals
  corrupt        damage one manifest file + delete the LSP entry (engine must be stopped)
  timeout-cleanup  after the fixture-induced hang and engine stop, prove no orphan node/tsserver

DS2 handoff; DS2 never ran this on a device.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ds6_common import Blocked, Device, find_adb, load_expect, record

MANAGED = "files/pipocket-lens-assets"
BIN = "files/pipocket-lens-bin"


def run_as(dev, cmd, timeout=90):
    return dev.run_as(cmd, timeout=timeout)


def managed_root(dev):
    out = run_as(dev, "ls -d " + MANAGED + " 2>/dev/null || true").stdout.decode().strip()
    if not out:
        raise Blocked("managed lens asset dir not found: " + MANAGED)
    return out


def sample_paths(dev, count=64):
    raw = run_as(dev, "cd " + MANAGED + " && find . -type f | sort | head -%d" % count).stdout.decode()
    return [x[2:] for x in raw.splitlines() if x.startswith("./")]


def sha_dev(dev, rel):
    out = run_as(dev, "sha256sum " + MANAGED + "/" + rel + " 2>/dev/null || true").stdout.decode().strip()
    return out.split()[0] if out else None


def native_dir(dev):
    pm = dev.shell("pm path " + dev.package).stdout.decode().strip()
    base = pm.split("package:")[1].splitlines()[0].strip()
    return base.replace("base.apk", "lib/arm64")


def mode_inspect(dev, exp, manifest_rows):
    root = managed_root(dev)
    marker = run_as(dev, "cat " + MANAGED + "/.installed 2>/dev/null || true").stdout.decode().strip()
    count = int(run_as(dev, "find " + MANAGED + " -type f | wc -l").stdout.decode().strip())
    rows = []
    mismatched = 0
    for rel in sample_paths(dev):
        got = sha_dev(dev, rel)
        want = manifest_rows.get(rel)
        if want is None:
            continue
        ok = got == want
        mismatched += 0 if ok else 1
        rows.append({"path": rel, "deviceSha256": got, "manifestSha256": want, "match": ok})
    nd = native_dir(dev)
    native = nd + "/libast_grep.so"
    native_sha = run_as(dev, "sha256sum " + native + " 2>/dev/null || true").stdout.decode().strip()
    links = run_as(dev, "ls -l " + BIN + " 2>/dev/null || true").stdout.decode()
    link_targets = {}
    for name in ("ast-grep", "sg"):
        t = run_as(dev, "readlink -f " + BIN + "/" + name + " 2>/dev/null || true").stdout.decode().strip()
        link_targets[name] = t
    residuals = run_as(dev, "ls -d " + "files/.pipocket-lens-assets-old-* files/.pipocket-lens-assets-staging-* 2>/dev/null || true").stdout.decode().strip()
    result = {
        "classification": "FACT", "mode": "inspect", "managedRoot": root, "marker": marker,
        "fileCount": count, "expectedFiles": exp["lensBundleFiles"],
        "fileCountMatches": count == exp["lensBundleFiles"],
        "sample": rows, "sampleMismatched": mismatched,
        "nativeLibraryDir": nd, "nativeSha256": native_sha.split()[0] if native_sha else None,
        "nativeMatchesExpected": (native_sha.split()[0] if native_sha else None) == exp["nativeLibSha256"],
        "links": link_targets,
        "linksPointToNative": all(link_targets.get(n, "").endswith("/libast_grep.so") for n in ("ast-grep", "sg")),
        "lsBin": links, "residuals": residuals,
        "markerVersion": json.loads(marker).get("assetVersion") if marker else None,
    }
    result["verdict"] = "PASS" if (result["fileCountMatches"] and mismatched == 0 and result["linksPointToNative"]
                                    and result["nativeMatchesExpected"] and not residuals
                                    and result["markerVersion"] == exp["lensManifestVersion"]) else "FAILED"
    return result


def mode_corrupt(dev, manifest_rows):
    running = dev.shell("ps -A -o NAME | grep -c libnode || true").stdout.decode().strip()
    if running not in ("", "0"):
        raise Blocked("engine process appears to be running; stop the App engine before corrupting assets")
    sample = sample_paths(dev, 400)
    grammar = next((p for p in sample if p.endswith(".wasm")), None)
    lsp = "tools/node_modules/.bin/typescript-language-server"
    if not grammar:
        raise Blocked("no grammar file found to corrupt")
    run_as(dev, "printf 'ds2-corrupt' > " + MANAGED + "/" + grammar)
    run_as(dev, "rm -f " + MANAGED + "/" + lsp)
    result = {"classification": "FACT", "mode": "corrupt", "corrupted": grammar, "deleted": lsp,
              "next": "restart the App engine (start button), wait for lens asset verify, then run --mode inspect with --expect-repaired"}
    return result


def mode_timeout_cleanup(dev):
    uid = run_as(dev, "id -u").stdout.decode().strip()
    ps = dev.shell("ps -A -o PID,USER,NAME 2>/dev/null || ps -A").stdout.decode()
    orphans = []
    for line in ps.splitlines():
        if ("libnode" in line or "tsserver" in line) and uid in line:
            orphans.append(line.strip())
    result = {"classification": "FACT", "mode": "timeout-cleanup", "appUid": uid,
              "orphanProcesses": orphans, "verdict": "PASS" if not orphans else "FAILED",
              "note": "run after fixture-induced LSP timeout plus App engine stop; unrelated system processes excluded by app uid"}
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--adb")
    ap.add_argument("--serial", required=True)
    ap.add_argument("--package", required=True)
    ap.add_argument("--expect", required=True)
    ap.add_argument("--manifest", required=True, help="host lens-assets-manifest.json for expected hashes")
    ap.add_argument("--mode", required=True, choices=["inspect", "corrupt", "timeout-cleanup"])
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    dev = None
    result = {"mode": args.mode, "classification": "FACT"}
    try:
        exp = load_expect(args.expect)
        with open(args.manifest, encoding="utf-8") as f:
            manifest_rows = json.load(f)["files"]
        adb = find_adb(args.adb)
        dev = Device(adb, args.serial, args.package, os.path.dirname(os.path.abspath(args.out)))
        if args.mode == "inspect":
            result.update(mode_inspect(dev, exp, manifest_rows))
        elif args.mode == "corrupt":
            result.update(mode_corrupt(dev, manifest_rows))
        else:
            result.update(mode_timeout_cleanup(dev))
    except Blocked as e:
        result["verdict"] = "UNKNOWN"
        result["blocked"] = str(e)
    finally:
        if dev is not None:
            try:
                result["adbCalls"] = dev.dump_calls(os.path.basename(args.out.replace(".json", "-calls.json")))
            except Exception:
                pass
        record(args.out, result)
    print(json.dumps({k: result.get(k) for k in ("mode", "verdict", "blocked", "fileCount", "sampleMismatched", "links", "residuals", "orphanProcesses")}, ensure_ascii=False, indent=1))
    return 0 if result.get("verdict") == "PASS" else 3


if __name__ == "__main__":
    sys.exit(main())

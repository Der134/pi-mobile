#!/usr/bin/env python3
"""DS6-R1 managed lens asset evidence + App reset verification (device script).

Modes:
  inspect          read-only tree identity (marker excluded from the manifest file count), native
                   hash, link targets, residuals, quarantine presence
  corrupt          damage one manifest file and delete the LSP entry (engine must be stopped)
  verify-repair    after the App restart, prove the damaged files were restored from the manifest
  snapshot-canaries  capture user-visible state that an App asset reset must NOT touch
  reset-check      after DS6 taps App "重置引擎资产", prove assets reinstalled and canaries intact

Every mode runs its own preflight (run-bound). The script never deletes the managed tree and
never kills processes; reset is an App action performed by DS6, verified here.
"""
import argparse
import json
import os
import shlex
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ds6_common as common

NAME = "pipocket-lens-assets"
BIN = "pipocket-lens-bin"


def run_as(dev, command, stdin=None, timeout=120):
    return dev.run_as(command, stdin=stdin, timeout=timeout)


def sha_dev(dev, path):
    out = run_as(dev, "sha256sum %s 2>/dev/null || true" % shlex.quote(path)).stdout.decode(
        "utf-8", "replace"
    ).strip()
    return out.split()[0] if out else None


def file_count(dev, root):
    out = run_as(dev, "find %s -type f 2>/dev/null | wc -l" % shlex.quote(root)).stdout.decode(
        "utf-8", "replace"
    ).strip()
    return int(out) if out.isdigit() else None


def tree_paths_sha(dev, root, limit=None):
    cmd = "find %s -type f 2>/dev/null | sort" % shlex.quote(root)
    if limit:
        cmd += " | head -%d" % limit
    cmd += " | sha256sum | cut -d' ' -f1"
    out = run_as(dev, cmd).stdout.decode("utf-8", "replace").strip()
    return out if len(out) == 64 else None


def inspect(dev, exp, paths, manifest):
    asset_root = paths["lensRoot"]
    marker_raw = run_as(dev, "cat %s/.installed 2>/dev/null || true" % shlex.quote(asset_root)).stdout.decode(
        "utf-8", "replace"
    ).strip()
    try:
        marker = json.loads(marker_raw) if marker_raw else {}
    except ValueError:
        marker = {}
    total = file_count(dev, asset_root)
    marker_present = bool(marker)
    managed = (total - 1) if (total is not None and marker_present) else total
    keys = sorted(manifest.keys())[:64]
    sample = []
    mismatched = 0
    for rel in keys:
        got = sha_dev(dev, asset_root + "/" + rel)
        ok = got == manifest[rel]
        if not ok:
            mismatched += 1
        sample.append({"path": rel, "deviceSha256": got, "manifestSha256": manifest[rel], "match": ok})
    native_sha = sha_dev(dev, paths["nativeLibraryDir"] + "/libast_grep.so")
    expected_native = exp["nativeLibSha256"]
    if native_sha is None:
        expected_native = manifest.get("__native__") or exp["nativeLibSha256"]
    links = {}
    for name in ("ast-grep", "sg"):
        target = run_as(dev, "readlink -f %s 2>/dev/null || true" % shlex.quote(paths["binDir"] + "/" + name)).stdout.decode(
            "utf-8", "replace"
        ).strip()
        links[name] = target
    expected_link = paths["nativeLibraryDir"] + "/libast_grep.so"
    residuals_raw = run_as(
        dev,
        "ls -d %s/.%s-old-* %s/.%s-staging-* 2>/dev/null || true"
        % (shlex.quote(paths["files"]), NAME, shlex.quote(paths["files"]), NAME),
    ).stdout.decode("utf-8", "replace").strip()
    quarantines = run_as(
        dev,
        "ls -d %s/asset-quarantine-* 2>/dev/null | wc -l" % shlex.quote(paths["files"]),
    ).stdout.decode("utf-8", "replace").strip()
    result = {
        "classification": "FACT",
        "mode": "inspect",
        "assetRoot": asset_root,
        "markerVersion": marker.get("assetVersion"),
        "markerFiles": marker.get("files"),
        "markerPresent": marker_present,
        "deviceFileCount": total,
        "managedFileCount": managed,
        "expectedFiles": exp["lensBundleFiles"],
        "fileCountMatches": managed == exp["lensBundleFiles"],
        "sample": sample,
        "sampleMismatched": mismatched,
        "nativeSha256": native_sha,
        "nativeMatchesExpected": native_sha == expected_native,
        "links": links,
        "linksPointToNative": all(links.get(n) == expected_link for n in ("ast-grep", "sg")),
        "residuals": [p for p in residuals_raw.splitlines() if p.strip()],
        "quarantineCount": int(quarantines) if quarantines.isdigit() else None,
        "markerMatchesManifest": marker.get("assetVersion") == exp["lensManifestVersion"]
        and marker.get("files") == exp["lensBundleFiles"],
    }
    result["verdict"] = (
        "PASS"
        if (
            result["fileCountMatches"]
            and mismatched == 0
            and result["nativeMatchesExpected"]
            and result["linksPointToNative"]
            and not result["residuals"]
            and result["markerMatchesManifest"]
        )
        else "FAILED"
    )
    return result


def canary_snapshot(dev, paths, run):
    """DS6-R2: controlled byte canaries + metadata-only user snapshot.

    The content claim is limited to the script-created controlled files; user areas are
    never read as content (contentRead: false), they only contribute stat metadata.
    """
    controlled = canary_mod.create(dev, paths["files"], run["run_id"])
    user = canary_mod.user_metadata(dev, paths)
    return {
        "classification": "FACT",
        "mode": "snapshot-canaries",
        "runId": run["run_id"],
        "controlled": controlled,
        "user": user,
        "contentClaim": "controlled canary files only; user-area content is NOT read",
        "verdict": "PASS",
    }


def reset_check(dev, exp, paths, manifest, canaries, run):
    """DS6-R2 reset check.

    Content claim: only the script-created controlled canary bytes are compared before and
    after the App reset. User areas are never read as content; their stat metadata is
    compared and any change is reported, but content preservation remains DS6's claim.
    """
    post = inspect(dev, exp, paths, manifest)
    controlled_before = canaries.get("controlled") or {}
    user_before = canaries.get("user") or {}
    controlled_check = canary_mod.verify(dev, controlled_before, run["run_id"])
    user_now = canary_mod.user_metadata(dev, paths)
    user_diffs = canary_mod.diff_user_metadata(user_before, user_now)
    checks = {
        "assetsReinstalled": post["verdict"] == "PASS",
        "markerIsTargetVersion": post["markerVersion"] == exp["lensManifestVersion"],
        "oldBackupsGone": not post["residuals"],
        "quarantineKept": isinstance(post["quarantineCount"], int) and post["quarantineCount"] >= 1,
        "controlledCanaryBytesUnchanged": controlled_check["verdict"] == "PASS",
        "userMetadataUnchanged": not user_diffs,
    }
    return {
        "classification": "FACT",
        "mode": "reset-check",
        "runId": run["run_id"],
        "inspect": post,
        "controlledCanaries": controlled_check,
        "userMetadata": user_now,
        "userMetadataDiffs": user_diffs,
        "contentClaim": "controlled canary bytes content-checked; user areas metadata-only (content NOT read, not claimed)",
        "checks": checks,
        "verdict": "PASS" if all(checks.values()) else "FAILED",
    }


def forbidden_engine_check(dev):
    out = run_as(dev, "ps -A 2>/dev/null | grep -E 'libnode|pi-apk' | grep -v grep || true").stdout.decode(
        "utf-8", "replace"
    ).strip()
    if out:
        raise common.Blocked("engine process looks alive; stop the App engine before corrupting assets")


def main():
    parser = argparse.ArgumentParser(prog="ds6_lens_assets")
    parser.add_argument("--adb")
    parser.add_argument("--expect", required=True)
    parser.add_argument("--manifest", required=True, help="host lens-assets-manifest.json")
    parser.add_argument("--mode", required=True, choices=["inspect", "corrupt", "verify-repair", "snapshot-canaries", "reset-check"])
    parser.add_argument("--canaries", help="snapshot-canaries output (required for reset-check)")
    parser.add_argument("--out", required=True)
    parser.add_argument("--report", required=True)
    args = parser.parse_args()
    result = {"classification": "FACT", "stage": "assets-" + args.mode, "verdict": None}
    code = 0
    try:
        exp = common.load_expect(args.expect)
        with open(args.manifest, encoding="utf-8") as f:
            manifest = json.load(f)
        manifest_files = manifest["files"]
        if len(manifest_files) != exp["lensBundleFiles"]:
            raise common.InputRejected(
                "host manifest file count %d != EXPECTED lensBundleFiles %d"
                % (len(manifest_files), exp["lensBundleFiles"])
            )
        adb = common.find_adb(args.adb)
        run = common.make_run("assets-" + args.mode, os.path.dirname(os.path.abspath(args.report)), exp)
        dev = common.Device(adb, exp["serial"], exp["packageName"], run["outDir"])
        pre = common.preflight(dev, exp, run, os.path.join(run["outDir"], "preflight.json"))
        paths = common.resolve_paths(dev, exp)
        result["runId"] = run["run_id"]
        result["preflight"] = {"verdict": pre["verdict"], "runId": pre["runId"]}
        if args.mode == "inspect":
            result.update(inspect(dev, exp, paths, manifest_files))
        elif args.mode == "corrupt":
            forbidden_engine_check(dev)
            keys = sorted(manifest_files)
            victim = next((k for k in keys if k.endswith(".wasm")), keys[0])
            lsp = "tools/node_modules/.bin/typescript-language-server"
            before = {"victim": victim, "victimSha256": sha_dev(dev, paths["lensRoot"] + "/" + victim), "lspExisted": bool(run_as(dev, "test -e %s && echo yes || echo no" % shlex.quote(paths["lensRoot"] + "/" + lsp)).stdout.decode().strip() == "yes")}
            run_as(dev, "printf 'ds6-r1-corrupt' > " + shlex.quote(paths["lensRoot"] + "/" + victim))
            run_as(dev, "rm -f " + shlex.quote(paths["lensRoot"] + "/" + lsp))
            result.update({"corrupt": {"victim": victim, "lspDeleted": lsp, "before": before}})
            result["next"] = "restart the App engine (start button) so ensureLens repairs, then --mode verify-repair"
            result["verdict"] = "PASS"
        elif args.mode == "verify-repair":
            post = inspect(dev, exp, paths, manifest_files)
            result["inspect"] = post
            result["verdict"] = "PASS" if post["verdict"] == "PASS" else "FAILED"
        elif args.mode == "snapshot-canaries":
            result.update(canary_snapshot(dev, paths, run))
        else:
            if not args.canaries:
                raise common.InputRejected("reset-check needs --canaries snapshot from before the App reset")
            with open(args.canaries, encoding="utf-8") as f:
                canaries = json.load(f)
            result.update(reset_check(dev, exp, paths, manifest_files, canaries, run))
    except common.InputRejected as exc:
        result["verdict"] = "REJECTED_INPUT"
        result["error"] = str(exc)
        code = common.InputRejected.exit_code
    except common.Blocked as exc:
        result["verdict"] = "BLOCKED"
        result["error"] = str(exc)
        code = common.Blocked.exit_code
    except Exception as exc:  # noqa: BLE001 - report, never fake PASS
        result["verdict"] = "FAILED"
        result["error"] = repr(exc)
        code = 3
    common.save_json(args.report, result)
    print(json.dumps(result, ensure_ascii=False, indent=1))
    sys.exit(0 if result.get("verdict") == "PASS" else code or 3)


if __name__ == "__main__":
    main()

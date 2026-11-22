#!/usr/bin/env python
"""Reproduce the leader asset16 repack byte-for-byte, then build provisional asset17
with the DS4 accepted narrow increment (temporary precheck assetVersion 17).

Outputs:
  work/repack/baseline-reproduction/pi.tgz   (must equal 0b38...)
  work/repack/pi.tgz                         (asset17, provisional)
  work/repack/engine_manifest.json           (assetVersion 17)
  work/repack/asset17-extract/               (verification extraction)
  evidence/REPACK.json
"""
import copy
import gzip
import hashlib
import io
import json
import shutil
import sys
import tarfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ops import run_op, TASKROOT, now_iso

WORK = TASKROOT / "work"
EV = TASKROOT / "evidence"
SRC_TGZ = TASKROOT / "source" / "app" / "assets" / "engine" / "pi.tgz"
REPACK = WORK / "repack"

BASE_SRC = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\schema-nine-fix\candidate\app\assets\engine\pi.tgz")
BASE_BUNDLE = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\direct-closeout-2026-11-06\BUNDLE-V2\bundle-runtime-v2.zip")
BASE_OVERLAYS = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\direct-closeout-2026-11-06\BUNDLE-V2\input-modules")
BASE_PROVENANCE = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\direct-closeout-2026-11-06\LOCAL-PI-V2-PROVENANCE.json")
BASE_EXPECT_SHA = "0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505"
BASE_ALLOWED = {
    "pi-apk/dist/core/package-manager.js",
    "pi-apk/dist/core/settings-manager.js",
    "pi-apk/dist/core/auth-storage.js",
    "pi-apk/dist/extensions/mcp/config.js",
}
PI_MEMBERS = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\direct-closeout-2026-11-06\PI-V2-FINAL-MEMBERS.json")
SCHEMA_REF = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\direct-closeout-2026-11-06\BUNDLE-V2\BUILD.json")

ALLOWED17 = {
    "pi-apk/node_modules/@earendil-works/pi-ai/dist/utils/validation.js",
    "pi-apk/dist/core/tools/tool-definition-wrapper.js",
}
PROVENANCE_NAME = "pi-apk/pipocket-local-modifications.json"

def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()

def sha_file(p, chunk=1 << 20):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        while True:
            b = fh.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()

def bundle_map_from_zip(path):
    import zipfile
    out = {}
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        for n in z.namelist():
            data = z.read(n)
            out[n] = {"sha256": sha_bytes(data), "bytes": len(data), "data": data}
    return out

def repack(source_tgz, bundle_content, overlay_map, provenance_bytes, target_path):
    """Leader algorithm: preserve all non-bundle members and metadata; replace bundle wholesale;
    replace only allowed overlay modules; skip any existing provenance member and append fresh."""
    target_path.parent.mkdir(parents=True, exist_ok=True)
    changed, removed, added = [], [], []
    before_files = {}
    with tarfile.open(source_tgz) as old, target_path.open("wb") as raw:
        old_bundle_meta = {m.name: m for m in old.getmembers()
                           if m.isfile() and m.name.startswith("pi-apk/dist/bundle/")}
        with gzip.GzipFile(fileobj=raw, mode="wb", filename="", mtime=0) as compressed:
            with tarfile.open(fileobj=compressed, mode="w|") as new:
                for member in old.getmembers():
                    if member.name == PROVENANCE_NAME:
                        continue
                    data = old.extractfile(member).read() if member.isfile() else None
                    if data is not None:
                        before_files[member.name] = {"sha256": sha_bytes(data), "bytes": len(data), "mode": member.mode}
                    if member.name.startswith("pi-apk/dist/bundle/"):
                        if member.isfile():
                            removed.append(member.name)
                        continue
                    if member.isfile() and member.name in overlay_map:
                        newdata = overlay_map[member.name]
                        if newdata != data:
                            changed.append(member.name)
                        data = newdata
                    elif member.isfile() and overlay_map is BASE_OVERLAYS:
                        pass
                    current = copy.copy(member)
                    if data is not None:
                        current.size = len(data)
                    new.addfile(current, io.BytesIO(data) if data is not None else None)
                for name in sorted(bundle_content):
                    data = bundle_content[name]["data"]
                    if name.startswith("pi-apk/dist/bundle/"):
                        full = name
                    elif name.startswith("dist/bundle/"):
                        full = "pi-apk/" + name
                    else:
                        full = "pi-apk/dist/bundle/" + name
                    if full in old_bundle_meta:
                        info = copy.copy(old_bundle_meta[full])
                    else:
                        info = tarfile.TarInfo(full)
                        info.mode = 0o644
                    info.size = len(data)
                    new.addfile(info, io.BytesIO(data))
                    added.append(full)
                info = tarfile.TarInfo(PROVENANCE_NAME)
                info.size = len(provenance_bytes)
                info.mode = 0o644
                new.addfile(info, io.BytesIO(provenance_bytes))
    return {"sha256": sha_file(target_path), "bytes": target_path.stat().st_size,
            "changedOverlayOrBundle": changed, "removedBundleMembers": len(removed),
            "addedBundleMembers": len(added)}

def main():
    REPACK.mkdir(parents=True, exist_ok=True)
    EV.mkdir(parents=True, exist_ok=True)
    problems = []
    result = {"classification": "FACT", "generatedAt": now_iso()}

    # ---- Step 1: reproduce leader asset16 byte-for-byte with the same algorithm ----
    base_bundle = bundle_map_from_zip(BASE_BUNDLE)
    base_overlay = {}
    for rel in BASE_ALLOWED:
        p = BASE_OVERLAYS / rel[len("pi-apk/"):]
        base_overlay[rel] = p.read_bytes()
    base_out = REPACK / "baseline-reproduction" / "pi.tgz"
    base = repack(BASE_SRC, {k: v for k, v in base_bundle.items()}, base_overlay,
                  BASE_PROVENANCE.read_bytes(), base_out)
    base_ok = base["sha256"] == BASE_EXPECT_SHA
    result["baselineReproduction"] = {
        "source": str(BASE_SRC), "sourceSha256": sha_file(BASE_SRC),
        "bundle": str(BASE_BUNDLE), "bundleSha256": sha_file(BASE_BUNDLE),
        "output": str(base_out), "outputSha256": base["sha256"], "outputBytes": base["bytes"],
        "expectedSha256": BASE_EXPECT_SHA, "match": base_ok,
        "algorithm": "leader repack-pi-v2.py semantics re-implemented: copy members/metadata, drop old dist/bundle, append bundle sorted, replace 4 overlay modules, append provenance",
    }
    if not base_ok:
        problems.append("baseline reproduction sha mismatch: %s" % base["sha256"])

    # ---- Step 2: provisional asset17 from asset16 + DS4 narrow increment ----
    built_bundle_dir = WORK / "asset16-pi" / "pi-apk" / "dist" / "bundle"
    built = {}
    for p in sorted(built_bundle_dir.rglob("*")):
        if p.is_file():
            data = p.read_bytes()
            built[p.relative_to(built_bundle_dir).as_posix()] = {"sha256": sha_bytes(data), "bytes": len(data), "data": data}
    ds4_zip = bundle_map_from_zip(WORK / "ds4-input" / "bundles" / "schema-documents-bundle-runtime.zip")
    zip_hashes = {k: v["sha256"] for k, v in ds4_zip.items()}
    built_hashes = {k: v["sha256"] for k, v in built.items()}
    result["bundleSource"] = {"builtFiles": len(built), "ds4ZipFiles": len(ds4_zip),
                              "builtEqualsDs4Zip": built_hashes == zip_hashes}
    if built_hashes != zip_hashes:
        problems.append("built bundle differs from DS4 zip before repack")

    overlay17 = {}
    for rel in ALLOWED17:
        p = WORK / "asset16-pi" / rel
        overlay17[rel] = p.read_bytes()
    old_prov = json.loads((WORK / "asset16-pi" / "pi-apk" / "pipocket-local-modifications.json").read_text(encoding="utf-8"))
    prov = copy.deepcopy(old_prov)
    prov["assetVersion"] = 17
    prov["assetVersionScope"] = "PROVISIONAL PRECHECK ONLY - not the final DS5 frozen SKU; final assetVersion must be assigned by leader acceptance"
    prov["bundle"] = {
        "archiveSha256": sha_file(WORK / "ds4-input" / "bundles" / "schema-documents-bundle-runtime.zip"),
        "files": len(built),
        "buildEvidence": "DS5 evidence/DS4-INCREMENT.json (official build-current-runtime-bundle.mjs + run-safe-build-corrected.py, node v24.21.0, esbuild 0.28.2) and evidence/logs/",
    }
    changes = list(prov.get("changes") or [])
    changes.append("DS4-after-lead16-R1 run2 schemaDocuments narrow increment: optional Tool.schemaDocuments field and explicit-registry validation branch; no global registration API; no provider/model schema leak (applied to runtime bundle and two runtime modules)")
    prov["changes"] = changes
    mods = dict(prov.get("modifiedModules") or {})
    for rel in ALLOWED17:
        mods[rel[len("pi-apk/"):]] = sha_bytes(overlay17[rel])
    prov["modifiedModules"] = dict(sorted(mods.items()))
    prov["ds5Increment"] = {
        "classification": "FACT",
        "source": "F:\\workspace\\pi-mobile\\docs\\pi-1.5-handoff\\deepseek-workers\\DS4-after-lead16-R1\\run2-20261106-0525",
        "bundleSha256": prov["bundle"]["archiveSha256"],
        "overlayModules": {rel[len("pi-apk/"):]: sha_bytes(overlay17[rel]) for rel in sorted(ALLOWED17)},
    }
    prov_bytes = (json.dumps(prov, indent=2) + "\n").encode("utf8")
    asset17 = REPACK / "pi.tgz"
    if asset17.exists():
        asset17.unlink()
    rp = repack(SRC_TGZ, built, overlay17, prov_bytes, asset17)
    result["asset17"] = {"output": str(asset17), "sha256": rp["sha256"], "bytes": rp["bytes"],
                         "assetVersion": 17, "piVersion": "1.5.0",
                         "provenanceSha256": sha_bytes(prov_bytes), "provenanceBytes": len(prov_bytes),
                         "changedNonBundleCount": len(rp["changedOverlayOrBundle"])}
    for rel in ALLOWED17:
        if rel not in rp["changedOverlayOrBundle"]:
            problems.append("overlay module not recorded as changed: " + rel)
    if len(rp["changedOverlayOrBundle"]) != len(ALLOWED17):
        problems.append("unexpected non-bundle byte changes: %r" % rp["changedOverlayOrBundle"])
    # determinism: repeat and compare
    second = REPACK / "asset17-second.tgz"
    repack(SRC_TGZ, built, overlay17, prov_bytes, second)
    result["asset17"]["deterministicRerun"] = sha_file(second) == rp["sha256"]
    if not result["asset17"]["deterministicRerun"]:
        problems.append("asset17 repack is not deterministic")
    second.unlink()
    # engine manifest
    manifest = REPACK / "engine_manifest.json"
    manifest.write_bytes(b'{"assetVersion": 17, "piVersion": "1.5.0"}\n')  # LF, same 43-byte layout as asset16
    result["asset17"]["engineManifest"] = {"path": str(manifest), "sha256": sha_file(manifest),
                                           "bytes": manifest.stat().st_size,
                                           "originalAsset16ManifestSha256": "31dfc95e5fae222818249f2de6f5b644784d276b7eb6c8a85b0d1bd7d79752a2"}
    # ---- Step 3: extract asset17 and verify every member ----
    extract = REPACK / "asset17-extract"
    if extract.exists():
        shutil.rmtree(extract)
    with tarfile.open(asset17) as t:
        members = t.getmembers()
        t.extractall(extract)
    pi_members = json.loads(PI_MEMBERS.read_text(encoding="utf-8"))
    bundled = {("pi-apk/dist/bundle/" + n): v["sha256"] for n, v in built.items()}
    expected = {}
    for name, meta in pi_members.items():
        if name.startswith("pi-apk/dist/bundle/"):
            continue
        if name in ALLOWED17:
            expected[name] = sha_bytes(overlay17[name])
        elif name == PROVENANCE_NAME:
            expected[name] = sha_bytes(prov_bytes)
        else:
            expected[name] = meta["sha256"]
    expected.update(bundled)
    actual = {}
    disk_files = sorted(p for p in extract.rglob("*") if p.is_file())
    for p in disk_files:
        actual[p.relative_to(extract).as_posix()] = sha_file(p)
    missing = sorted(set(expected) - set(actual))
    extra = sorted(set(actual) - set(expected))
    mism = sorted(k for k in set(expected) & set(actual) if expected[k] != actual[k])
    result["asset17"]["extraction"] = {
        "tarMembers": len(members), "fileCount": len(actual), "expectedFileCount": len(expected),
        "missing": missing[:10], "missingCount": len(missing),
        "extra": extra[:10], "extraCount": len(extra), "mismatches": mism[:10], "mismatchCount": len(mism),
    }
    if missing or extra or mism or len(actual) != 6422:
        problems.append("asset17 extraction verification failed")
    # 4 local modules + 43 schema inputs must still match asset16 reference
    local_ok = {}
    for rel in ["pi-apk/dist/core/auth-storage.js", "pi-apk/dist/core/package-manager.js",
                "pi-apk/dist/core/settings-manager.js", "pi-apk/dist/extensions/mcp/config.js"]:
        local_ok[rel] = actual.get(rel) == pi_members[rel]["sha256"]
    schema_paths = json.loads(SCHEMA_REF.read_text(encoding="utf-8"))["schemaInputs"]
    schema_ok = {rel: actual.get("pi-apk/" + rel) == pi_members["pi-apk/" + rel]["sha256"] for rel in schema_paths}
    result["asset17"]["localModificationsPreserved"] = local_ok
    result["asset17"]["schemaInputsPreserved"] = {"count": len(schema_ok), "allMatch": all(schema_ok.values())}
    if not all(local_ok.values()):
        problems.append("local modification modules not preserved in asset17")
    if not all(schema_ok.values()):
        problems.append("43 schema inputs not preserved in asset17")
    result["problems"] = problems
    result["verdict"] = "PASS" if not problems else "FAIL"
    (EV / "REPACK.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"verdict": result["verdict"],
                      "baseline": {"match": base_ok, "sha256": base["sha256"]},
                      "asset17": {k: result["asset17"][k] for k in ("sha256", "bytes", "assetVersion", "deterministicRerun")},
                      "extraction": result["asset17"]["extraction"],
                      "localPreserved": local_ok,
                      "schemaInputs": result["asset17"]["schemaInputsPreserved"],
                      "problems": problems}, ensure_ascii=False, indent=2))
    return 0 if not problems else 1

if __name__ == "__main__":
    raise SystemExit(main())

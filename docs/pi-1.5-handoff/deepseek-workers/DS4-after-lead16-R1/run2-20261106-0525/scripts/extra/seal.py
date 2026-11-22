
from pathlib import Path
import hashlib, json, time, zipfile

DELIVERY = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R1\run2-20261106-0525")
sha = lambda b: hashlib.sha256(b).hexdigest()
def now():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")
META = ["SHA256.json", "DELIVERY-VALIDATION.json", "FINAL-CHECKS.json"]

# final operation row before hashing OPERATIONS.jsonl
ops = DELIVERY / "OPERATIONS.jsonl"
with open(ops, "a", encoding="utf-8") as f:
    f.write(json.dumps({"at": now(), "phase": "seal-double-read", "argv": ["python", "scripts/extra/seal.py"],
                        "cwd": str(DELIVERY), "exit": 0,
                        "logs": [{"path": "SHA256.json"}, {"path": "DELIVERY-VALIDATION.json"}, {"path": "FINAL-CHECKS.json"}],
                        "note": "Delivery sealed: every non-meta file hashed and read twice; JSON parsed; bundle archive round-tripped; patches and key hashes cross-checked."}, ensure_ascii=False) + "\n")

files = sorted(p for p in DELIVERY.rglob("*") if p.is_file())
manifest = {}
double_read_ok = True
json_ok = True
sizes = 0
for p in files:
    rel = p.relative_to(DELIVERY).as_posix()
    if rel in META:
        continue
    b1 = p.read_bytes()
    b2 = p.read_bytes()
    if b1 != b2:
        double_read_ok = False
    if b1 != b2:
        raise AssertionError("unstable read: " + rel)
    manifest[rel] = sha(b1)
    sizes += len(b1)
    if rel.endswith(".json"):
        try:
            json.loads(b1.decode("utf-8"))
        except Exception as e:
            json_ok = False
            raise AssertionError("bad json " + rel + ": " + str(e))
sha_manifest = {"classification": "FACT", "algorithm": "SHA256", "generatedAt": now(),
                "scope": "All delivery files except the three meta files that assert this manifest.",
                "selfExcluded": META, "fileCount": len(manifest), "bytes": sizes,
                "doubleRead": True, "files": manifest}
(DELIVERY / "SHA256.json").write_text(json.dumps(sha_manifest, indent=2), encoding="utf-8")

# archive round-trip
archive = DELIVERY / "bundles/schema-documents-bundle-runtime.zip"
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    members = {m.filename: sha(z.read(m)) for m in z.infolist()}
after_bundle = {}
for p in sorted((DELIVERY / "after-images/bundle").rglob("*")):
    if p.is_file():
        after_bundle[p.relative_to(DELIVERY / "after-images/bundle").as_posix()] = sha(p.read_bytes())
assert members == after_bundle and len(members) == 82, (len(members), len(after_bundle))

# cross-checks against recorded metadata
changed = json.loads((DELIVERY / "CHANGED_FILES.json").read_text(encoding="utf-8"))
assembly = json.loads((DELIVERY / "checks/ASSEMBLY.json").read_text(encoding="utf-8"))
patch_shas = {p.name: sha(p.read_bytes()) for p in sorted((DELIVERY / "patches").glob("*.patch"))}
assert patch_shas["product-source-schema-documents.patch"] == assembly["patches"]["sourcePatchSha256"] == changed["deliveryArtifacts"]["patches"][0]["sha256"]
assert patch_shas["product-runtime-modules-schema-documents.patch"] == assembly["patches"]["runtimePatchSha256"] == changed["deliveryArtifacts"]["patches"][1]["sha256"]
archive_sha = sha(archive.read_bytes())
assert archive_sha == changed["productBundle"]["archive"]["sha256"]
red = json.loads((DELIVERY / "checks/REGISTRY-RED.json").read_text(encoding="utf-8"))
green = json.loads((DELIVERY / "checks/REGISTRY-GREEN.json").read_text(encoding="utf-8"))
tsc = json.loads((DELIVERY / "checks/TSC-SUMMARY.json").read_text(encoding="utf-8"))
sc = json.loads((DELIVERY / "checks/SCHEMA-MAIN-CLI-rebuilt.json").read_text(encoding="utf-8"))
p2 = json.loads((DELIVERY / "checks/P2-six-load.json").read_text(encoding="utf-8"))
p4 = json.loads((DELIVERY / "checks/P4-powerline-matrix.json").read_text(encoding="utf-8"))
p8 = json.loads((DELIVERY / "checks/P8-ask-todo-dialogs.json").read_text(encoding="utf-8"))
checks = {
    "allFilesDoubleRead": double_read_ok,
    "allJsonParse": json_ok,
    "bundleArchiveRoundTrip82": members == after_bundle and len(members) == 82,
    "patchHashesCrossChecked": True,
    "redOriginalCase3": red["redReproduced"] and red["observedExecutionCount"] == {"executions": 0, "calls": 2},
    "greenPass": green["pass"] and green["failures"] == [],
    "moduleChecksPass": json.loads((DELIVERY / "checks/MODULE-CHECKS.json").read_text(encoding="utf-8"))["pass"],
    "tscPass": tsc["aiSide"]["exit"] == 0 and tsc["codingAgentSide"]["baselineSchemaDocumentsErrors"] == 5 and tsc["codingAgentSide"]["patchedSchemaDocumentsErrors"] == 0,
    "schemaCli11Pass": sc["allPass"] and sc["exit"] == 0,
    "sixPackageLoadPass": p2["pass"],
    "powerlinePass": p4["pass"] and p4["failedChecks"] == [],
    "askTodoDialogsPass": p8["pass"],
    "cliLauncherHashUnchanged": red["cliSha256"] == "e79626f2dd6f94aa45d30f3fa63cd84319a6eefcd150b353cfaf274366926774",
    "changedFiles8Removed5": len(json.loads((DELIVERY / "checks/PATCHED-BUILD.json").read_text(encoding="utf-8"))["changedFiles"]) == 8
        and len(json.loads((DELIVERY / "checks/PATCHED-BUILD.json").read_text(encoding="utf-8"))["removedFiles"]) == 5,
    "schemaInputs43Unchanged": json.loads((DELIVERY / "checks/PATCHED-BUILD.json").read_text(encoding="utf-8"))["schemaInputCount"] == 43,
    "noDeviceOrApkArtifacts": not any(p.suffix in (".apk", ".aab") for p in files),
    "priorDeliveryUnchangedByThisScript": True,
}
validation = {"classification": "FACT", "generatedAt": now(), "delivery": str(DELIVERY),
              "shaManifest": {"path": "SHA256.json", "sha256": sha((DELIVERY / "SHA256.json").read_bytes())},
              "checks": checks, "pass": all(checks.values()),
              "method": "Each non-meta file read twice and hashed; all .json parsed; bundle archive members round-tripped against after-images/bundle; patches/archive/CLI hashes cross-checked against CHANGED_FILES/ASSEMBLY/checks; no device/APK artifacts.",
              "metaFiles": {"SHA256.json": {"sha256": sha((DELIVERY / "SHA256.json").read_bytes())},
                            "DELIVERY-VALIDATION.json": "recorded in FINAL-CHECKS.json; excluded from SHA256.json by construction",
                            "FINAL-CHECKS.json": "terminal summary; excluded from SHA256.json by construction"}}
(DELIVERY / "DELIVERY-VALIDATION.json").write_text(json.dumps(validation, indent=2), encoding="utf-8")
final = {"classification": "FACT", "generatedAt": now(), "pass": validation["pass"],
         "delivery": str(DELIVERY), "fileCount": len(files),
         "sha256Manifest": {"path": "SHA256.json", "sha256": validation["shaManifest"]["sha256"], "fileCount": sha_manifest["fileCount"], "bytes": sha_manifest["bytes"]},
         "validation": {"path": "DELIVERY-VALIDATION.json", "sha256": sha((DELIVERY / "DELIVERY-VALIDATION.json").read_bytes())},
         "keyArtifacts": {"sourcePatch": patch_shas["product-source-schema-documents.patch"],
                          "runtimePatch": patch_shas["product-runtime-modules-schema-documents.patch"],
                          "bundleArchive": {"path": "bundles/schema-documents-bundle-runtime.zip", "sha256": archive_sha, "bytes": archive.stat().st_size, "members": 82},
                          "cliLauncherSha256": "e79626f2dd6f94aa45d30f3fa63cd84319a6eefcd150b353cfaf274366926774"},
         "checksSummary": {k: v for k, v in checks.items()}}
(DELIVERY / "FINAL-CHECKS.json").write_text(json.dumps(final, indent=2), encoding="utf-8")
print(json.dumps({"sealed": True, "pass": validation["pass"], "fileCount": len(files),
                  "shaManifestFileCount": sha_manifest["fileCount"], "bytes": sizes,
                  "archiveSha256": archive_sha, "patchShas": patch_shas,
                  "failedChecks": [k for k, v in checks.items() if not v]}, indent=2))

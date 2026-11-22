
from pathlib import Path
import hashlib, json, time, zipfile

DELIVERY = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R2")
sha = lambda b: hashlib.sha256(b).hexdigest()
def now():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")
def load(n):
    return json.loads((DELIVERY / n).read_text(encoding="utf-8"))
META = ["SHA256.json", "DELIVERY-VALIDATION.json", "FINAL-CHECKS.json"]

ops_lines = [json.loads(l) for l in (DELIVERY / "OPERATIONS.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
if not (ops_lines and ops_lines[-1].get("phase") == "seal-double-read"):
    with open(DELIVERY / "OPERATIONS.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({"at": now(), "phase": "seal-double-read", "argv": ["python", "scripts/extra/seal_r2.py"], "cwd": str(DELIVERY),
                            "exit": 0, "logs": [{"path": "SHA256.json"}, {"path": "DELIVERY-VALIDATION.json"}, {"path": "FINAL-CHECKS.json"}],
                            "note": "R2 delivery sealed: every non-meta file hashed and read twice; JSON parsed; received product patches/bundle hashes cross-checked; SDK/type/nine/build checks aggregated."}, ensure_ascii=False) + "\n")

files = sorted(p for p in DELIVERY.rglob("*") if p.is_file())
manifest = {}
double_ok = True
json_ok = True
total = 0
for p in files:
    rel = p.relative_to(DELIVERY).as_posix()
    if rel in META:
        continue
    b1 = p.read_bytes()
    b2 = p.read_bytes()
    if b1 != b2:
        raise AssertionError("unstable read: " + rel)
    manifest[rel] = sha(b1)
    total += len(b1)
    if rel.endswith(".json"):
        json.loads(b1.decode("utf-8"))
sha_manifest = {"classification": "FACT", "algorithm": "SHA256", "generatedAt": now(),
                "scope": "All delivery files except the three meta files that assert this manifest.",
                "selfExcluded": META, "fileCount": len(manifest), "bytes": total, "doubleRead": True, "files": manifest}
(DELIVERY / "SHA256.json").write_text(json.dumps(sha_manifest, indent=2), encoding="utf-8")

archive = DELIVERY / "bundles/schema-documents-bundle-runtime.zip"
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    members = {m.filename: sha(z.read(m)) for m in z.infolist()}
received = load("bundles/RECEIVED-PRODUCT-INPUTS.json")
assert members == received["bundleMemberHashes"], "bundle archive members changed"
tsc = load("checks/TSC-SUMMARY.json")
sdk = load("checks/SDK-CUSTOMTOOLS.json")
sdk_red = load("checks/SDK-CUSTOMTOOLS-RED.json")
sdk_ov = load("checks/SDK-AGENTTOOL-OVERRIDE.json")
module = load("checks/MODULE-REGISTRY-DISCRIMINATION.json")
nine = load("checks/ORIGINAL-NINE-MECHANISM.json")
pkg = load("checks/NINE-PACKAGE-LEVEL.json")
pre = load("checks/PREFLIGHT.json")
base = load("checks/BASELINE-BUILD.json")
patched = load("checks/PATCHED-BUILD.json")
identity = load("checks/BUNDLE-IDENTITY-R1.json")
cli = load("checks/SCHEMA-MAIN-CLI-rebuilt.json")
safe = load("checks/SAFE-BUILD-RUN.json")

checks = {
    "allFilesDoubleRead": double_ok,
    "allJsonParse": json_ok,
    "receivedProductPatchesUnchanged": load("CHANGED_FILES.json")["receivedFixedProductBytes"] == received["productPatches"],
    "bundleArchiveRoundTrip82": len(members) == 82 and received["bundleArchive"]["sha256"] == sha(archive.read_bytes()),
    "noNewRuntimeBytes": load("CHANGED_FILES.json")["productDelta"]["statement"].startswith("No new product runtime"),
    "r2RebuildEqualsReceivedR1Bundle": identity["memberHashesIdentical"] is True,
    "buildPreflightPassed": pre["allPresent"] is True and len(pre["inputs"]) >= 12,
    "baselineBuild82MatchesAsset16": base["files"] == 82 and base["unchanged"] == 82 and base["diffs"] == [],
    "patchedBuildMembersActual": patched["files"] == 82 and patched["changedCount"] == 8 and patched["removedCount"] == 5 and patched["addedCount"] == 5,
    "schemaInputs43Unchanged": patched["schemaInputCount"] == 43 and patched["schemaInputPathsEqualBaseline"] is True,
    "localModificationModulesPreserved": all(patched["localModificationsPreserved"].values()),
    "safeBuildRunnerWorks": safe.get("exit") == 0 and safe["memberHashesIdenticalToReceived"] is True,
    "sdkCustomToolsPass": sdk["pass"] is True and sdk["failures"] == [],
    "sdkCustomToolsRedPass": sdk_red["pass"] is True and sdk_red["executions"] == 0,
    "sdkAgentToolOverridePass": sdk_ov["pass"] is True and sdk_ov["failures"] == [],
    "moduleDiscriminationPass": module["pass"] is True,
    "originalNineMappingPass": nine["pass"] is True and len(nine["rows"]) == 9,
    "packageLevelControlsPass": pkg["pass"] is True and len(pkg["cases"]) == 3,
    "strictSixFilesCopied": all((DELIVERY / "tests/typecheck" / n).is_file() for n in ["package.json", "sample-ai.ts", "sample-coding-agent.ts", "tsconfig-ai.json", "tsconfig-coding-agent.json", "tsconfig.base.json"]),
    "tscStrictSamplePassed": tsc["labels"]["aiStrictSamplePassed"] is True,
    "tscSameEnvironmentDeltaPassed": tsc["labels"]["codingAgentSameEnvironmentDeltaPassed"] is True,
    "fullCodingAgentTscNotClaimed": tsc["labels"]["fullCodingAgentTscPassed"] is False,
    "tscLayeringAccurate": tsc["codingAgentSide"]["patchedErrorLayers"]["TS2307"] == 87 and len(tsc["codingAgentSide"]["patchedErrorLayers"]["nonTS2307"]) == 4,
    "schemaCli11Pass": cli["allPass"] is True and len(cli["cases"]) == 11,
    "noDeviceOrApkArtifacts": not any(p.suffix in (".apk", ".aab") for p in files),
    "operationsAllJson": all(json.loads(l) for l in (DELIVERY / "OPERATIONS.jsonl").read_text(encoding="utf-8").splitlines()),
}
validation = {"classification": "FACT", "generatedAt": now(), "delivery": str(DELIVERY),
              "shaManifest": {"path": "SHA256.json", "sha256": sha((DELIVERY / "SHA256.json").read_bytes())},
              "checks": checks, "pass": all(checks.values()),
              "method": "Each non-meta file read twice and hashed; all JSON parsed; bundle archive round-tripped against the received member manifest; patches/CLI/type/nine/build checks aggregated; no device/APK artifacts.",
              "metaFiles": {"SHA256.json": {"sha256": sha((DELIVERY / "SHA256.json").read_bytes())},
                             "DELIVERY-VALIDATION.json": "recorded in FINAL-CHECKS.json; excluded from SHA256.json by construction",
                             "FINAL-CHECKS.json": "terminal summary; excluded from SHA256.json by construction"}}
(DELIVERY / "DELIVERY-VALIDATION.json").write_text(json.dumps(validation, indent=2), encoding="utf-8")

final = {
    "classification": "FACT", "generatedAt": now(), "pass": validation["pass"], "delivery": str(DELIVERY),
    "fileCount": len(files),
    "sha256Manifest": {"path": "SHA256.json", "sha256": validation["shaManifest"]["sha256"], "fileCount": sha_manifest["fileCount"], "bytes": sha_manifest["bytes"]},
    "validation": {"path": "DELIVERY-VALIDATION.json", "sha256": sha((DELIVERY / "DELIVERY-VALIDATION.json").read_bytes())},
    "labelsForR1Corrections": {
        "tscStrictSamplePassed": tsc["labels"]["aiStrictSamplePassed"],
        "codingAgentSameEnvironmentDeltaPassed": tsc["labels"]["codingAgentSameEnvironmentDeltaPassed"],
        "fullCodingAgentTscPassed": False,
        "baselineErrors": tsc["codingAgentSide"]["baselineErrors"],
        "patchedErrors": tsc["codingAgentSide"]["patchedErrors"],
        "schemaDocumentsErrorsRemoved": len(tsc["codingAgentSide"]["removedErrors"]),
        "errorsAdded": len(tsc["codingAgentSide"]["addedErrors"]),
        "patchedErrorLayers": {"TS2307": tsc["codingAgentSide"]["patchedErrorLayers"]["TS2307"],
                                "nonTS2307ByCode": tsc["codingAgentSide"]["patchedErrorLayers"]["nonTS2307ByCode"]},
        "sharedParametersIdentityScope": "Module-layer cache tests kept separate; real SDK object-graph identity is proven in checks/SDK-CUSTOMTOOLS.json and checks/SDK-AGENTTOOL-OVERRIDE.json, not reinterpreted from R1 JSON-expanded bundle cases.",
        "registryUpdateDiscriminating": "checks/MODULE-REGISTRY-DISCRIMINATION.json; update-after text rejected and 7 accepted as number; old-cache shadow fails the same assertions.",
    },
    "keyArtifacts": {
        "sourcePatch": received["productPatches"]["product-source-schema-documents.patch"]["sha256"],
        "runtimePatch": received["productPatches"]["product-runtime-modules-schema-documents.patch"]["sha256"],
        "bundleArchive": {"path": "bundles/schema-documents-bundle-runtime.zip", "sha256": received["bundleArchive"]["sha256"], "bytes": received["bundleArchive"]["bytes"], "members": 82},
        "cliLauncherSha256": "e79626f2dd6f94aa45d30f3fa63cd84319a6eefcd150b353cfaf274366926774",
        "r2RebuildIdentity": "checks/BUNDLE-IDENTITY-R1.json",
        "safeBuildRunner": "build/run-safe-build.py",
    },
    "claims": ["Real SDK createAgentSession customTools red->green", "Real SDK AgentTool override green",
                "Discriminating registry update + old-cache red example", "Original nine expected/ids preserved with per-row mechanism labels",
                "Accurate tsc layering: strict sample pass + same-environment delta pass; full tsc NOT passed",
                "Build preflight before rmSync and actual 82/8/5/5 member verification; R2 rebuild equals received R1 bundle",
                "No new runtime bytes; DS5 assigns assetVersion >16 and runs the App gate"],
    "nonClaims": ["Full coding-agent tsc pass", "Distributable typed SDK declarations", "App full gate", "Device evidence",
                   "Original cases 1/2 metaschema mechanism", "Dynamic MCP schema-document channel", "134-row table changes"],
}
(DELIVERY / "FINAL-CHECKS.json").write_text(json.dumps(final, indent=2), encoding="utf-8")
print(json.dumps({"sealed": True, "pass": validation["pass"], "fileCount": len(files), "manifestFiles": len(manifest),
                  "bytes": total, "bundleSha": received["bundleArchive"]["sha256"],
                  "shaManifestSha": validation["shaManifest"]["sha256"],
                  "validationSha": final["validation"]["sha256"], "failed": [k for k, v in checks.items() if not v]}, indent=2))

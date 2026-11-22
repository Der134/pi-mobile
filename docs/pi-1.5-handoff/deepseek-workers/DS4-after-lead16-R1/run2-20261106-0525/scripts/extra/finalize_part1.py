
from pathlib import Path
import hashlib, json, os, shutil, time

ROOT = Path(r"D:\PiAndroidTemp\workspaces\DS4-after-lead16-R1-20261106-0510")
DELIVERY = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R1\run2-20261106-0525")
PROJECT = Path(r"F:\workspace\pi-mobile")
OLD = PROJECT / "docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16-R1"
BUNDLE = PROJECT / "docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/BUNDLE-V2"
NODE_PATH = "D:/Programs/nodejs/node.exe"
sha = lambda b: hashlib.sha256(b).hexdigest()
def sh(p):
    p = Path(p)
    return sha(p.read_bytes()) if p.is_file() else None
def jload(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))
def now():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")
ops_path = ROOT / "ops.jsonl"
def log_op(phase, argv, cwd, exit_code, logs=None, note=None):
    with open(ops_path, "a", encoding="utf-8") as f:
        f.write(json.dumps({"at": now(), "phase": phase, "argv": argv, "cwd": str(cwd),
                            "envTemp": os.environ.get("TEMP"), "exit": exit_code,
                            "logs": logs or [], "note": note}, ensure_ascii=False) + "\n")

engine = ROOT / "root/runtime/pi-apk"
SRC = next((ROOT / "src-official").iterdir())
checks = DELIVERY / "checks"
api = jload(checks / "PATCH-APPLY.json")
pb = jload(checks / "PATCHED-BUILD.json")
bb = jload(checks / "BASELINE-BUILD.json")
prep = jload(checks / "prep.json")
asm = jload(checks / "ASSEMBLY.json")
ts = jload(checks / "TSC-SUMMARY.json")
bd = jload(DELIVERY / "bundles/BUNDLE-DELIVERY.json")
p4fix = jload(checks / "P4-RED-FIXTURE.json")
typeenv = jload(checks / "TYPE-ENV.json")
reuse = jload(checks / "REUSE-ADAPTATIONS.json")

shutil.copyfile(ROOT / "PLAN.md", DELIVERY / "PLAN.md")
shutil.copyfile(ROOT / "ledger.tsv", DELIVERY / "ledger.tsv")
for p in sorted((ROOT / "logs").glob("adapter-*.diff")):
    dst = checks / "logs/adapters" / p.name
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(p, dst)
extra = {}
for p in sorted((ROOT / "tools").glob("*.py")):
    dst = DELIVERY / "scripts/extra" / p.name
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(p, dst)
    extra[p.name] = sh(dst)

iv = jload(ROOT / "checks/inputs-verify.json")
trimmed = {
    "classification": "FACT",
    "generatedAt": iv.get("startedAt"),
    "argv": iv.get("argv"), "cwd": iv.get("cwd"), "python": iv.get("python"),
    "env": iv.get("env"),
    "candidate": iv.get("candidate"),
    "zip": {k: iv["zip"][k] for k in ("memberCount", "fileMemberCount", "dirMemberCount", "testzipBadMember", "unsafeCount", "unsafeMembers", "internal", "engineManifestContent")},
    "repos": {k: {"head": v.get("head"), "branch": v.get("branch"), "badPorcelainLines": len(v.get("statusPorcelain") or [])} for k, v in iv.get("repos", {}).items()},
    "deliveryParentCheck": iv.get("deliveryParent"), "priorDeliveryFound": iv.get("deliveryTarget"),
    "note": "Raw porcelain lists omitted from this copy because the root repo has ~2276 untracked scratch files; complete pre-run git status is in root-status-before.txt / app-status-before.txt.",
}
(checks / "INPUTS-VERIFY.json").write_text(json.dumps(trimmed, indent=2, ensure_ascii=False), encoding="utf-8")

meta = jload(ROOT / "tools/build-patched/BUILD-METAFILES.json")
changed = set(pb["changedFiles"])
bundle_dir_rel = "dist/bundle/"
mapping = {}
for m in meta:
    for out, info in m["outputs"].items():
        rel_out = out.replace("\\", "/")
        idx = rel_out.find(bundle_dir_rel)
        rel = rel_out[idx + len(bundle_dir_rel):] if idx >= 0 else None
        if rel in changed:
            inps = sorted(i.replace("\\", "/") for i in info.get("inputs", {}))
            mapping.setdefault(rel, {"output": rel_out, "bytes": info.get("bytes"), "inputs": inps,
                                     "patchedInputs": [i for i in inps if "pi-ai/dist/utils/validation.js" in i or "tool-definition-wrapper.js" in i],
                                     "schemaInputCount": sum(1 for i in inps if "/pi-schema/" in i)})
missing = [c for c in changed if c not in mapping]
(checks / "BUNDLE-INPUT-MAP.json").write_text(json.dumps({
    "classification": "FACT",
    "note": "Esbuild metafile mapping from each changed bundle member back to its inputs (patched runtime modules listed where they are inputs).",
    "changedMembers": sorted(changed), "mapped": mapping, "unmapped": missing,
    "patchedRuntimeInputs": pb["patchedModuleInputs"],
}, indent=2, ensure_ascii=False), encoding="utf-8")

inputs = {
    "classification": "FACT",
    "generatedAt": now(),
    "candidateSource": {"path": str(PROJECT / "docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip"),
                        "sha256": "7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659", "bytes": 427334154,
                        "members": 622, "zipTest": "clean", "unsafeMembers": 0,
                        "source": "checks/INPUTS-VERIFY.json and checks/prep.json"},
    "engineAssets": {"pi.tgz": {"sha256": "0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505", "bytes": 15063211},
                     "npm.tgz": {"sha256": "cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866", "bytes": 51181628},
                     "engine_manifest.json": {"sha256": "31dfc95e5fae222818249f2de6f5b644784d276b7eb6c8a85b0d1bd7d79752a2", "content": {"assetVersion": 16, "piVersion": "1.5.0"}}},
    "runtimeBeforePatch": {"package": "@earendil-works/pi-coding-agent", "version": "1.5.0",
                           "bin": {"pi": "dist/bundle/cli.js"}, "shippedBundleFileCount": 82,
                           "shippedCliSha256": "e79626f2dd6f94aa45d30f3fa63cd84319a6eefcd150b353cfaf274366926774",
                           "evidence": "checks/baseline-files.json"},
    "officialSource": {"path": str(PROJECT / "docs/pi-1.5-handoff/C1-R4/archives/pi-official.tgz"),
                       "sha256": "1015146ce05a9219a0256861013633b10609668c6d14187fc8f47f540befaea3", "bytes": 10425575,
                       "commit": "f9a26365568127461c47a07a37dcb42c140a3ac5", "extractedAs": SRC.name},
    "bundleBuild": {"script": "BUNDLE-V2/build-current-runtime-bundle.mjs", "scriptSha256": sh(BUNDLE / "build-current-runtime-bundle.mjs"),
                    "companion": "BUNDLE-V2/official-oauth-load.ts", "companionSha256": sh(BUNDLE / "official-oauth-load.ts"),
                    "invocation": [NODE_PATH, "<tools/build-{baseline,patched}/build-current-runtime-bundle.mjs>", str(engine), "F:/Pi/node_modules/esbuild"],
                    "esbuildVersion": "0.28.2",
                    "evidence": ["checks/BASELINE-BUILD.json", "checks/PATCHED-BUILD.json", "checks/logs/build-baseline.stdout.txt", "checks/logs/build-patched.stdout.txt"]},
    "toolchain": {"node": NODE_PATH, "nodeVersion": "v24.21.0",
                  "esbuildPath": "F:/Pi/node_modules/esbuild", "esbuildVersion": "0.28.2",
                  "typescript": {"entry": "D:/Programs/cursor/resources/app/extensions/node_modules/typescript/lib/_tsc.js", "version": ts["tsc"]},
                  "python": "F:/Program Files/Python314/python.exe"},
    "typeEnvironment": {"kind": typeenv["kind"], "path": typeenv["path"], "target": typeenv["target"],
                        "usage": "offline tsc harness only; same for baseline and patched; not shipped", "evidence": "checks/TYPE-ENV.json"},
    "fixtures": {n: {"sha256": sh(checks / "fixtures/schema-registry" / n)} for n in
                 ["vocabulary.json", "metaschema-no-validation.json", "format-assertion.json", "format-assertion-false.json", "format-assertion-true.json"]},
    "regressionInputs": {
        "schemaMainCliCases": {"path": "BUNDLE-V2/SCHEMA-MAIN-CLI.json", "sha256": sh(BUNDLE / "SCHEMA-MAIN-CLI.json")},
        "schemaCasesSource": {"path": "lead/schema-nine-fix/runtime-check.mjs", "sha256": sh(PROJECT / "docs/pi-1.5-handoff/lead/schema-nine-fix/runtime-check.mjs")},
        "sixPackageTree": str(ROOT / "root/runtime/npm"),
        "powerlineRedFixture": {"originalIndexSource": p4fix["originalIndex"]["source"], "originalIndexSha256": p4fix["originalIndex"]["sha256"], "bundledFinalIndexSha256": p4fix["bundledFinalIndex"]["sha256"]},
        "leaderScenarioFixtures": {k: v for k, v in reuse.items() if k.startswith("scenario")} or "copied under reused/scenario-fixtures; recorded in checks/REUSE-ADAPTATIONS.json",
        "fixtureCopyNote": "The leader scenario fixtures are also copied to the task root tools/ and tools/scenarios dirs because the reused P2/P4/P8 scripts resolve them there; they are not product files.",
    },
    "priorDeliveryReference": {"path": str(OLD), "readOnly": True,
                               "usedAs": "reference inputs only (scripts/patches/typecheck configs copied to this task root; exact adaptation diffs in checks/REUSE-ADAPTATIONS.json; no old-path script executed directly)",
                               "files": reuse["files"], "replacements": reuse["replacements"]},
    "environment": {"entry": r"D:\PiAndroidDispatch\pi-1.5-final-20261106\Run-DS4.cmd",
                    "tempEnv": {"TEMP": "D:\\PiAndroidTemp\\temp", "TMP": "D:\\PiAndroidTemp\\temp", "TMPDIR": "D:\\PiAndroidTemp\\temp"},
                    "workspaceRoot": "D:\\PiAndroidTemp\\workspaces", "taskRoot": str(ROOT), "deliverySubdir": str(DELIVERY),
                    "verification": "Run-DS4.cmd Verify-Environment.py PASS at start (current + python/node/powershell children all D:\\PiAndroidTemp\\temp)"},
    "repos": {"root": {"path": str(PROJECT), "head": "69ec483749f2139a548b6e2de4df968ca04e81b9", "porcelainLines": 2276, "role": "docs/handoff repo; only this delivery subdir added"},
              "app": {"path": str(PROJECT / "pipocket"), "head": "7182ed947b97aba909dd39858d0ac0455b53262f", "porcelainLines": 53, "role": "product repo; read-only in this run"}},
    "newRuntimeDependencies": [],
    "productChangesInThisRound": "4 official source files + 2 runtime modules only; the reviewed minimal schemaDocuments design; no global registration API, no new cache framework, no provider/model schema leak, no App UI/config/protocol change.",
}
(DELIVERY / "INPUTS.json").write_text(json.dumps(inputs, indent=2, ensure_ascii=False), encoding="utf-8")

src_files = ["packages/ai/src/types.ts", "packages/ai/src/utils/validation.ts",
             "packages/coding-agent/src/core/extensions/types.ts", "packages/coding-agent/src/core/tools/tool-definition-wrapper.ts"]
rt_files = ["node_modules/@earendil-works/pi-ai/dist/utils/validation.js", "dist/core/tools/tool-definition-wrapper.js"]
changed_files = {
    "classification": "FACT",
    "productSource": [{"path": rel, "beforeSha256": sh(ROOT / "originals/source" / rel), "afterSha256": sh(SRC / rel),
                       "bytesAfter": (SRC / rel).stat().st_size} for rel in src_files],
    "productRuntimeModules": [{"path": rel, "beforeSha256": sh(ROOT / "originals/runtime" / rel), "afterSha256": sh(engine / rel),
                               "bytesAfter": (engine / rel).stat().st_size} for rel in rt_files],
    "productBundle": {"bundleDir": "dist/bundle", "fileCount": pb["files"], "changedFiles": pb["changedFiles"],
                      "removedFiles": pb["removedFiles"], "addedFiles": pb["addedFiles"],
                      "cliLauncherSha256": pb["cliSha256"], "archive": bd["archive"],
                      "note": "Rebuilt from the patched runtime modules with the official BUNDLE-V2 script; 43 pi-schema inputs unchanged; 4 existing local-modification modules preserved.",
                      "schemaInputCount": pb["schemaInputCount"], "metafileInputs": pb["metafileInputs"],
                      "inputMap": "checks/BUNDLE-INPUT-MAP.json"},
    "deliveryArtifacts": {"patches": [{"path": "patches/product-source-schema-documents.patch", "sha256": asm["patches"]["sourcePatchSha256"]},
                                      {"path": "patches/product-runtime-modules-schema-documents.patch", "sha256": asm["patches"]["runtimePatchSha256"]}],
                          "afterImages": {"source": 4, "runtime": 2, "bundle": 82},
                          "tests": "tests/ (red, green, module, schema CLI, P2/P8/P4 harnesses + fixtures)",
                          "scripts": "scripts/ (delivered harnesses) and scripts/extra/ (this run's executor scripts)"},
    "nonProductChanges": {"appRepo": "none (read-only)", "docsRepo": "only this delivery subdirectory and its files", "sharedPipocket": "none", "sealedInputs": "none modified"},
    "noAppChanges": True,
}
(DELIVERY / "CHANGED_FILES.json").write_text(json.dumps(changed_files, indent=2, ensure_ascii=False), encoding="utf-8")

open_items = {
    "classification": "FACT",
    "openItems": [
        {"id": "APP-FULL-GATE", "owner": "DS5 (+DS6)", "status": "UNKNOWN", "needed": "DS5 takes these new bytes into the App engine asset (assetVersion >16 assigned by DS5), rebuilds the APK/App and runs the full App gate; this run only proves the host JS engine chain and rebuilt bundle."},
        {"id": "DEVICE-EVIDENCE", "owner": "DS6", "status": "UNKNOWN", "needed": "Real phone/tablet evidence for the new asset version; this run is host-only and performs no device commands."},
        {"id": "ASSET-VERSION", "owner": "DS5", "status": "UNKNOWN", "needed": "DS5 must assign a new assetVersion higher than 16 and update the manifest; this delivery deliberately does not reuse 16 bytes or invent a version."},
        {"id": "SHIPPED-DTS", "owner": "DS5/leader", "status": "UNKNOWN", "needed": "The optional field was added to official TS source; generated shipped d.ts for third-party extension authors is not rebuilt in this run."},
        {"id": "DYNAMIC-MCP-DOC-INPUT", "owner": "leader/DS4 follow-up", "status": "UNKNOWN", "needed": "MCP dynamic tools still have no standard channel to carry local schema documents; boundary preserved, not fabricated."},
        {"id": "FULL-REPO-TSC", "owner": "DS5/leader", "status": "UNKNOWN", "needed": "Full monorepo tsc is blocked offline by omitted generated provider data JSONs and some @types; this run uses the existing strict sample + baseline/patched delta."},
        {"id": "PRIOR-DELIVERY-READONLY", "owner": "leader", "status": "FACT", "needed": "Prior DS4-after-lead16-R1 delivery left unchanged; this run is a separate subdirectory."},
        {"id": "MODEL-THINKING-TIER", "owner": "leader", "status": "UNKNOWN", "needed": "Model/thinking tier not visible in this entry; not claimed."},
        {"id": "POWERLINE-RED-FIXTURE-SOURCE", "owner": "leader", "status": "FACT", "needed": "The controlled red fixture uses C4-R1/main-task/powerline-index.before.ts (17a0223e...); if that fixed input moves, reproduce from the same hash."},
    ],
}
(DELIVERY / "OPEN-ITEMS.json").write_text(json.dumps(open_items, indent=2, ensure_ascii=False), encoding="utf-8")

ds5 = """# DS5 接入清单（DS4-after-lead16-R1 run2 窄增量，宿主侧已验）

**范围（FACT）**：只含 schemaDocuments 消费链窄增量；不含 App、设备、正式 APK、发布结论。所有哈希均为本轮交付文件实测。

## 1. 产品补丁（两份，分开）

| 补丁 | SHA256 | 作用 |
|---|---|---|
| patches/product-source-schema-documents.patch | %s | 官方源码 4 文件：Tool.schemaDocuments 类型、validateToolArguments 显式 registry 分支（绕过 parameters-only WeakMap）、ToolDefinition 字段、两个显式投影 |
| patches/product-runtime-modules-schema-documents.patch | %s | 实际运行模块 2 个：pi-ai dist validation.js、coding-agent dist tool-definition-wrapper.js |

- 语义：仅当工具显式携带 schemaDocuments 时才向 pi-schema compile 传 schemas；无该字段工具继续走原 formats/coerce/unresolvedRefs 与 WeakMap。无全局注册 API、无新缓存框架、无新运行依赖、不进入模型/provider 请求。
- 两份补丁均已 git -c core.autocrlf=false apply --check + apply 验证，并由本轮树内 originals→patched 重新生成（与参考输入逐字节一致），见 checks/PATCH-APPLY.json。

## 2. 引擎运行包（bundle）

- 归档：bundles/schema-documents-bundle-runtime.zip，SHA256 %s，%d 字节，82 成员。
- 变更：8 个成员字节变化（5 个新 chunk 名 + cli-runtime.js/index.js/rpc-entry.js）；旧 5 个 chunk 名应删除，禁止旧 chunk 与新 chunk 混用。
- 不变：43 个 pi-schema 补丁输入、4 个既有 local-modification 模块（auth-storage.js / package-manager.js / settings-manager.js / mcp/config.js）哈希与资产16一致；dist/bundle/cli.js launcher SHA 仍 e79626f2dd6f94aa45d30f3fa63cd84319a6eefcd150b353cfaf274366926774。
- 装配方式：用 BUNDLE-V2 官方 build-current-runtime-bundle.mjs（+ official-oauth-load.ts companion，esbuild 0.28.2）对解包 pi-apk 运行树重建；基线重建 82/82 与资产16逐字节一致（证据 checks/BASELINE-BUILD.json），修后重建见 checks/PATCHED-BUILD.json 与 checks/BUNDLE-INPUT-MAP.json。

## 3. DS5 必须做的事

1. 将本 bundle 的 82 个成员整体替换 pi-apk/dist/bundle（先删旧目录再放新文件；不得只覆盖同名文件）。
2. 同步 runtime 2 个模块（或使用产品补丁重放）到 pi-apk 运行树；保持 4 个 local-modification 模块与 43 个 pi-schema 输入不变。
3. 由 DS5 统一分配 assetVersion > 16 的新值并更新 engine_manifest.json / 相关冻结清单；不得沿用 16 或复用旧字节。
4. 重打 App 后跑完整 App 门（本增量只负责宿主 JS 引擎链与 bundle 证据）；设备矩阵归 DS6。

## 4. 已验证范围（可复核）

- 未修红例：executions 0 / faux 2 / isError true / expected >= 10（checks/REGISTRY-RED.json，pristine asset16 引擎）。
- 修后绿例：12 工具 / 13 faux 调用，有效工具恰执行 1 次、无效 0 次；coercion 42；unresolvedRefs 拒绝；无 schemaDocuments 旧工具回归（checks/REGISTRY-GREEN.json）。
- 模块级：7 项缓存隔离/投影/不泄漏检查全过（checks/MODULE-CHECKS.json）；provider HTTP 请求体只含 description/name/parameters。
- 11/11 固定 schema CLI 用例（checks/SCHEMA-MAIN-CLI-rebuilt.json）；六包加载 34 工具/44 命令；ask/todo/dialogs、powerline 矩阵通过。
- 类型：tsc 6.0.3，ai 严格样例 exit 0；coding-agent baseline 96 错（含 5 个 schemaDocuments 缺失）→ 修后 91 错、0 schemaDocuments、0 新增（checks/TSC-SUMMARY.json）。
""" % (asm["patches"]["sourcePatchSha256"], asm["patches"]["runtimePatchSha256"], bd["archive"]["sha256"], bd["archive"]["bytes"])
(DELIVERY / "DS5-NARROW-INCREMENT.md").write_text(ds5, encoding="utf-8", newline="\n")

log_op("delivery-metadata", ["python", "scripts/extra/finalize_part1.py"], str(ROOT), 0,
       [{"path": "INPUTS.json", "sha256": sh(DELIVERY / "INPUTS.json")},
        {"path": "CHANGED_FILES.json", "sha256": sh(DELIVERY / "CHANGED_FILES.json")},
        {"path": "OPEN-ITEMS.json", "sha256": sh(DELIVERY / "OPEN-ITEMS.json")},
        {"path": "DS5-NARROW-INCREMENT.md", "sha256": sh(DELIVERY / "DS5-NARROW-INCREMENT.md")},
        {"path": "checks/INPUTS-VERIFY.json", "sha256": sh(checks / "INPUTS-VERIFY.json")},
        {"path": "checks/BUNDLE-INPUT-MAP.json", "sha256": sh(checks / "BUNDLE-INPUT-MAP.json")}],
       "INPUTS/CHANGED_FILES/OPEN-ITEMS/DS5 increment/BUNDLE-INPUT-MAP written from measured values; PLAN+ledger+adapter diffs+executor scripts archived.")
print(json.dumps({"part1": "done", "inputs": sh(DELIVERY / "INPUTS.json"), "changed": sh(DELIVERY / "CHANGED_FILES.json"),
                  "open": sh(DELIVERY / "OPEN-ITEMS.json"), "ds5": sh(DELIVERY / "DS5-NARROW-INCREMENT.md"),
                  "bundleInputMapUnmapped": missing}, indent=1))

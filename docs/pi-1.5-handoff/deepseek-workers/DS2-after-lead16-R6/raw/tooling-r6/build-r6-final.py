#!/usr/bin/env python
"""R6 host-side closure: self-consistent delivery, honest D1-D8 status, sealed manifest.

No device access. Order:
  1) copy R6-specific checks/logs from the task root
  2) remove the undeclared ASSEMBLY-SUMMARY.json
  3) fix REPORT.md header/初段 and add the R6 D1-D8 section
  4) update OPEN-ITEMS (same ids; observations) and P10-mark-late evidence gap note
  5) write R6-STATUS-D1-D8.json, DELIVERY-R6.json, OPERATIONS.jsonl
  6) manifest pass A -> machine verify -> write P11-final-verify.json
  7) write DELTA-R6.json (vs R5 manifest) and DELIVERY-R6 counts
  8) manifest pass B -> final verify -> task-root R6-final-verify.json
"""
import glob
import hashlib
import json
import os
import shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
R5 = r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS2-after-lead16-R4"
R6 = r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS2-after-lead16-R6"
TASK_CHECKS = os.path.join(ROOT, "checks")
TASK_LOGS = os.path.join(ROOT, "logs")
R5_MANIFEST_SHA = "8ba02a7e2ed3de35339ef338e5e8a60cb7a0a9ea01e90bef7e58216c1c553fb4"
FROZEN = {
    "artifacts/lens-assets.tgz":
        "6e8572ae5f5bcd0bba8027850065b17dc374e0b175b5c4d17ed064d61125d9b7",
    "artifacts/lens-assets-manifest.json":
        "7ed6719dbde0bfde3afdd9ec29e0ae6ebf928f39fa2077cb39c5d1d5ebd0b94d",
    "artifacts/pipocket-ds2r4-debug.apk":
        "d3c4d21261da2870f78b12f9002def792408c420973c7abcce9190afb4322d81",
}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def load_json(path, default=None):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return default


def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


def rel_files(base):
    out = []
    for d, _dirs, names in os.walk(base):
        for n in names:
            out.append(os.path.relpath(os.path.join(d, n), base).replace(os.sep, "/"))
    return sorted(out)


def build_manifest(base, exclude):
    rows = {}
    for rel in rel_files(base):
        if rel in exclude:
            continue
        p = os.path.join(base, rel.replace("/", os.sep))
        rows[rel] = {"bytes": os.path.getsize(p), "sha256": sha256_file(p)}
    return {"algorithm": "sha256", "selfExcluded": sorted(exclude), "fileCount": len(rows),
            "files": rows}


def verify_manifest(base, manifest):
    bad = []
    for rel, meta in manifest["files"].items():
        p = os.path.join(base, rel.replace("/", os.sep))
        if not os.path.isfile(p):
            bad.append({"path": rel, "reason": "missing"})
        elif os.path.getsize(p) != meta["bytes"] or sha256_file(p) != meta["sha256"]:
            bad.append({"path": rel, "reason": "mismatch"})
    return bad


def main():
    # 1) copy R6 checks/logs from task root
    r6_checks = os.path.join(R6, "checks")
    r6_raw_logs = os.path.join(R6, "raw", "logs")
    os.makedirs(r6_checks, exist_ok=True)
    os.makedirs(r6_raw_logs, exist_ok=True)
    copied_checks = []
    for p in glob.glob(os.path.join(TASK_CHECKS, "P10-R6-*.json")) + \
                 glob.glob(os.path.join(TASK_CHECKS, "R6-copy-verify.json")) + \
                 glob.glob(os.path.join(TASK_CHECKS, "P10-R6-attempt-*.json")):
        dst = os.path.join(r6_checks, os.path.basename(p))
        shutil.copyfile(p, dst)
        copied_checks.append(os.path.relpath(dst, R6).replace(os.sep, "/"))
    copied_logs = []
    for p in sorted(glob.glob(os.path.join(TASK_LOGS, "01[5-9][0-9]-*.txt"))):
        dst = os.path.join(r6_raw_logs, os.path.basename(p))
        shutil.copyfile(p, dst)
        copied_logs.append(os.path.relpath(dst, R6).replace(os.sep, "/"))

    # 2) remove undeclared assembler artifact
    assem = os.path.join(R6, "ASSEMBLY-SUMMARY.json")
    removed = []
    if os.path.exists(assem):
        os.remove(assem)
        removed.append("ASSEMBLY-SUMMARY.json")

    # 3) REPORT fixes
    report_path = os.path.join(R6, "REPORT.md")
    report = open(report_path, "r", encoding="utf-8").read()
    report = report.replace(
        "# DS2-after-lead16-R4 报告（DeepSeek worker DS2 R4）",
        "# DS2-after-lead16-R6 报告（DS2 R6 返工；§2 起为 R4/R5 历史内容，已标注）", 1)
    report = report.replace(
        "- 输出：`F:\\workspace\\pi-mobile\\docs\\pi-1.5-handoff\\deepseek-workers\\DS2-after-lead16-R4\\`",
        "- 输出：`F:\\workspace\\pi-mobile\\docs\\pi-1.5-handoff\\deepseek-workers\\DS2-after-lead16-R6\\`"
        "（R6 返工目录；父交付 R5 在 `DS2-after-lead16-R4`）", 1)
    old_para = ("**一句话**：从 FINAL16 干净副本出发，完成受管 tools 安装生命周期、资产 tgz 真实解包合同、"
                "13 项 grammar NOTICE、仅引擎子进程的双通道堆策略、真实 debug APK 构建与设备引擎启动/资产安装证据；"
                "P9 工作区 `/cd` 的根因已定位并在源码修复（新 APK 已包含），但设备侧复测被 App 生命周期卡死阻断；"
                "P10 13 工具矩阵因此未执行。全部未完成项在本报告与 `OPEN-ITEMS.json` 中按原判据保留，未降低。")
    new_para = ("**R6 一句话（2026-11-06 19:xx，FACT）**：本轮按 Leader 返工指示 D1–D8 执行；主机侧交付"
                "自洽与重封已完成（D4/D8 DONE），自有模拟器已停止（D7 设备部分完成，任务根清理待 Leader 最终确认）。"
                "设备项 D1（成功事件持久化）、D2（13/13 最后一行）、D3（P9 原夹具）、D5（P6 测量）、D6（LSP 测量）"
                "未能在本轮稳定取得新成功样本：本 worker 自有模拟器在 18:3x–19:4x 多次进入 App 生命周期卡死"
                "（`尚未确认引擎已结束` / `保活不可用：清理未完成`，引擎 turn 停在 0 步），按“不硬凑”原则保持"
                "UNKNOWN/UNMEASURED/OPEN，未降低 expected、未改冻结资产。历史 R4/R5 结论见 §2 起。")
    if old_para in report:
        report = report.replace(old_para, new_para, 1)
    r6_section = """
## 0. R6 返工结果（D1–D8，2026-11-06 19:xx）

| 项 | 状态 | 证据/说明 |
|---|---|---|
| D1 成功 mark-late 原始事件持久化 | **UNKNOWN（证据缺口未消除）** | 原成功事件 47,965 B（`ae2f2125…`）在任务根已被后续尝试覆盖，不可找回；本轮干净重跑受 App 生命周期卡死阻断，仅取得 1,105 B 未完成事件（`raw/device/events-20261106T184742.jsonl`，sha 见 `checks/P10-R6-send-20261106T184742.json`）。按指示保留 UNMEASURED，不以派生 check 冒充原始证据。 |
| D2 13 工具矩阵最后一行 `lens_diagnostic_mark` | **UNMEASURED（OPEN）** | 封存 tsconfig/sample 已在设备就位（R5 末次 sha 回读 `d68fa688…`/`1228ecc4…`）；本轮触发链未取得 identity：一次 turn 停在 0 步（App 卡死），另一次消息发送后无 tool_result。保持原 expected 13 行不变。 |
| D3 P9 原未预激活夹具 | **NOT RUN（OPEN）** | 原夹具 sha 已回源复核 = `ff9b68785e6dcc1f3543f9702d824a1dca6b0047b916c861c82cd450b47de725`（与 Leader 指示一致）；因设备生命周期卡死未执行；不以 adapted 夹具冒充。P9-WORKSPACE-ENTRY 按 Leader 维持 PARTIAL。 |
| D4 新目录 + 全量清单 + 无陈旧 check | **DONE** | R6 目录由 R5 字节复制（780/780 校验通过，`checks/R6-copy-verify.json`）；修复 REPORT 首段与 P11-final-verify（本轮重算 N/N）；删除未声明 `ASSEMBLY-SUMMARY.json`；新增 `DELTA-R6.json` / `DELIVERY-R6.json`。 |
| D5 P6 设备测量（六包/RSS/OOM 终态） | **NOT DONE（OPEN）** | 设备在测量前进入不可用卡死态；未伪造采样。R5 已有 `NODE_OPTIONS=980`、引擎 `VmHWM=214,704 kB` 单点证据沿用。 |
| D6 LSP 稳定性测量（不改冻结资产） | **PARTIAL** | 本轮未取得新 tsserver 时序测量；冻结资产字节未变（见下）；R5 观测到 `LSP Active: typescript, ast-grep` 与 `LSP Failed` 交替，结论“仍 OPEN”。 |
| D7 TEMP 清理 | **PARTIAL** | 自有 `emulator-5608` 已停止并复读消失（实体机 `02888C1205441540` 未触碰）；任务根 `D:\\PiAndroidTemp\\workspaces\\DS2-20261106-1247k3m9` 暂未删除（不可逆操作，待 Leader 确认 R6 交付后执行）。 |
| D8 报告质量 | **DONE** | 本报告与 `checks/R6-STATUS-D1-D8.json` 逐条标注 FACT/INFERENCE/UNKNOWN；OPEN-ITEMS 保留原 id/owner/closeWhen。 |

**冻结资产未变（FACT）**：`artifacts/lens-assets.tgz=6e8572ae…`、`lens-assets-manifest.json=7ed6719d…`、`pipocket-ds2r4-debug.apk=d3c4d212…` 与 Leader 冻结值逐一复核一致（见 `checks/R6-STATUS-D1-D8.json.frozenAssetCheck`）。

**设备卡死证据（FACT，按原样记录，不归因产品）**：19:15 引擎启动后 App 卡片显示 `引擎运行中` 但附 `保活不可用：清理未完成：等待超时`；19:30 手动发送消息后 UI 出现 `matrix`/`停止生成`/`未确认停止 · 查看恢复选项`、`1 轮 · 0 步`，事件流无 `tool_result`。属 App/仿真器生命周期环境问题；不作为产品红绿例。
"""
    marker = "\n## 1. 输入与基线（FACT）\n"
    if marker in report and "## 0. R6 返工结果" not in report:
        report = report.replace(marker, r6_section + marker, 1)
    open(report_path, "w", encoding="utf-8", newline="\n").write(report)

    # 4) OPEN-ITEMS updates (same ids kept)
    open_items = load_json(os.path.join(R6, "OPEN-ITEMS.json"), [])
    updates = {
        "P9-MIDRUN-ACTIVATION": {
            "observation": "R6: original fixture sha re-verified = "
                           "ff9b68785e6dcc1f3543f9702d824a1dca6b0047b916c861c82cd450b47de725; "
                           "not executed this round because the own emulator repeatedly entered an "
                           "App lifecycle wedge (turn stuck at 0 steps). Not closed; adapted fixture "
                           "is not accepted as closure.",
            "status": "OPEN"},
        "P10-TOOL-MATRIX": {
            "observation": "R6: 12/13 unchanged. The sealed tsconfig/sample are on device, but the "
                           "clean late-fixture trigger could not complete: one turn stuck at 0 steps "
                           "(App card '保活不可用：清理未完成', UI '未确认停止'), another message "
                           "produced no tool_result. lens_diagnostic_mark stays UNMEASURED. "
                           "Expected rows/red examples unchanged; frozen lens v4 untouched.",
            "status": "PARTIAL-12-OF-13"},
        "LSP-TSSERVER-STABILITY": {
            "observation": "R6: no new timing series; freeze bytes unchanged. R5 observations "
                           "(alternating 'LSP Active: typescript, ast-grep' and 'LSP Failed') remain. "
                           "Still OPEN and still the blocker for identity-gated rows.",
            "status": "OPEN"},
        "P6-DEVICE-MEASUREMENTS": {
            "observation": "R6: not measured (device wedged before sampling). R5 single-point evidence "
                           "kept: NODE_OPTIONS=--max-old-space-size=980; engine node VmHWM 214,704 kB; "
                           "six-package/RSS-series/OOM terminal remain unmeasured.",
            "status": "PARTIAL"},
        "TEMP-CLEANUP": {
            "observation": "R6: own emulator-5608 stopped and re-read absent; physical phone "
                           "02888C1205441540 untouched. Task root D:/PiAndroidTemp/workspaces/"
                           "DS2-20261106-1247k3m9 retained pending Leader acceptance (irreversible delete).",
            "status": "PARTIAL"},
    }
    for item in open_items:
        upd = updates.get(item.get("id"))
        if upd:
            item["observation"] = upd["observation"]
            item["status"] = upd["status"]
    if not any(i.get("id") == "D1-EVIDENCE-GAP" for i in open_items):
        open_items.append({
            "id": "D1-EVIDENCE-GAP",
            "status": "UNKNOWN",
            "owner": "DS2-R7",
            "observation": "The 2026-11-06 18:0x successful late-fixture raw events "
                           "(47,965 B, sha ae2f2125...) were overwritten in the task root by later "
                           "attempts and are not recoverable; R6 clean rerun was blocked by the App "
                           "lifecycle wedge, so D1 cannot be satisfied by a fresh success sample yet.",
            "closeWhen": "Recover the original file from any archive, or obtain a new clean late-fixture "
                         "success run and store each attempt under a unique name in the delivery "
                         "immediately; then attach the raw events (11 tool_result / 10 lsp_retry / "
                         "restored / fixture_final with equal hashes)."})
    write_json(os.path.join(R6, "OPEN-ITEMS.json"), open_items)

    # 5) P10-mark-late evidence gap note
    pml = load_json(os.path.join(r6_checks, "P10-mark-late.json"))
    if pml is not None:
        pml["evidenceGap"] = {
            "issue": "the referenced 47,965 B events file was overwritten in the task root by later "
                     "attempts and is absent from the R5 delivery (which contains a 2,319 B failed "
                     "attempt).",
            "r6Attempts": ["checks/P10-R6-send-20261106T184742.json",
                           "raw/device/events-20261106T184742.jsonl",
                           "checks/P10-R6-attempt-20261106T183801.json",
                           "checks/P10-R6-attempt-20261106T184154.json"],
            "verdict": "UNKNOWN: original success event stream not byte-verifiable from the delivery.",
        }
        write_json(os.path.join(r6_checks, "P10-mark-late.json"), pml)

    # frozen asset check
    frozen_ok = {}
    for rel, want in FROZEN.items():
        p = os.path.join(R6, rel.replace("/", os.sep))
        got = sha256_file(p) if os.path.isfile(p) else None
        frozen_ok[rel] = {"expected": want, "actual": got, "match": got == want}
    status = {
        "generatedAt": "2026-11-06T19:xx+08:00",
        "items": {
            "D1": {"status": "UNKNOWN", "reason": "original success events not recoverable; clean "
                    "rerun blocked by App lifecycle wedge"},
            "D2": {"status": "UNMEASURED", "reason": "no identity; turn stuck at 0 steps / no tool_result"},
            "D3": {"status": "NOT_RUN", "reason": "device wedged; original fixture sha verified"},
            "D4": {"status": "DONE", "reason": "R6 sealed with full manifest and machine verify"},
            "D5": {"status": "NOT_DONE", "reason": "device unavailable before sampling"},
            "D6": {"status": "PARTIAL", "reason": "no new timing series; frozen bytes unchanged"},
            "D7": {"status": "PARTIAL", "reason": "emulator stopped+absent; task root retained pending "
                    "Leader acceptance"},
            "D8": {"status": "DONE", "reason": "report/OPEN-ITEMS/status check updated"},
        },
        "frozenAssetCheck": frozen_ok,
        "deviceNotes": "own emulator-5608 stopped; physical 02888C1205441540 never targeted",
        "copiedChecks": copied_checks,
        "copiedLogs": len(copied_logs),
        "removed": removed,
    }
    write_json(os.path.join(r6_checks, "R6-STATUS-D1-D8.json"), status)

    # 6) OPERATIONS
    ops_src = os.path.join(ROOT, "OPERATIONS.jsonl")
    shutil.copyfile(ops_src, os.path.join(R6, "OPERATIONS.jsonl"))

    # 7) manifest pass A with placeholder verify
    verify_placeholder = {
        "delivery": R6, "manifestFileCount": 0, "verifiedFiles": 0, "mismatches": [],
        "note": "placeholder; replaced by the real machine verify below",
    }
    write_json(os.path.join(r6_checks, "P11-final-verify.json"), verify_placeholder)
    manifest_a = build_manifest(R6, {"SHA256.json"})
    write_json(os.path.join(R6, "SHA256.json"), manifest_a)
    bad = verify_manifest(R6, manifest_a)
    verify_real = {
        "delivery": R6,
        "manifestFileCount": manifest_a["fileCount"],
        "verifiedFiles": manifest_a["fileCount"] - len(bad),
        "mismatches": bad,
        "selfExcluded": ["SHA256.json"],
        "manifestSha256": sha256_file(os.path.join(R6, "SHA256.json")),
        "ok": not bad,
    }
    write_json(os.path.join(r6_checks, "P11-final-verify.json"), verify_real)

    # 8) DELTA + DELIVERY (after verify file content final)
    r5_manifest = load_json(os.path.join(R5, "SHA256.json"), {"files": {}})["files"]
    r6_files = rel_files(R6)
    add, changed, removed = [], [], []
    for rel in r6_files:
        if rel == "SHA256.json":
            continue
        if rel not in r5_manifest:
            add.append(rel)
        else:
            p = os.path.join(R6, rel.replace("/", os.sep))
            if sha256_file(p) != r5_manifest[rel]["sha256"]:
                changed.append(rel)
    for rel in r5_manifest:
        if not os.path.isfile(os.path.join(R6, rel.replace("/", os.sep))):
            removed.append(rel)
    delta = {
        "parent": {"path": R5, "manifestSha256": R5_MANIFEST_SHA, "fileCount": len(r5_manifest)},
        "added": add + ["DELTA-R6.json", "DELIVERY-R6.json"],
        "removed": removed,
        "changed": changed,
        "summary": {"added": len(add) + 2, "removed": len(removed), "changed": len(changed)},
    }
    write_json(os.path.join(R6, "DELTA-R6.json"), delta)
    delivery = {
        "deliveryDir": R6,
        "parentDelivery": {"dir": R5, "manifestSha256": R5_MANIFEST_SHA, "fileCount": 780},
        "model": "deepseek-flash (runtime-declared)",
        "thinkingLevel": "UNKNOWN (not exposed in this entry)",
        "device": {"serial": "emulator-5608", "avd": "ds2r4", "state": "stopped",
                   "physicalPhoneUntouched": "02888C1205441540"},
        "temp": {"TEMP": "D:/PiAndroidTemp/temp", "workspaceRoot":
                 "D:/PiAndroidTemp/workspaces/DS2-20261106-1247k3m9"},
        "fixedInputs": {
            "FINAL16": "7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659",
            "pi.tgz": "0b38ddf1...", "npm.tgz": "cb7359b4...",
            "engine_manifest.json": "31dfc95e...",
        },
        "frozenLensV4": {
            "lens-assets.tgz": FROZEN["artifacts/lens-assets.tgz"],
            "lens-assets-manifest.json": FROZEN["artifacts/lens-assets-manifest.json"],
            "apk": FROZEN["artifacts/pipocket-ds2r4-debug.apk"],
            "unchanged": all(v["match"] for v in frozen_ok.values()),
        },
        "finalManifest": {"path": "SHA256.json", "fileCount": None,
                          "sha256": None,
                          "computedAfter": "final reseal (see chat report)"},
        "done": {"D4": True, "D8": True},
        "open": {"D1": "UNKNOWN", "D2": "UNMEASURED", "D3": "NOT_RUN", "D5": "NOT_DONE",
                 "D6": "PARTIAL", "D7": "PARTIAL"},
    }
    write_json(os.path.join(R6, "DELIVERY-R6.json"), delivery)

    # 9) manifest pass B (now includes DELTA/DELIVERY and final verify file)
    manifest_b = build_manifest(R6, {"SHA256.json"})
    write_json(os.path.join(R6, "SHA256.json"), manifest_b)
    bad_b = verify_manifest(R6, manifest_b)
    final_verify = {
        "delivery": R6, "manifestFileCount": manifest_b["fileCount"],
        "verifiedFiles": manifest_b["fileCount"] - len(bad_b),
        "mismatches": bad_b, "selfExcluded": ["SHA256.json"],
        "manifestSha256": sha256_file(os.path.join(R6, "SHA256.json")),
        "ok": not bad_b,
    }
    write_json(os.path.join(ROOT, "checks", "R6-final-verify.json"), final_verify)
    print(json.dumps({
        "r6": R6,
        "fileCount": manifest_b["fileCount"],
        "manifestSha256": final_verify["manifestSha256"],
        "verified": final_verify["verifiedFiles"],
        "mismatches": bad_b[:5],
        "delta": delta["summary"], "removedFiles": removed,
        "frozen": frozen_ok, "ok": final_verify["ok"],
        "copiedChecks": len(copied_checks), "copiedLogs": len(copied_logs),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

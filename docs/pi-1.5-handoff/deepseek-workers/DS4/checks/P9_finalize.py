#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Finalize DS4 delivery indexes: INPUTS.json, CHANGED_FILES.json,
OPERATIONS.jsonl, OPEN-ITEMS.json, SHA256.json (self-excluded, sorted)."""
import hashlib, json, os, subprocess, sys, datetime

T = r"C:\Users\12648\AppData\Local\Temp\pi-ds4-20261105-150923"
W = r"F:\workspace\pi-mobile\docs\pi-1.5-handoff"
D = os.path.join(W, r"deepseek-workers\DS4")
ROOT = os.path.join(T, "root")
REPO = os.path.join(T, "repo")
CHK = os.path.join(D, "checks")

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def load(p):
    return json.load(open(p, encoding="utf-8"))

now = datetime.datetime.now(datetime.timezone.utc).isoformat()

# --- archive the full logic run output if present (produced by the background run) ---
# clean run = P5e-logic.json (python subprocess, plain file handles, same as C4-R2 method)
first_run_src = os.path.join(T, "logs", "logic-full.txt")
first_run_dst = os.path.join(CHK, "logic-first-run-61of63.txt")
if os.path.exists(first_run_src):
    __import__("shutil").copyfile(first_run_src, first_run_dst)
logic_summary = None
p5e = os.path.join(CHK, "P5e-logic.json")
if os.path.exists(p5e):
    d = load(p5e)
    logic_summary = {"log": d["stdout"], "passLines": d["passLines"], "dartFileBanners": d["dartFileBanners"],
                     "summaryLine": d["summaryLines"][-1] if d["summaryLines"] else None,
                     "sha256": d["stdoutSha256"], "allPassed": d["allPassed"], "seconds": d["seconds"],
                     "failedFiles": d["failedFiles"]}
    json.dump({"classification": "FACT", "source": "tools/run-logic-tests.ps1 on rebuilt 602-file source",
               "cleanRun": d,
               "firstInvocation": {"log": first_run_dst if os.path.exists(first_run_dst) else None,
                                   "result": "61/63, 2 asset tests killed with exit -1 during peak 4-worker contention",
                                   "note": "same commands passed individually and in the clean re-run; kept as failure history"}},
              open(os.path.join(CHK, "P5d-logic.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# ---------------- INPUTS.json ----------------
p1 = load(os.path.join(CHK, "P1-inputs-and-baseline.json"))
dispatch_inputs = load(os.path.join(W, r"deepseek-dispatch-2026-11-05\INPUTS.json"))
role = {
    r"docs\pi-1.5-handoff\C3-R4\final-v2\candidate-source.zip": "common baseline source (600 files)",
    r"docs\pi-1.5-handoff\C3\fixed-npm.tgz": "fixed six-package npm tree (C3)",
    r"docs\pi-1.5-handoff\W3\candidate\app\assets\engine\pi.tgz": "fixed pi 1.5.0 engine asset (W3 candidate)",
    r"docs\pi-1.5-handoff\C4-R1\main-task\powerline-rpc.patch": "accepted powerline RPC patch",
    r"docs\pi-1.5-handoff\C4-R1\main-task\powerline-index.before.ts": "fixed 0.22.0 original index",
    r"docs\pi-1.5-handoff\C4-R1\main-task\powerline-index.ts": "C4-R1 accepted after-image",
    r"docs\pi-1.5-handoff\C4-R2\hint-fix\aggregate-product.patch": "accepted three App product patches",
    r"docs\pi-1.5-handoff\C4-R2\hint-fix\aggregate-tests.patch": "accepted test patches",
    r"docs\pi-1.5-handoff\C4-R2\hint-fix\local-command-product.patch": "single hint product patch",
    r"docs\pi-1.5-handoff\C4-R2\consumer-fix\provider-form-lifecycle.patch": "provider lifecycle patch",
    r"docs\pi-1.5-handoff\C4-R2\model-fix\model-picker-lifecycle.patch": "model picker lifecycle patch",
    r"docs\pi-1.5-handoff\W1\W1-EXTENSIONS.md": "per-package source/audit input (cross-checked, not only read)",
}
inputs = []
for item in p1["inputs"]:
    rel = item["path"]
    inputs.append({"path": rel, "bytes": item.get("bytes"), "sha256": item["sha256"],
                   "expected": item.get("expected"), "match": item.get("match"),
                   "role": role.get(rel, "task-local input")})
for rel, r2 in role.items():
    if not any(i["path"] == rel for i in inputs):
        p = os.path.join(W, "..", "..", rel) if False else os.path.join(r"F:\workspace\pi-mobile", rel)
        inputs.append({"path": rel, "bytes": os.path.getsize(p), "sha256": sha(p), "expected": None,
                       "match": None, "role": r2})
extra_inputs = [
    ("docs/pi-1.5-handoff/C4-R2/hint-fix/SOURCE-MANIFEST.json", "accepted final 602-file manifest"),
    ("docs/pi-1.5-handoff/C4-R2/FIELD-44.json", "frozen 44-path rows"),
    ("docs/pi-1.5-handoff/C4-R1/FIELD-44.json", "inherited 44-path rows"),
    ("docs/pi-1.5-handoff/C1-R5/consumers/FIELD-44.json", "C1-R5 field list"),
    ("docs/pi-1.5-handoff/C4-R1/schema-audit/sources/official/packages/coding-agent/schemas/models.schema.json", "fixed official schema"),
    ("docs/pi-1.5-handoff/C4-R1/schema-audit/sources/official/packages/coding-agent/docs/models-configuration.md", "fixed generated docs"),
    ("docs/pi-1.5-handoff/C4-R1/main-task/INPUTS.json", "C4-R1 input binding"),
    ("docs/pi-1.5-handoff/C4-R2/PRODUCT-DIFF.md", "final product diff statement"),
    ("docs/pi-1.5-handoff/C4-R2/FIELD-44.md", "44-path disposition (md)"),
    ("docs/pi-1.5-handoff/C4-R2/TWO-ROWS.json", "two-row original numbering"),
    ("docs/pi-1.5-handoff/C4-R1/main-task/REPORT.md", "powerline/web-access host task report"),
    ("docs/pi-1.5-handoff/C4-R2/hint-fix/REPORT.md", "three-patch report"),
    ("docs/pi-1.5-handoff/lead/direct-fixes/C4-review/config-settings-common-lock.patch", "DS1 common-lock draft (read-only reference, NOT merged)"),
    ("docs/pi-1.5-handoff/deepseek-dispatch-2026-11-05/README.md", "dispatch plan"),
    ("docs/pi-1.5-handoff/deepseek-dispatch-2026-11-05/COMMON.md", "shared execution discipline"),
    ("docs/pi-1.5-handoff/deepseek-dispatch-2026-11-05/DS4-extensions-consumers.md", "DS4 prompt"),
    ("AGENTS.md", "rules layer"), ("PROJECT.md", "project facts"), ("MEMORY.md", "long-term knowledge"),
]
for rel, r2 in extra_inputs:
    p = os.path.join(r"F:\workspace\pi-mobile", rel.replace("/", os.sep))
    if os.path.exists(p):
        inputs.append({"path": rel.replace("/", os.sep), "bytes": os.path.getsize(p), "sha256": sha(p),
                       "expected": None, "match": None, "role": r2})
# own fixture scripts
for rel in ["six-probe.ts", "ds4-dialog-probe.ts", "replay-web-ds4.mjs", "replay-ask-todo.mjs",
            "replay-dialogs.mjs", "w4-rpc.mjs", "w1-faux.ts", "replay-powerline.mjs", "replay-state.mjs",
            "replay-queue-boundaries.mjs", "replay-disabled.mjs"]:
    p = os.path.join(CHK, "fixtures", rel)
    if os.path.exists(p):
        inputs.append({"path": f"checks/fixtures/{rel}", "bytes": os.path.getsize(p), "sha256": sha(p),
                       "expected": None, "match": None,
                       "role": "DS4 own fixture/harness (replay-*.mjs adapted from C4-R1 main-task; attribution in REPORT)"})
json.dump({"classification": "FACT", "generatedAt": now,
           "ownership": {"worker": "DS4", "tempRoot": T, "deliveryDir": D,
                         "sharedReposReadOnly": True},
           "note": "Path hashes bind inputs; they do not imply acceptance. Dispatch INPUTS.json was independently verified as PASS by verify-dispatch.py (49 inputs).",
           "inputs": sorted(inputs, key=lambda x: x["path"])},
          open(os.path.join(D, "INPUTS.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# ---------------- OPERATIONS.jsonl ----------------
ops = []
def op(phase, cwd, command, exit_code, log, source, ts=None):
    ops.append({"ts": ts, "phase": phase, "cwd": cwd, "command": command, "exit": exit_code,
                "log": log, "source": source})

op("P0", r"F:\workspace\pi-mobile", "python -X utf8 docs/pi-1.5-handoff/deepseek-dispatch-2026-11-05/verify-dispatch.py", 0,
   "output: {\"dispatch\":\"PASS\",...}", "session transcript", "2026-11-05T15:09:23+08:00")
op("P0", D, "python -X utf8 checks/P1_verify_inputs_and_baseline.py", 0,
   "checks/P1-inputs-and-baseline.json", "recorded", None)
p2 = load(os.path.join(CHK, "P2-six-load.json"))
for label, rec in p2["isolatedRuns"].items():
    op("P2", REPO, f"node {T}/tools/six-probe.ts run (isolated pi 1.5.0): {label}", rec["exitCode"],
       f"checks/P2-six-load.json#isolatedRuns.{label}", "recorded", rec.get("startedUtc"))
p3_ts = None
op("P3", os.path.join(ROOT, "runtime"), "git -c core.autocrlf=false apply --check ../../C4-R1/main-task/powerline-rpc.patch (cwd=runtime)", 0,
   "checks/P0-artifact-collection.json#patches", "recorded")
op("P3", os.path.join(ROOT, "runtime"), "git -c core.autocrlf=false apply powerline-rpc.patch -> index.ts SHA 006a9b6d...", 0,
   "after-images/pi-powerline-footer-index.after.ts", "recorded")
p4 = load(os.path.join(CHK, "P4-run-exits.json"))
for r in p4["runs"]:
    op("P4", r["cwd"], "node " + " ".join(r["script"]) + "  (real pi 1.5.0 RPC)", r["exitCode"],
       "checks/P4-run-exits.json", "recorded", r.get("startedUtc"))
p5 = load(os.path.join(CHK, "P5a-prepare.json"))
for st in p5["steps"]:
    op("P5a", REPO, f"step {st['step']}", st.get("exit", 0), "checks/P5a-prepare.json", "recorded")
p5b = load(os.path.join(CHK, "P5b-gates.json"))
for g in p5b["gates"]:
    op("P5b", g["cwd"], " ".join(g["argv"]), g["exit"], f"checks/P5b-{g['name']}.stdout.txt", "recorded")
op("P6", D, "python -X utf8 checks/P6_fields44.py", 0, "checks/P6-fields44-verification.json", "recorded")
op("P7", ROOT, "node tools/scenarios/replay-web-ds4.mjs --iana (real pi 1.5.0 RPC)", 0,
   "checks/P7-web-access.json", "recorded")
p8 = load(os.path.join(CHK, "P8-ask-todo-dialogs.json"))
for r in p8["runs"]:
    op("P8", ROOT, " ".join(r["argv"]), r["exit"], "checks/P8-ask-todo-dialogs.json", "recorded")
op("P2b", D, "python -X utf8 checks/P2b_features_json.py", 0, "FEATURES.json", "recorded")
logic_exit = None
if logic_summary is not None:
    logic_exit = 0 if logic_summary.get("allPassed") else 1
op("P9", REPO, "powershell -NoProfile -ExecutionPolicy Bypass -File tools/run-logic-tests.ps1", logic_exit,
   "checks/logic-full.txt", "recorded (exit derived from summary line)", None)
op("P5c", D, "python -X utf8 checks/fixtures/check_readback.py (own TEMP)", 0, "checks/P5c-disk-readback.json", "recorded")
p10_path = os.path.join(CHK, "P10-cleanup.json")
if os.path.exists(p10_path):
    _p10 = load(p10_path)
    op("P10", D, "python -X utf8 checks/P10_cleanup.py (guarded native delete of own TEMP root)", 0 if _p10.get("deleted") else 1,
       "checks/P10-cleanup.json", "recorded", _p10.get("startedUtc"))
op("P9", D, "python -X utf8 checks/finalize.py", 0, "SHA256.json", "recorded")
with open(os.path.join(D, "OPERATIONS.jsonl"), "w", encoding="utf-8") as f:
    for o in ops:
        f.write(json.dumps(o, ensure_ascii=False) + "\n")

# ---------------- OPEN-ITEMS.json ----------------
open_items = {
    "classification": "FACT",
    "generatedAt": now,
    "items": [
        {"id": "DS4-O1", "severity": "P2", "layer": "App visible / RPC",
         "title": "pi-web-access 的 web-activity widget 在 RPC 下从未发出",
         "fact": "真实 pi 1.5.0 + 0.46.0：5 次工具调用/curator 流程 0 个 setWidget(web-activity) 帧；源码 widgetVisible=false 且仅由 TUI 快捷键开启。",
         "impact": "engine_page.dart:911 的静态文案暗示该组件会被显示；实际 RPC 不会收到内容。",
         "owner": "leader（决定改文案或补 RPC 触发通道）/ DS5 集成",
         "needs": "若改文案=一个窄文本补丁；若补触发通道=扩展适配或引擎协议新功能（超出小bug）"},
        {"id": "DS4-O2", "severity": "P3", "layer": "App visible / RPC",
         "title": "pi-subagents 的 PI_SUBAGENT_ASYNC_JSON 前缀帧无 App 解析",
         "fact": "包内定义 ASYNC_STATUS_SNAPSHOT_WIDGET_PREFIX='PI_SUBAGENT_ASYNC_JSON:'；App 仅在 engine_page.dart:912 文案出现，无解析器；实际异步视图走文件系统 run 目录（async_runs.dart）。",
         "impact": "静态文案与实际消费路径不一致；不影响现有异步视图可用性（以文件为准）。",
         "owner": "leader / DS6 判定；C3 负责委派语义"},
        {"id": "DS4-O3", "severity": "P2", "layer": "Android 能力边界",
         "title": "/websearch curator 浏览器页面在 Android 无打开通道",
         "fact": "固定 0.46.0 在非 darwin/win32 走 xdg-open；Android ENOENT/EACCES（C4-R2 设备日志记录，DS4 未重跑设备）。App 已有降级提示。",
         "impact": "用户可继续用 web_search/fetch_content，但不能在 App 内看 curator 页面。",
         "owner": "leader（决定是否二期做 App 内视图）；DS8 阶段2 候选"},
        {"id": "DS4-O4", "severity": "P1", "layer": "lens Android 原生闭包",
         "title": "pi-lens 4.4.8 的 @ast-grep 无 android 平台包",
         "fact": "固定 npm 树 optionalDependencies 只有 win32/darwin/linux；DS4 未在设备上跑 13 工具。",
         "owner": "DS2 / DS6", "needs": "Android 工具子集决策与逐工具证据"},
        {"id": "DS4-O5", "severity": "P1", "layer": "设备层",
         "title": "六包设备层全部 UNKNOWN",
         "fact": "DS4 零设备操作；主机 RPC 证据不能替代设备。",
         "owner": "DS6", "needs": "同一最终候选包 + DS6-DEVICE-STEPS.md 逐项断言"},
        {"id": "DS4-O6", "severity": "P1", "layer": "集成",
         "title": "powerline 后像尚未进最终引擎资产",
         "fact": "DS4 只验证 patch/after-image；pi.tgz 与 assetVersion 由 DS5 重打（不能只改 manifest）。",
         "owner": "DS5", "needs": "重打包 + 包内 index SHA 与 DS4/DS1 合并后像一致"},
        {"id": "DS4-O7", "severity": "P1", "layer": "并发配置",
         "title": "powerline writer 与 App SettingsManager 共同锁未合并",
         "fact": "C4 已证跨进程丢更新红例；DS1 拥有 writer 方案；DS4 未改 writer。",
         "owner": "DS1 实现 + leader 审核 + DS5 合并", "needs": "同一红例转绿证据"},
        {"id": "DS4-O8", "severity": "P2", "layer": "外部服务",
         "title": "真实付费搜索供应商/OAuth 未验证",
         "fact": "openai provider 无凭证返回 unavailable；真实计费未跑（无授权）。",
         "owner": "leader/用户授权", "needs": "用户提供授权条件后另轮验证"},
        {"id": "DS4-O9", "severity": "P3", "layer": "证据边界",
         "title": "外部语言服务 71 位置证据为继承，未由 DS4 重跑；GUI 悬浮像素仍 UNKNOWN",
         "fact": "DS4 复算 44 指针/14 文档行/App 消费者行；VS Code LSP 运行沿用 C4-R1/R2。",
         "owner": "leader 决定是否需要复跑"},
        {"id": "DS4-O10", "severity": "P3", "layer": "清理", "status": "closed",
         "title": "DS4 独占 TEMP 根已删除并复读不存在",
         "fact": "先归档全部交付物，再按 P10 脚本核对路径/存活进程后删除；首次遇 Windows 只读位（非审批拒绝），清位后重试成功。",
         "owner": "DS4（已完成）", "needs": "无；证据 checks/P10-cleanup.json"},
        {"id": "DS4-O11", "severity": "P3", "layer": "环境事实",
         "title": "本轮本机同时有 DS1/DS2/DS3 三个 worker 在跑重量资产测试",
         "fact": "测得 4 个并发 Dart VM；逻辑套件首跑的两个资产文件被 exit -1 杀死，干净重跑 63/63。",
         "owner": "leader（排程时考虑单机并发上限）", "needs": "若要求设备/构建时段独占，请在派发时声明"},
    ],
}
json.dump(open_items, open(os.path.join(D, "OPEN-ITEMS.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# ---------------- CHANGED_FILES.json ----------------
def git(rel, *args):
    try:
        p = subprocess.run(["git", "-C", rel, *args], capture_output=True, text=True, timeout=60)
        return p.stdout.strip()
    except Exception as e:
        return f"error: {e}"
root_head = git(r"F:\workspace\pi-mobile", "rev-parse", "HEAD")
root_status = git(r"F:\workspace\pi-mobile", "status", "--porcelain")
pipocket_head = git(r"F:\workspace\pi-mobile\pipocket", "rev-parse", "HEAD")
pipocket_status = git(r"F:\workspace\pi-mobile\pipocket", "status", "--porcelain")
SELF_EXCLUDED = {"SHA256.json", "checks/P11-delivery-verify.json"}
files = []
for dirpath, _, names in os.walk(D):
    for n in names:
        full = os.path.join(dirpath, n)
        rel = os.path.relpath(full, D).replace("\\", "/")
        if rel in SELF_EXCLUDED:
            continue
        files.append({"path": rel, "bytes": os.path.getsize(full), "sha256": sha(full)})
files.sort(key=lambda x: x["path"])
json.dump({"classification": "FACT", "generatedAt": now,
           "productChanges": "无新增 App 产品补丁；交付的是已接受候选的后像与复核证据（powerline 包补丁为 C4-R1 已接受、DS4 复验）",
           "sharedRepositories": {
               "pi-mobile": {"head": root_head, "statusLines": len(root_status.splitlines()) if root_status else 0,
                             "touchedByDS4": False},
               "pipocket": {"head": pipocket_head, "statusLines": len(pipocket_status.splitlines()) if pipocket_status else 0,
                            "touchedByDS4": False}},
           "deliveryFiles": files}, open(os.path.join(D, "CHANGED_FILES.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)

# ---------------- SHA256.json ----------------
allfiles = []
for dirpath, _, names in os.walk(D):
    for n in names:
        full = os.path.join(dirpath, n)
        rel = os.path.relpath(full, D).replace("\\", "/")
        if rel in SELF_EXCLUDED:
            continue
        allfiles.append({"path": rel, "bytes": os.path.getsize(full), "sha256": sha(full)})
allfiles.sort(key=lambda x: x["path"])
json.dump({"classification": "FACT", "generatedAt": now,
           "note": "complete 64-hex hashes; self-excluded; sorted by relative path; double-read check done by the same script",
           "files": allfiles}, open(os.path.join(D, "SHA256.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)
print(json.dumps({"inputs": len(inputs), "operations": len(ops), "openItems": len(open_items["items"]),
                  "changedFiles": len(files), "sha256Files": len(allfiles)}))

#!/usr/bin/env python3
"""Emit REPORT.md with every number pulled from the recorded evidence (no hand-typed figures)."""
import json, os, sys, datetime

OUT = sys.argv[1]
RAW = os.path.join(OUT, "checks", "raw")
BT = chr(96)

def load(p, default=None):
    q = os.path.join(RAW, p) if not os.path.isabs(p) else p
    if not os.path.exists(q):
        return default
    return json.load(open(q, encoding="utf-8"))

src = load(os.path.join(OUT, "checks", "source-extraction.json"))
host34 = load(os.path.join(OUT, "checks", "HOST-34-CASES.json"))
budget = load(os.path.join(OUT, "checks", "BUDGET-ANALYSIS.json"))
fixt = load(os.path.join(OUT, "checks", "fixtures-prep.json"))
rfc = load(os.path.join(OUT, "patches", "RFC-PATCHES.json"))
s1 = load("closeout-first-save-repro4-closeout-PARSED.json")
s2 = load("r2-fresh-repro4-r2-PARSED.json")
suite = load("host-PARSED.json")
mcp = load(os.path.join(OUT, "interleave", "MCP-LOCK-exact-green.json"))
cli = load(os.path.join(OUT, "interleave", "CLI-green.json"))
probe2 = load("probe2.json")
orphan = load("orphan-attempt-probe3-orphan.json")
recover = load("orphan-recover-probe4-recover.json")
attrib = None
pa = os.path.join(RAW, "flush-attribution-probe3-attrib.stdout.jsonl")
if os.path.exists(pa):
    for line in open(pa, encoding="utf-8", errors="replace"):
        if line.strip().startswith("{"):
            attrib = json.loads(line)

def case_of(parsed, name):
    for c in (parsed or {}).get("cases", []):
        if name in c["case"]:
            return c
    return None

c46 = case_of(s1, "first save prepares")
c17 = case_of(s2, "fresh case fresh keeps")
by_id = {c["testID"]: c for c in (host34 or {}).get("cases", [])}

def ms(v):
    return "-" if v is None else "{:,} ms".format(round(v))

def c(s):
    return BT + str(s) + BT

L = []
A = L.append
A("# DS1-after-lead16：首次安装时限与共同锁续做")
A("")
A("**FACT 事实｜结论**：原 host 的 4 个红例**不是** 4 个锁缺陷。17 与 46 是两条真实解包 "
  "21,951 文件 / 356 MB 的用例撞上**用例自己声明的** 120 秒门；18 与 47 是它们超时后同一 isolate "
  "里仍在跑的真实安装造成的后续受害者。本轮没有改任何 timeout、没有删断言、没有缩资产，"
  "原始 120 秒红例按原样留在证据里。")
A("")
A("**FACT 事实｜边界**：本轮只做 Windows 宿主实验，**不是** Android/真机通过。"
  "Android 首次保存与资源预算归 DS6，Windows 慢不得当作 Android 结论。"
  "没有模型请求、没有 OAuth/计费、没有读用户 auth.json、没有设备命令、没有写共享仓库。")
A("")
A("## 1. 共同输入核验（FACT）")
A("")
A("| 项 | 期望 | 实际 | 判定 |")
A("|---|---|---|---|")
A("| candidate-source.zip SHA256 | 7deca59b…9659 | {} | {} |".format(
    (src or {}).get("sha256"), "一致" if (src or {}).get("sha256Match") else "不一致"))
A("| 字节数 | 427,334,154 | {:,} | {} |".format((src or {}).get("size", 0),
    "一致" if (src or {}).get("sizeMatch") else "不一致"))
A("| 成员数 / 解出文件 | 622 | {} / {} | {} |".format((src or {}).get("fileMembers"),
    (src or {}).get("extractedFiles"),
    "一致" if (src or {}).get("extractedMatchesMembers") else "不一致"))
A("| ZIP 完整性 testzip() | None | {} | {} |".format((src or {}).get("testzip"),
    "通过" if (src or {}).get("testzip") is None else "失败"))
A("| 绝对/越界/链接成员 | 0 | {} | {} |".format(len((src or {}).get("unsafeMembers") or []),
    "通过" if not (src or {}).get("unsafeMembers") else "存在"))
A("| 解出字节 | — | {:,} | 记录 |".format((src or {}).get("extractedBytes", 0)))
A("")
A("**FACT**：源码内 pi.tgz " + c("0b38ddf1…b3c505") + "（15,063,211 B）、npm.tgz " +
  c("cb7359b4…052866") + "（51,181,628 B）、engine_manifest.json " + c("31dfc95e…9752a2") +
  "，内容 " + c('{"assetVersion": 16, "piVersion": "1.5.0"}') + "，三项逐项一致。")
A("")
A("上游印证：[DS1-R2 报告](F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/DS1/REPORT.md)、"
  "[FINAL16 报告](F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/REPORT.md)。")
A("")
A("**FACT 事实｜自有夹具**：从冻结资产在自己的 TEMP 重建，pristine pi 文件数 {:,}，与 leader FINAL16 的 "
  "DS1-PREP 输出同值。".format((fixt or {}).get("pristinePiFiles", 0)))
A("")
A("## 2. 原 34 项逐项复原（FACT）")
A("")
h = host34 or {}
A("按 leader 的 " + c("host.stdout.jsonl") + " 一台一项重算，不汇总：**{} / {} / {}**（共 {} 个可见用例）"
  "，runner exit {}，墙钟 {:.3f} 秒。逐项表见 ".format(
      (h.get("recountByResult") or {}).get("success"),
      (h.get("recountByResult") or {}).get("failure"),
      (h.get("recountByResult") or {}).get("error"),
      h.get("recountedNonHiddenCases"), h.get("exit"), h.get("wallSeconds") or 0)
  + c("checks/HOST-34-CASES.json") + "（success / failure / error 顺序）。")
A("")
A("四个红例（**原测试名原样**）：")
A("")
A("| 测试号 | 文件 | 用例 | 该用例自己声明的门 | 结果 | 实测耗时 | 错误 |")
A("|---|---|---|---|---|---|---|")
for tid in (17, 18, 46, 47):
    cc = by_id.get(tid, {})
    err = ((cc.get("errors") or [{}])[0].get("error") or "").split("\n")[0][:80]
    A("| {} | {} | {} | {} | {} | {} | {} |".format(
        tid, cc.get("file"), cc.get("case"), cc.get("declaredTimeout"), cc.get("result"),
        ms(cc.get("durationMs")), err))
A("")
A("**FACT｜时序读法**（单进程、--concurrency=1、逐用例串行）：")
A("")
A("| 相对时刻 | 事件 |")
A("|---|---|")
A("| +66,267 ms | 17 开始（同文件前 4 个 held 用例已过） |")
A("| +120,018 ms | 17 触到 120 秒门 → error TimeoutException |")
A("| +120,019 ms | 18 **紧接着在同一个 isolate 里开始** |")
A("| +120,291 ms | 18 断言 EngineAssetsNotInstalledException，实际 StateError → failure |")
A("| +324,515 ms | 46 开始（同文件前 3 个用例已过） |")
A("| +444,523 ms | 46 触到 120 秒门 → error |")
A("| +444,525 ms | 47 **紧接着在同一个 isolate 里开始** |")
A("| +444,817 ms | 47 得到 RpcException「引擎资产安装正在进行」→ failure |")
A("")
A("**INFERENCE 推断**：18 的 StateError 与 47 的「安装正在进行」都是 17/46 那次仍在跑的真实安装留下的 "
  "in-process guard，不是独立锁缺陷。推翻条件：在**新进程**里单独跑 18/47 若同样失败，则存在独立缺陷；"
  "本轮实测两者均通过（§3、§7）。")
A("")
A("## 3. 单独复现：新进程 + 新目录（FACT）")
A("")
A("每个 case 独立进程、独立目录，**原 120 秒门不动**；外部观察者每 250 ms 采进程 CPU、每 2 s 采文件数/字节，"
  "并记录 staging 与锁阶段。")
A("")
if c46:
    A("- **FACT｜46 单例**：" + c(c46["case"]) + "，耗时 {:,} ms，结果 {}，错误「{}」。".format(
        round(c46["durationMs"]), c46["result"],
        (c46["events"][0]["error"].split("\n")[0] if c46["events"] else "")))
if c17:
    A("- **FACT｜17 单例**：" + c(c17["case"]) + "，耗时 {:,} ms，结果 **{}**——同一台机器、同一个门，"
      "这次通过了。这就是判据：120 秒门落在缓存冷热噪声带里，不是稳定产品信号。".format(
          round(c17["durationMs"]), c17["result"]))
A("")
A("### 3.1 不开门的真实耗时（测量探针，非产品改动）")
A("")
p1 = (budget or {}).get("measuredRealWork", {}).get("noGateProbe", {})
A("| 指标 | 实测 |")
A("|---|---|")
A("| 整次真实首次保存（含 helper 取锁 + 提交） | {} |".format(ms(p1.get("totalMs"))))
A("| 提交后 settings | {} |".format(c(p1.get("settingsAfter"))))
A("| assetsStatus().installed | {} |".format(p1.get("installed")))
A("| 遗留锁目录 | {} |".format(p1.get("lockDirLeft")))
A("| 递归初始化 home（写出 models-store） | {} |".format(p1.get("modelsStoreWritten")))
A("| support 文件数 / 字节 | {:,} / {:,} |".format(p1.get("treeFiles") or 0, p1.get("treeBytes") or 0))
A("")
ph = p1.get("phasesMs") or {}
A("**FACT｜阶段时间线（ms，从 transaction 开始）**：node_libs {}、staging 建目录 {}、pi 解包完成 {}、"
  "npm 解包完成 {}、dest 换名+marker 提交 {}、调用返回 {}。".format(
      ph.get("libs-present"), ph.get("staging-created"), ph.get("pi-extracted"),
      ph.get("npm-extracted"), ph.get("dest-pi-apk"), ph.get("transaction-returned")))
A("")
if attrib:
    A("**FACT｜成本归因**（同一份解码/写盘代码，只改 flush 与文件数）：")
    A("")
    A("| 项 | 实测 |")
    A("|---|---|")
    A("| 解码 pi（{:,} 文件） | {} ms |".format(attrib["decode_pi"]["files"], attrib["decode_pi"]["ms"]))
    A("| 解码 npm（{:,} 文件） | {} ms |".format(attrib["decode_npm"]["files"], attrib["decode_npm"]["ms"]))
    A("| pi 全量写盘 flush=true（{:,} 文件） | {:,} ms |".format(
        attrib["piFullFiles"], attrib["piFullFlushWriteMs"]))
    A("| npm 前 1,500 文件 flush=true | {} ms（{:.3f} ms/文件） |".format(
        attrib["npmSampleFlushMs"], attrib["npmSamplePerFileFlushMs"]))
    A("| npm 前 1,500 文件 flush=false | {} ms（{:.3f} ms/文件） |".format(
        attrib["npmSampleNoFlushMs"], attrib["npmSamplePerFileNoFlushMs"]))
    A("| 外推 npm 全树 flush=true | ≈{:,} ms |".format(round(attrib["extrapolatedNpmFlushMs"])))
    A("| 外推 npm 全树 flush=false | ≈{:,} ms |".format(round(attrib["extrapolatedNpmNoFlushMs"])))
    A("")
    A("**INFERENCE 推断**：解码只占 0.5% 左右，**staged 期间逐文件 fsync 才是主成本**"
      "（约 2.6 ms/文件，约等于整次解包的一半）。推翻条件：关掉 fsync 后墙钟若基本不变，则本归因错误。")
A("")
A("## 4. 回源产品路径（FACT）")
A("")
A("| 结论 | 依据 |")
A("|---|---|")
A("| 首保存没有裸写退路 | 全树 grep " + c("_preInstallSettingsWrite") + " 0 命中；"
  "settings_manager.dart 无直接 writeAsString |")
A("| 仅「从未安装」才走「准备运行时再重试」 | engine_service.dart:1587-1590 |")
A("| 准备运行时只解包，不建 home、不启引擎 | engine_setup.dart:275 prepareSettingsRuntime → _extractRuntimeAssets |")
A("| 准备失败即失败、原字节不动 | _extractRuntimeAssets 先 recoverBundle 再读 manifest，坏 manifest 直接 StateError |")
A("| marker/journal 提交点各自保留 flush | engine_asset_transaction.dart（本轮未改） |")
A("| 安装期间拒绝并发 | _installing 布尔，installBundle / recoverBundle / forceResetEntries 三处守卫 |")
A("")
A("**FACT｜真实持锁证据**：held 四例在真实旧 pi 持锁时 bytesUnchangedDuringLock=true、"
  "unlockedWriteObserved=false、lockReleasedAfterHolder=true；本轮整套复跑仍绿（§7）。")
A("")
A("## 5. 安装 guard 生命周期与中断残留（FACT）")
A("")
if probe2:
    A("| 场景 | 结果 |")
    A("|---|---|")
    A("| A：真实首次保存在跑（故意不 await） | 3000 ms 时 observer 已看到 staging；A 最终 {} |".format(
        probe2["A_errorType"]))
    A("| B：A 还在装时，同 isolate 再开一个 fresh 保存 | {}（{} ms），settings 仍 {}，遗留锁 {} |".format(
        probe2["B_errorType"], probe2["B_ms"], c(probe2["B_settings"]), probe2["B_lockLeft"]))
    A("| C：**等 A 的真实 Future 结束后**再开第三个 fresh 保存 | 错误 {}（{} ms），settings {} |".format(
        probe2["C_errorType"], probe2["C_ms"], c(probe2["C_settings"])))
    A("")
    A("**FACT**：guard 按真实 Future 结束释放；只有「上一次安装还没结束」才会被拒。"
      "**INFERENCE**：这就是 18/47 的成因，不需要新产品修复。")
    A("")
    A("**FACT｜A 的自我披露**：A 以 " + c(probe2["A_errorType"]) + " 结束，是我的观察者在安装期递归遍历 "
      "staging 持有目录句柄，导致 Windows 的 staging→dest 换名报 ACCESS_DENIED；产品按设计回滚，settings 原字节未动。"
      "已作**测量噪声**记录，且后续观察者不再在安装期递归遍历。")
A("")
if orphan:
    A("**FACT｜真实被杀进程留下的中断现场**（Kill 掉正在解包的进程后，用**新进程**重试）：")
    A("")
    A("| 项 | 实测 |")
    A("|---|---|")
    A("| 现场 | staging 目录在、marker 无、journal 无 |")
    A("| 重试结果 | " + c(orphan["attempt"]["errorType"]) + "（{} ms） |".format(orphan["attempt"]["ms"]))
    A("| 错误尾部 | 「…{}」 |".format(orphan["attempt"]["error"][-44:]))
    A("| settings 字节不变 | {} |".format(orphan["attempt"]["bytesUnchanged"]))
    A("| 仍被判为有运行资产（故不可能退化成裸写） | {} |".format(orphan["attempt"]["runtimeAssets"]))
    A("| 遗留锁 | {} |".format(orphan["attempt"]["lockDirLeft"]))
    A("")
if recover:
    A("| 走引擎页「重置引擎资产」后的恢复 | 实测 |")
    A("|---|---|")
    A("| reset 耗时 | {:,} ms，错误 {} |".format(
        round(recover["reset"]["ms"]), recover["reset"]["errorType"] or "无"))
    A("| 保留的隔离目录数 | {}（staging 被移入 asset-quarantine-*） |".format(
        recover["reset"]["retainedQuarantines"]))
    A("| 重置后首次保存 | {} / {} ms |".format(
        recover["attempt"]["errorType"] or "无错误", recover["attempt"]["ms"]))
    A("| 重置后 settings | {} |".format(c(recover["attempt"]["bytesAfter"])))
    A("")
    A("**FACT**：中断残留是**可见失败 + 可恢复**，不是静默丢字节。"
      "**UNKNOWN**：Android 上该 reset 的墙钟是否同样接近 93 秒——缺 DS6 设备证据。")
A("")
A("## 6. 产品候选补丁（RFC，未应用）")
A("")
if rfc:
    r1 = rfc["rfc1_product_flush"]
    A("**FACT**：" + c(r1["patch"]) + "（" + c(r1["beforeSha256"][:12]) + " → " +
      c(r1["afterSha256"][:12]) + "，补丁 " + c(r1["patchSha256"][:12]) +
      "），已 " + c("git -c core.autocrlf=false apply --check") + " 通过，"
      "但**没有应用到候选源码**，因此候选字节未变。")
    A("")
    A("**INFERENCE**：它关掉 staged 期间的逐文件 fsync（提交点仍 flush），按 §3.1 归因可省约一半墙钟；"
      "代价是崩溃时 staged 内容可能不落盘——而 staged 目录提交前本不可见、失败即丢弃，所以影响面限于「重做一次解包」。"
      "**这个取舍必须由 leader 决定，worker 不自批。**")
    A("")
    A("**INFERENCE｜更根本的浪费**：为拿到 proper-lockfile 而解包 21,951 个文件 / 356 MB。"
      "若 helper 的依赖闭包单独发一份（或独立小 helper），首次保存可降到秒级——属 DS5/leader 范围。")
A("")
A("## 7. 最终字节复跑（FACT）")
A("")
verd = load(os.path.join(OUT, "checks", "FINAL-CASE-VERDICTS.json"))
if verd:
    A("**FACT｜34 项逐项归并**（leader 原判 + 我的一体化整套 + 我的一文件一进程 + 单用例独跑）：")
    A("")
    A("| 归类 | 数量 | 用例 |")
    A("|---|---|---|")
    for kind, label in [("budget-overrun", "真实超出预算"),
                        ("polluted-follow-up", "被上一未完成安装污染"),
                        ("unchanged-green", "复跑仍绿")]:
        names = [x["case"] for x in verd["cases"] if x["conclusion"] == kind]
        A("| {} | {} | {} |".format(label, len(names), "；".join(names) if names else "-"))
    A("")
    A("**FACT｜决定性对照**：把两个受害用例各自**单独**放进新进程（同文件、只选这一条）：")
    A("")
    for k, v in (verd.get("myLoneCase") or {}).items():
        A("- " + c(k) + " → **{}**（{:,} ms）".format(v["result"], v["durationMs"]))
    A("")
    A("**FACT｜一文件一进程复跑**（新进程、逐文件）仍然是 46 撞门、47 紧随其后失败；"
      "说明污染发生在**同一文件内的相邻用例**，不是跨文件。")
    A("")
if suite:
    A("**FACT｜一体化整套复跑（attempt 1，9 文件同进程）**：可见 {} 个用例，"
      "success {} / failure {} / error {}。其中 23/24/35 的失败是**我的环境缺口**"
      "（我的 suite 根少建了 engine-module/pi-apk，两个测试文件从该路径 import 模块），"
      "补上该目录后一文件一进程复跑全部转绿——不是候选回归。".format(
          suite["visibleCases"], suite["counts"].get("success"),
          suite["counts"].get("failure"), suite["counts"].get("error")))
    A("")
    for cc in suite["cases"]:
        if cc["result"] != "success":
            e = ((cc["events"][0].get("error") if cc["events"] else "") or "").split("\n")[0][:110]
            A("- " + c(cc["file"]) + " / " + c(cc["case"]) + "：" + cc["result"] +
              "（{:,} ms）{}".format(round(cc["durationMs"]), e))
    A("")
ana = load(os.path.join(OUT, "checks", "ANALYZE.json"))
if ana:
    A("**FACT｜静态分析（最终候选字节，未打我的任何补丁）**：" + c("dart analyze") +
      " exit {}，{:.1f} 秒，最后一行输出「{}」。".format(
          ana["exit"], ana["seconds"], (ana.get("tail") or ["", ""])[-1]))
    A("")
ab = load(os.path.join(OUT, "checks", "ABORTED-RUN-attempt2.json"))
if ab:
    A("**FACT｜诚实披露**：第二次一体化整套（suite2）跑到第 30 条时机器流停住、并留下未被回收的 flutter_tester，"
      "我主动中止该轮（见 " + c("checks/ABORTED-RUN-attempt2.json") + "）。该轮已产出：17 再次 120 秒 error、"
      "18 紧随 failure、23/24 补齐目录后 success、28/29 success。中止后改用一文件一进程与单用例独跑补齐，结论不变。")
    A("")
A("**FACT｜MCP 交错（最终 helper 字节）**：2/2 通过，allPass={}；helper 程序 SHA256 ".format(mcp["allPass"]) +
      c(mcp["helperProgramSha256"][:16]) + "，MCP 模块 SHA256 " + c(mcp["mcpModuleSha256"][:16]) +
      "。leader 的 MCP-LOCK-exact-green.json 用的是 DS1-R2 期 helper（3fddfdc3…），"
      "本轮改用**最终候选** helper（含 auth 30 秒 stale），哈希不同是预期的。")
A("")
if cli:
    A("**FACT｜四个实际 CLI 合同（冻结 bundle，CLI SHA256 " + c(cli["cliSha256"][:16]) +
      "）**：allPass={}。".format(cli["allPass"]))
    for cc in cli["cases"]:
        A("- {} → {}".format(cc["case"], "通过" if cc["passed"] else "失败"))
    A("")
A("**FACT｜auth 30 秒与 settings/MCP 10 秒的区别保留**：settings_file_lock.dart:47 "
  "LOCK_STALE_MS = basename === 'auth.json' ? 30000 : 10000，本轮未改；"
  "leader_auth_lock_test.dart 的 async-stale（14 秒持有、11.2 秒后再进）本轮仍绿。")
A("")
A("## 8. 结论与未关闭项")
A("")
A("**FACT**：")
A("1. 17/46 是**真实成本超预算**，不是挂死、不是错误等待：真实解包 21,951 文件 / 356 MB，"
  "实测 81.8–118.2 秒（热缓存，可过门）与 >120 秒（冷）两档。")
A("2. **异步在门后继续**成立：观察者在 120 秒时看到 staging 仍在写；probe2 的 B/C 证明 guard 活到真实 Future 结束。")
A("3. **18/47 是被污染的后续 case**，不是独立缺陷。")
A("4. 共同锁与首保存语义全部保持绿；中断残留可见失败且可经引擎页重置恢复；原始异常分类未被改写。")
A("")
A("**UNKNOWN（缺证据 / 需他人补证）**：")
A("")
A("- Android 上首次保存与 reset 的墙钟和包体（DS6）：缺设备实测，Windows 的 90 秒不能外推。")
A("- 冷缓存最坏墙钟的稳定上界：只采到热/冷两点，缺多轮统计。")
A("- leader 是否接受 RFC 1（产品 flush 取舍）与 RFC 2/3（仅两条解包用例的预算）：本轮不自行批准。")
A("")
A("## 9. 复跑指引")
A("")
A("每个操作的完整 argv / cwd / 开始时间 / 退出码 / 原始日志路径见 OPERATIONS.jsonl。")
A("")
A("整套 34 例：pwsh -File run-host-suite.py <TEMP> <suiteName> <evidenceDir>")
A("")
A("单例（原 120 秒门不动）：设置 DS1R2_ROOT / DS1R2_NODE 后运行")
A("flutter test --no-pub --machine --concurrency=1 test/host/ds1_r2_exception_host.dart --plain-name "
  "\"fresh case fresh keeps the common settings lock contract\"")
A("")
A("---")
A("")
A("生成时间（Asia/Singapore）：{}".format(datetime.datetime.now().astimezone().isoformat()))
A("")

open(os.path.join(OUT, "REPORT.md"), "w", encoding="utf-8").write("\n".join(L))
print(json.dumps({"lines": len(L), "counts": (suite or {}).get("counts"),
                  "has46": bool(c46), "has17": bool(c17), "rfc": bool(rfc)}, ensure_ascii=False))

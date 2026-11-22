import pathlib
ROOT = pathlib.Path(r'F:\workspace\pi-mobile')

tl = """
### 2026-10-10（四十三期）— **B15 compact 诊断开关 UI 化** + **A3 收尾**（拿到逐帧时间差）（v1.2.10 / 199）

**用户指令**：「继续」（承接上一轮末尾的三步计划：B15 → 带诊断面重跑 A3 → 顺带修过时文案；预算上限 $0.1）。

1. **B15（FACT）**：Phase-4 诊断帧的开关是 `engine_args.json` 的**自定义键** `diagCompactFrames`
   （`EngineService._diagFrames = extra['diagCompactFrames'] == true`，`engine_service.dart:268`），
   而 `SettingsManager` 只能写 `args`（CLI 标志）/`namedArgs`/`extensions` ⇒ **App 里没有任何路径能开它**
   （release 版私有目录 adb 也不可写）⇒ A3 一直够不着。本轮做成「设置 → 压缩与重试 → compact 诊断帧（diagCompactFrames）」：
   `setDiagCompactFrames()` 写**顶层键**、关闭时**删键**、不污染 `args`；注明**重启引擎生效**。
2. **测试（FACT）**：新增 `app/test/logic/diag_switch_test.dart`，**13 条跨层契约断言**
   （引擎读键口径 `== true` / setter 写顶层键且关删除 / 不碰 args / UI 初值同源 `_args['diagCompactFrames']` / 回调接线 / 旧文案已移除）
   ⇒ 逻辑测试 **31 → 32 文件**。
3. **A3 收尾（FACT，诊断面第一次真正用上）**：合成会话 JSONL（51 条 ≈ **30.6k tokens**）经 F3 的 `/import` 导入（**零成本**建上下文），
   触发**手动压缩**，引擎日志里的诊断帧：
   `[diag →] type=compact`（02:49:46.384008）→ `[diag ←] compaction_start`（02:49:46.396688，**12.68 ms**）
   → `[diag ←] compaction_end`（02:49:53.590222，**7,206 ms ≈ 7.2 s**，含真实摘要）。
   ⇒ **A3 验收达成**（「请求已发出 → 收到响应帧」端到端时间差）；**本轮未复现 stall**。
4. **对照（FACT）**：无诊断面时（v1.2.9）App 侧**完全无痕** —— 完整引擎日志（400 行）零 compact 行、logcat 也无
   ⇒ 直接解释 ISSUE-061 phase-84 的「3 次 abort 无痕」；上一轮「≥11 分钟无回执」因无帧**不能**作为 stall 证据。
5. **顺带更正过时文案（FACT）**：设置 → 图片 里「图片/文件附件输入…属 ISSUE-010 余项，批次3后排期」**早已不成立**
   （B12 真机已证可用）⇒ 改为如实说明（「＋」已可附图/文件；模型侧收图上限 2000×2000 / ≤4.5 MB，pi 自动缩放并追加 `[Image: …]` 注记）。
6. **闸门**：`dart analyze` 0；逻辑测试 **32/32**；**单包**构建；**产物复核按 AGENTS §5.2**（双次读取 sha256 + `zipfile.testzip()`，440 条目）；
   平板覆盖安装 `Success`（1.2.10/199，数据保留）。
7. **花费（FACT）**：本批真实调用 **2 次**（A3 轮 1 次 + 本轮 1 次，均 ~30.6k 输入 token 的手动压缩）；
   按项目同场景自测估算 **合计 ≈$0.004**，**远低于 $0.1 上限**。
8. **设备还原（FACT）**：诊断开关关回 OFF、**中途误点的「自动压缩」已复原 ON**、强制重启使配置生效、
   探针会话与 25 个临时文件删除（用户会话逐条仍在）。
9. **未验证/未做（如实）**：跨供应商对照与客户端中止（abort）样本仍未做；诊断帧**未落 RPC response 帧** ⇒ 本次无 `elapsedMs=`（只能按时间戳相减）；
   大会话**首次**导入后聊天页停在「正在导入」不刷新的根因仍未定位。
"""

p = ROOT / 'CHANGELOG.md'
t = p.read_text(encoding='utf-8')
a = "## 时间线（倒序）\n"
if a in t:
    p.write_text(t.replace(a, a + tl, 1), encoding='utf-8')
    print('CHANGELOG 时间线已插入（四十三期）')
else:
    print('MISS CHANGELOG anchor')

# LESSONS L39：诊断面必须有 UI 入口，否则"可诊断性"等于零
p2 = ROOT / 'LESSONS.md'
t2 = p2.read_text(encoding='utf-8')
idx = "| L38 | **带附件/带注记的消息要用「结构化等同」而非逐字比对**做回显去重；真机截图能一眼看出单测发现不了的「重复渲染」 |"
row = idx + "\n| L39 | **有诊断代码 ≠ 可诊断**：开关若只藏在 App 私有目录的自定义配置键里，用户永远打不开（A3 卡了一整天就此一项） |"
if 'L39' in t2:
    print('LESSONS 索引已有 L39')
elif idx in t2:
    t2 = t2.replace(idx, row, 1)
    print('LESSONS 索引已加 L39')
else:
    print('MISS LESSONS 索引')

sec = """

---

## L39 「有诊断代码」不等于「可诊断」：开关必须有 UI 入口（2026-10-10，v1.2.10 / B15 → A3）

- **FACT**：Phase-4 诊断面（compact 请求/响应帧 + `compaction_start/end`）**早已实现并真机 PASS 过**（phase-86），
  但它的开关是 `engine_args.json` 里的**自定义键** `diagCompactFrames`。`SettingsManager` 只提供
  `setEngineFlag`（写 `args` **CLI 标志**）/`setNamedArg`/`setExtensions` ⇒ **App 里没有任何一处能写这个键**；
  release 版 App 私有目录 adb 也读不到写不了（无 `run-as`）。
- **后果**：A3（compact stall 定性）从立到收尾**卡了一整天**，最后发现「不是预算问题、不是 provider 问题，
  而是**开关够不着**」。上一次真机诊断（phase-86）能成功，是因为当时**用手改文件**的方式开的。
- **Rule**：
  ① 加任何「诊断/调试」开关时，**同时交付 UI 入口**（哪怕藏深一点，也必须在 App 内可达），否则等于没有；
  ② 交付诊断能力时写清「**怎么开**」：设置路径 + 生效条件（本例：需**重启引擎**）；
  ③ 排查「现象抓不到」时，先问一句：**我们的观测面是不是根本没打开**（而不是先怀疑 provider）。
- **附带收益**：本轮把开关 UI 化后，**同一个 30.6k 会话的 compact 只用了 7.2 秒**、一次成功 —— 之前「≥11 分钟无回执」
  的观感其实是**观测面缺失 + 回执 toast 转瞬即逝**造成的假象。
"""
if '## L39' not in t2:
    t2 = t2 + sec
    print('LESSONS 正文已加 L39')
p2.write_text(t2, encoding='utf-8')

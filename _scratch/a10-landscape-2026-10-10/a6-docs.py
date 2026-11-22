import pathlib
PK = pathlib.Path(r'F:\workspace\pi-mobile\pipocket')
ROOT = pathlib.Path(r'F:\workspace\pi-mobile')
miss = []

def rep(path, old, new):
    p = pathlib.Path(path)
    t = p.read_text(encoding='utf-8')
    if old not in t:
        miss.append((str(p.name), old[:60].replace('\n', '\\n')))
        return
    p.write_text(t.replace(old, new, 1), encoding='utf-8')

# ── INDEX ──
rep(PK / 'issues' / 'INDEX.md', '**明确不做**',
"""| ISSUE-091 | **「prompt 级失败不落引擎日志」正式立项**（「实测未达成」登记）（新建，2026-10-10，TODO A6；来源 ISSUE-073 第一部分） | 🟡 **已立项 + 取证（本次会话实测）；代码不改**（沿用用户 2026-09-29 拍板：ISSUE-034 验收口径限定为「引擎 start/exit + `[ext-ui]` 事件落盘且导出脱敏」，错误行落盘另立新项）。**FACT（三类真实样本）**：① provider 429（Kimi 余额不足 / opencode-go 月度上限）在**诊断面关闭**时，完整 400 行引擎日志**零** compact/error 行；② 同一失败在**诊断面开启**时**只**以 Phase-4 诊断帧出现（`compaction_end … errorMessage=…` / `response … error=…`）；③ App 侧 RPC 失败（引擎未运行）本就不该落盘（App 抛异常上屏）。**新边界（重要）**：诊断面 `_diagFrameTypes` **只覆盖 `compact`/`abort`** ⇒ **普通对话的 provider 失败即使开了诊断面也没有落盘路径** ⇒ 用户导出诊断包拿不到任何提示（离开页面即失）。**候选处置（未拍板）**：A 扩诊断帧类型到对话级失败（推荐先议；小、稳，需门控+脱敏）、B 引擎日志记 prompt 级失败（与既有口径混流）、C 保持现状但把口径写进用户文档。**阻塞 = 需要用户拍板**（代码侧无技术阻塞）。**UNKNOWN**：工具级失败是否落盘（未做日志对照）、流式中断未取样、扩类型后的日志量未评估。 |\n**明确不做**""")

# ── progress / acceptance ──
with (PK / 'docs' / 'progress.md').open('a', encoding='utf-8') as f:
    f.write("""

---

## phase-131（2026-10-10）— A6 立项：ISSUE-091「prompt 级失败不落引擎日志」（v1.2.13 / 202；无代码改动）

- **A6 完成（FACT）**：把 ISSUE-073 第一部分那条 `[未验证]` 用**本次会话的真实实验**补齐并**正式立项为 ISSUE-091**：
  - ① provider 429（Kimi 余额不足 / opencode-go 月度上限）在**诊断面关闭**时，完整 400 行引擎日志**零** compact/error 行；
  - ② 同一失败在**诊断面开启**时**只**以 Phase-4 诊断帧出现（`compaction_end … errorMessage=…` + `response … error=…`）；
  - ③ App 侧 RPC 失败（引擎未运行）本就不该落盘（App 抛异常上屏）。
- **新边界（本条是本次新增价值）**：诊断面 `_diagFrameTypes` **只覆盖 `compact`/`abort`**
  ⇒ **普通对话的 provider 失败即使开着诊断面也没有任何落盘路径** ⇒ 用户导出诊断包拿不到提示。
- **候选处置（未拍板）**：A 扩诊断帧类型到对话级失败（推荐先议：`response(success:false)` + `message_end(stopReason=error)`，
  小且复用 ISSUE-089 的脱敏；需按「仅失败帧」门控）；B 引擎日志记 prompt 级失败（与既有口径混流）；C 保持现状但写进用户文档。
- **阻塞 = 需要用户拍板**；代码侧无技术阻塞（`_diagFrameTypes` 就在 `engine_service.dart`）。
- **无代码改动 ⇒ 无版本变更**（当前交付仍 v1.2.13 / 202）；证据见 ISSUE-091 §6。
""")

with (PK / 'docs' / 'acceptance.md').open('a', encoding='utf-8') as f:
    f.write("""

## 33. A6 立项：ISSUE-091 prompt 级失败不落盘（phase-131，2026-10-10，v1.2.13 / 202，无代码改动）

| # | 验收项 | 判据 | 结果 |
|---|--------|------|------|
| 1 | 新 issue 含三要素 | ISSUE-091 有「做什么 / 验收标准 / 被什么阻塞」三段 | ✅ |
| 2 | 如实标「实测未达成」 | 明确写出 ISSUE-034「错误行落盘」验收**至今未达成** | ✅ |
| 3 | 登记非自检类失败 | 三类真实样本逐一对照引擎日志（429 / 诊断面开启后 / App 侧 RPC） | ✅ 本次会话实测 |
| 4 | 新边界 | 指出诊断面**只覆盖 compact/abort** ⇒ 对话级失败无取证路径 | ✅ |
| 5 | 不改代码 | 本批无 `app/lib` 改动（用户 2026-09-29 结论优先） | ✅ 0 文件 |
| — | **未验证（不计 PASS）** | 工具级失败是否落引擎日志（未做日志对照）；流式中断未取样；扩诊断帧类型后的日志量未评估 | ⚠️ |
""")

# ── TODO A6 ──
rep(ROOT / 'TODO.md',
 "### A6 残余：「prompt 级错误行落盘」新项未立（ISSUE-073 第一部分）【P2】\n- 做什么：把「prompt 级失败不落引擎日志」另立新项并如实标注「实测未达成」；登记非自检类失败是否同样不落盘。\n- 验收：新 issue 含三要素与「实测未达成」；ISSUE-034 口径已限定为「引擎 start/exit + `[ext-ui]` 落盘且导出脱敏」。\n- 阻塞：无（登记动作）；**代码不改是用户拍板结论**，不得反向改码。来源：ISSUE-073:3,13-14,39-50；INDEX:206；acc:226",
 """### A6 残余：「prompt 级错误行落盘」新项未立（ISSUE-073 第一部分）【✅ 已完成（2026-10-10，立项为 ISSUE-091；无代码改动）】
- ✅ **已立项：ISSUE-091**（含三要素 + 「实测未达成」），并用**本次会话的真实实验**把原 `[未验证]` 补齐：
  ① provider 429（Kimi 余额不足 / opencode-go 月度上限）在**诊断面关闭**时，400 行引擎日志**零** compact/error 行；
  ② 同一失败在**诊断面开启**时**只**以 Phase-4 诊断帧出现；③ App 侧 RPC 失败本就不该落盘（App 抛异常上屏）。
- ⚠️ **本次新增的边界（重要）**：诊断面 `_diagFrameTypes` **只覆盖 `compact`/`abort`**
  ⇒ **普通对话的 provider 失败即使开着诊断面也没有落盘路径**（导出诊断包拿不到任何提示）。
- **候选处置（未拍板，见 §2 B16）**：A 扩诊断帧类型到对话级失败 / B 引擎日志记 prompt 级失败 / C 保持现状但写进用户文档。
- **阻塞 = 需要用户拍板**（代码侧无技术阻塞）；**代码不改是用户 2026-09-29 结论**，不得反向改码。
- 来源：ISSUE-073:3,13-14,39-50；ISSUE-091；INDEX:206；acc:226""")

# ── TODO 新增 B16（待拍板） ──
rep(ROOT / 'TODO.md',
 "- **B15（2026-10-10）compact 诊断开关没有 UI 路径（卡住 A3）**：",
 """- **B16（新，2026-10-10，**待用户拍板**）诊断面只覆盖 compact/abort ⇒ 对话级失败无取证路径**：
  来源 ISSUE-091 §3。方案 A（推荐先议）= 把 `_diagFrameTypes` 扩到对话级失败
  （`response(success:false)` + `message_end(stopReason=error)`，按「仅失败帧」门控，复用 ISSUE-089 的脱敏）；
  方案 B = 引擎日志记 prompt 级失败（与既有口径混流）；方案 C = 保持现状但把口径写进 `TROUBLESHOOTING.md`。
  验收（取 A 时）= 真机导出含对话级失败的诊断包（帧含 `success:false`+`error`、已脱敏），并给出日志量评估；阻塞=等拍板。
- **B15（2026-10-10）compact 诊断开关没有 UI 路径（卡住 A3）**：""")

print('pipocket/root 文档已更新；miss =', len(miss))
for m in miss:
    print('MISS', m[0], '|', m[1])

# ── CHANGELOG 四十七期 ──
tl = """
### 2026-10-10（四十七期）— **A6 立项：ISSUE-091「prompt 级失败不落引擎日志」**（无版本变更；当前交付仍 v1.2.13 / 202）

**用户指令**：「continue」（按我给的优先级：A6 零成本项 → A11（等手机）→ 中止按钮（等拍板））。

1. **A6 完成（FACT）**：把 ISSUE-073 第一部分那条 `[未验证]`（非自检类失败是否同样不落盘）用**本次会话的真实实验**补齐，
   并**正式立项为 ISSUE-091**（含「做什么 / 验收标准 / 被什么阻塞」三要素 + 「实测未达成」标注）：
   - ① **provider 429**（Kimi 账户余额不足、opencode-go 月度上限）在**诊断面关闭**时：完整 400 行引擎日志**零** compact/error 行；
   - ② **同一失败**在**诊断面开启**时：**只**以 Phase-4 诊断帧出现（`[diag ←] compaction_end … errorMessage=…`、`response … error=…`）；
   - ③ **App 侧 RPC 失败**（引擎未运行）本就不该落盘（App 抛异常上屏 toast）。
2. **本次新增的边界（价值所在）**：诊断面 `_diagFrameTypes` **只覆盖 `compact` / `abort`**
   ⇒ **普通对话的 provider 失败（429/401/超时）即使开着诊断面也没有任何落盘路径** ⇒ 用户导出诊断包**拿不到任何提示**。
   这解释了为什么本次会话若不手动开诊断面，那两个 429 **无法从设备侧取证**（我实测走过这条路径）。
3. **候选处置（均未拍板；代码不改是用户 2026-09-29 结论，本项只登记）**：
   A 扩诊断帧类型到对话级失败（推荐先议：`response(success:false)` + `message_end(stopReason=error)`，按「仅失败帧」门控，复用 ISSUE-089 脱敏）；
   B 让引擎日志记 prompt 级失败（与既有口径混流）；C 保持现状但把口径写进用户文档。
4. **登记为待拍板项 TODO B16**；**阻塞 = 需要用户拍板**（代码侧无技术阻塞：`_diagFrameTypes` 就在 `engine_service.dart`）。
5. **未验证（如实）**：工具级失败（`tool_execution_end.isError`）是否落引擎日志**未做日志对照**；
   流式中断（`stopReason=aborted/length`）未取样；扩类型后的日志量增长未评估。
6. **无代码改动 ⇒ 无版本变更**；`dart analyze` 0/逻辑测试 33-33 维持不变（本批未触 `app/lib`）。
"""
p = ROOT / 'CHANGELOG.md'
t = p.read_text(encoding='utf-8')
a = "## 时间线（倒序）\n"
if a in t:
    p.write_text(t.replace(a, a + tl, 1), encoding='utf-8')
    print('CHANGELOG 时间线已插入（四十七期）')
else:
    print('MISS CHANGELOG anchor')

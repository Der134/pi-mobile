import pathlib
ROOT = pathlib.Path(r'F:\workspace\pi-mobile')
miss = []

def rep(fname, old, new):
    p = ROOT / fname
    t = p.read_text(encoding='utf-8')
    if old not in t:
        miss.append((fname, old[:50].replace('\n', '\\n')))
        return
    p.write_text(t.replace(old, new, 1), encoding='utf-8')

# ── 当前值回填 ──
rep('CHANGELOG.md',
 "- **代码 HEAD = `c439849`**（2026-10-10：**ISSUE-088 带附图消息重复气泡**（回显去重失配）+ B12 图片附件真机验证）；\n  上一里程碑 = `1c43d82`（ISSUE-087 工具卡失败态徽标）、",
 "- **代码 HEAD = `64138d3`**（2026-10-10：**B15 compact 诊断开关 UI 化** + A3 收尾（拿到逐帧时间差））；\n  上一里程碑 = `c439849`（ISSUE-088 带附图消息重复气泡 + B12 图片附件真机）、`1c43d82`（ISSUE-087 工具卡失败态徽标）、")
rep('CHANGELOG.md',
 "  **当前交付产物 = v1.2.9 / 198**（**单包** `pipocket-v1.2.9-arm64-release.apk` · 72,280,750 B · sha256 `2903E147…8765D5`，\n  见 [pipocket/releases/VERSIONS-v1.2.9.md](pipocket/releases/VERSIONS-v1.2.9.md)），\n  **构建于工作区状态 = `c439849` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随，代码逐字节一致）。",
 "  **当前交付产物 = v1.2.10 / 199**（**单包** `pipocket-v1.2.10-arm64-release.apk` · 72,281,154 B · sha256 `6157A7A5…249A`，\n  见 [pipocket/releases/VERSIONS-v1.2.10.md](pipocket/releases/VERSIONS-v1.2.10.md)），\n  **构建于工作区状态 = `64138d3` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随，代码逐字节一致）。")
rep('CHANGELOG.md',
 "- **口径区分**：phase/交付基线 = **phase-126 / v1.2.9 / 198**；**代码基线 = HEAD `c439849`**\n  （历史口径：phase-125 / v1.2.8 / 197 / `1c43d82`；",
 "- **口径区分**：phase/交付基线 = **phase-127 / v1.2.10 / 199**；**代码基线 = HEAD `64138d3`**\n  （历史口径：phase-126 / v1.2.9 / 198 / `c439849`；phase-125 / v1.2.8 / 197 / `1c43d82`；")
rep('CHANGELOG.md', "## 版本总表（当前交付 = **v1.2.9 / 198**）", "## 版本总表（当前交付 = **v1.2.10 / 199**）")
rep('CHANGELOG.md',
 "产物体积（**当前版 = v1.2.9，单包**）：`pipocket-v1.2.9-arm64-release.apk` **72,280,750 B**（sha256 见",
 "产物体积（**当前版 = v1.2.10，单包**）：`pipocket-v1.2.10-arm64-release.apk` **72,281,154 B**（sha256 见")
rep('CHANGELOG.md', "`pipocket/releases/VERSIONS-v1.2.9.md`）；历史各版见", "`pipocket/releases/VERSIONS-v1.2.10.md`）；历史各版见")
rep('CHANGELOG.md', "（v1.2.8 为 72,280,418 B；", "（v1.2.9 为 72,280,750 B；v1.2.8 为 72,280,418 B；")
rep('CHANGELOG.md',
 "| **v1.2.9 / 198** | phase-126 | 2026-10-10 |",
 "| **v1.2.10 / 199** | phase-127 | 2026-10-10 | **B15 compact 诊断开关 UI 化** + 过时文案更正 + **A3 收尾**：`diagCompactFrames` 此前只是 `engine_args.json` 的自定义键（`engine_service.dart:268`），`SettingsManager` 只能写 `args/namedArgs/extensions` ⇒ 用户在 App 内**无法开启诊断面**（release 私有目录 adb 也不可写）⇒ A3 卡死；本轮做成「设置 → 压缩与重试」开关（写顶层键、关删除、注明重启生效）+ `diag_switch_test`（13 条契约断言 ⇒ 逻辑测试 **32 文件**）。**A3 收尾（FACT）**：合成 30.6k token 会话经 F3 `/import` 导入 → 手动压缩 → 引擎日志诊断帧给出 **请求→首帧 12.68 ms、请求→完成 7,206 ms（7.2 s）**，**未复现 stall**；对照 v1.2.9 无诊断面时 App 侧**完全无痕** ⇒ 解释 ISSUE-061「abort 无痕」。顺带更正设置页过时文案（「附件输入批次3后排期」→ 如实说明，附件早已可用，上限 2000×2000/4.5 MB）。闸门：analyze 0 / 32-32 / 单包构建 / 产物双次哈希 + zip / 装机 1.2.10。花费：2 次真实调用 ≈ **$0.004**。交付记录 `pipocket/releases/VERSIONS-v1.2.10.md` |\n| **v1.2.9 / 198** | phase-126 | 2026-10-10 |")

# TODO：A3 ✅、B15 ✅、当前交付行、基线
rep('TODO.md', "> 当前交付 = **v1.2.9 / 198**（phase-126），逻辑测试基线 = **31/31 文件**，构建 = **单包**（不再带 `--flavor`）。",
 "> 当前交付 = **v1.2.10 / 199**（phase-127），逻辑测试基线 = **32/32 文件**，构建 = **单包**（不再带 `--flavor`）。")
rep('TODO.md', "### A3 compact 大会话 stall 维持「不可判定」（ISSUE-061）【P1】",
 "### A3 compact 大会话 stall 【✅ 已收尾（2026-10-10，v1.2.10/199）：拿到逐帧时间差；本轮未复现】")
rep('TODO.md',
 "- **2026-10-10 实测（用户授权花费；1 次 compact 调用 ≈$0.002，未超上限）**：",
 """- ✅ **2026-10-10 收尾（v1.2.10 / 199；共 2 次 compact 调用 ≈ $0.004）**：
  - **B15 先补前置**：`diagCompactFrames` 已做成「设置 → 压缩与重试」开关（写 `engine_args.json` 顶层键、关删除、重启生效），
    13 条契约断言 ⇒ 测试 32/32；真机开启后引擎日志**真的落出诊断帧**。
  - **拿到 A3 验收数据（FACT）**：会话 ~30.6k tokens（合成 JSONL 经 `/import` 导入，零成本），手动压缩：
    `[diag →] type=compact` → `[diag ←] compaction_start` = **12.68 ms**；→ `[diag ←] compaction_end` = **7,206 ms（7.2 s）**；
    **未复现 stall**（成功并产出摘要）。
  - **对照（FACT）**：无诊断面时（v1.2.9）App 侧**完全无痕**（400 行引擎日志零 compact 行）⇒ 解释 ISSUE-061「3 次 abort 无痕」；
    上一轮「≥11 分钟无回执」因无帧，**不能**作为 stall 证据。
  - **仍未做**：跨供应商对照、客户端中止（abort）样本、诊断帧未落 RPC response（无 `elapsedMs=`）。
- **2026-10-10 首次实测（用户授权花费；1 次 compact 调用 ≈$0.002，未超上限）**：""")
rep('TODO.md',
 "- **B15（新，2026-10-10）compact 诊断开关没有 UI 路径（卡住 A3）**：",
 "- **B15（2026-10-10）compact 诊断开关没有 UI 路径（卡住 A3）**：✅ **已完成（v1.2.10 / 199，代码 HEAD `64138d3`）** —— 见上方原文：")
rep('TODO.md', "3. **闸门全绿**：`dart analyze` 0；逻辑测试 **31/31**（当前基线）；", "3. **闸门全绿**：`dart analyze` 0；逻辑测试 **32/32**（当前基线）；")
rep('TODO.md', "4. 每版必跑：`dart analyze` + 逻辑测试（当前 31/31）+", "4. 每版必跑：`dart analyze` + 逻辑测试（当前 32/32）+")

# PROJECT / MEMORY / RESEARCH / TROUBLESHOOTING / LESSONS
rep('PROJECT.md',
 "- 当前交付 **v1.2.9 / 198**（phase-126，2026-10-10；**ISSUE-088 带附图消息重复气泡**——回显去重失配 + B12 图片附件真机；\n  上一版 v1.2.8 / 197 = 工具卡失败态徽标；v1.2.3/192 为中间构建已删除），minSdk 24 / targetSdk 36。\n  （pubspec.yaml:19；[pipocket/releases/VERSIONS-v1.2.9.md](pipocket/releases/VERSIONS-v1.2.9.md)）",
 "- 当前交付 **v1.2.10 / 199**（phase-127，2026-10-10；**B15 compact 诊断开关 UI 化**——A3 由此收尾；\n  上一版 v1.2.9 / 198 = ISSUE-088 重复气泡修复；v1.2.3/192 为中间构建已删除），minSdk 24 / targetSdk 36。\n  （pubspec.yaml:19；[pipocket/releases/VERSIONS-v1.2.10.md](pipocket/releases/VERSIONS-v1.2.10.md)）")
rep('PROJECT.md',
 "- 代码基线 = HEAD `c439849`（2026-10-10：**ISSUE-088 带附图消息重复气泡** + 升版 v1.2.9/198）；此前 `1c43d82`（ISSUE-087 工具卡失败态徽标）、",
 "- 代码基线 = HEAD `64138d3`（2026-10-10：**B15 compact 诊断开关 UI 化** + A3 收尾 + 升版 v1.2.10/199）；此前 `c439849`（ISSUE-088 重复气泡）、`1c43d82`（ISSUE-087 工具卡失败态徽标）、")
rep('PROJECT.md', "**v1.2.9/198 构建于 `c439849` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随）；",
 "**v1.2.10/199 构建于 `64138d3` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随）；")
rep('PROJECT.md',
 "- 交付装机（2026-10-10 **v1.2.9/198** 本轮 `adb` 实测）：**平板** `com.pipocket.pipoc` **v1.2.9/198** ✅（覆盖升级，**数据保留**：引擎就绪 `deepseek-v4-pro`）；",
 "- 交付装机（2026-10-10 **v1.2.10/199** 本轮 `adb` 实测）：**平板** `com.pipocket.pipoc` **v1.2.10/199** ✅（覆盖升级，**数据保留**：引擎就绪 `deepseek-v4-pro`）；")
rep('PROJECT.md',
 "  （本轮 `adb -s 02888C1205441540 shell dumpsys package`；`_scratch/paid-round-2026-10-10/README.md`；\n  上一版平板装机 v1.2.8/197 的取证见 `_scratch/a12-mcp-probe-2026-10-10/README.md`）",
 "  （本轮 `adb -s 02888C1205441540 shell dumpsys package`；`_scratch/a3-diag-2026-10-10/`；\n  上一版平板装机 v1.2.9/198 的取证见 `_scratch/paid-round-2026-10-10/README.md`）")
rep('PROJECT.md', "- 测试：`tools/run-logic-tests.ps1`（纯 dart 逻辑测试，基线 **31/31**）", "- 测试：`tools/run-logic-tests.ps1`（纯 dart 逻辑测试，基线 **32/32**）")
rep('RESEARCH.md', "> 当前交付 **v1.2.9 / 198**（**单包**；", "> 当前交付 **v1.2.10 / 199**（**单包**；")
rep('TROUBLESHOOTING.md',
 "- `pwsh tools\\run-logic-tests.ps1` 输出 **`逻辑测试：31/31 全部通过`** 且 `exit=0`（2026-10-10 ISSUE-087 本轮实跑；历史基线 30/30、29/29",
 "- `pwsh tools\\run-logic-tests.ps1` 输出 **`逻辑测试：32/32 全部通过`** 且 `exit=0`（2026-10-10 B15 本轮实跑；历史基线 31/31、30/30、29/29")
rep('LESSONS.md', "由 `tools/run-logic-tests.ps1` 统一跑（基线 **31/31 文", "由 `tools/run-logic-tests.ps1` 统一跑（基线 **32/32 文")

print('miss =', len(miss))
for m in miss:
    print('MISS', m[0], '|', m[1])

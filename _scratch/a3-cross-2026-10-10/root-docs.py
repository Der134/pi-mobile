import pathlib
ROOT = pathlib.Path(r'F:\workspace\pi-mobile')
miss = []
def rep(fname, old, new):
    p = ROOT / fname
    t = p.read_text(encoding='utf-8')
    if old not in t:
        miss.append((fname, old[:50].replace('\n','\\n')))
        return
    p.write_text(t.replace(old, new, 1), encoding='utf-8')

# ── 当前值：v1.2.11 / 200 ──
rep('CHANGELOG.md',
 "- **代码 HEAD = `64138d3`**（2026-10-10：**B15 compact 诊断开关 UI 化** + A3 收尾（拿到逐帧时间差））；\n  上一里程碑 = `c439849`（ISSUE-088 带附图消息重复气泡 + B12 图片附件真机）、",
 "- **代码 HEAD = `675c859`**（2026-10-10：**ISSUE-089 诊断包脱敏漏口修复** + A3 跨供应商/中止样本）；\n  上一里程碑 = `64138d3`（B15 compact 诊断开关 UI 化 + A3 收尾）、`c439849`（ISSUE-088 重复气泡 + B12 图片附件）、")
rep('CHANGELOG.md',
 "  **当前交付产物 = v1.2.10 / 199**（**单包** `pipocket-v1.2.10-arm64-release.apk` · 72,281,154 B · sha256 `6157A7A5…249A`，\n  见 [pipocket/releases/VERSIONS-v1.2.10.md](pipocket/releases/VERSIONS-v1.2.10.md)），\n  **构建于工作区状态 = `64138d3` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随，代码逐字节一致）。",
 "  **当前交付产物 = v1.2.11 / 200**（**单包** `pipocket-v1.2.11-arm64-release.apk` · 72,281,410 B · sha256 `D39FDF5D…25F2`，\n  见 [pipocket/releases/VERSIONS-v1.2.11.md](pipocket/releases/VERSIONS-v1.2.11.md)），\n  **构建于工作区状态 = `675c859` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随，代码逐字节一致）。")
rep('CHANGELOG.md',
 "- **口径区分**：phase/交付基线 = **phase-127 / v1.2.10 / 199**；**代码基线 = HEAD `64138d3`**\n  （历史口径：phase-126 / v1.2.9 / 198 / `c439849`；",
 "- **口径区分**：phase/交付基线 = **phase-128 / v1.2.11 / 200**；**代码基线 = HEAD `675c859`**\n  （历史口径：phase-127 / v1.2.10 / 199 / `64138d3`；phase-126 / v1.2.9 / 198 / `c439849`；")
rep('CHANGELOG.md', "## 版本总表（当前交付 = **v1.2.10 / 199**）", "## 版本总表（当前交付 = **v1.2.11 / 200**）")
rep('CHANGELOG.md',
 "产物体积（**当前版 = v1.2.10，单包**）：`pipocket-v1.2.10-arm64-release.apk` **72,281,154 B**（sha256 见",
 "产物体积（**当前版 = v1.2.11，单包**）：`pipocket-v1.2.11-arm64-release.apk` **72,281,410 B**（sha256 见")
rep('CHANGELOG.md', "`pipocket/releases/VERSIONS-v1.2.10.md`）；历史各版见", "`pipocket/releases/VERSIONS-v1.2.11.md`）；历史各版见")
rep('CHANGELOG.md', "（v1.2.9 为 72,280,750 B；", "（v1.2.10 为 72,281,154 B；v1.2.9 为 72,280,750 B；")
rep('CHANGELOG.md',
 "| **v1.2.10 / 199** | phase-127 | 2026-10-10 |",
 "| **v1.2.11 / 200** | phase-128 | 2026-10-10 | **ISSUE-089 诊断包脱敏漏口**（安全向）+ **A3 跨供应商/中止样本**：旧脱敏只认 `sk-`/`Bearer`/JSON 凭据字段，而 provider 的 429 错误文本会**原样回显**账号/密钥/工作区标识（真机实测 `org-038d…`、`<ak-fcqugx…>`、`wrk_01M2…`）⇒ 它们既进引擎日志也进**导出的诊断包**。修复 = token 前缀族扩至 `sk\\|ak\\|pk\\|rk\\|api\\|key\\|tok\\|token`、新增平台标识符规则（只留前缀 `org-***`/`wrk-***`）、`<id>`⇒`<***>`；测试 +11 断言（含 3 条负例）⇒ 32/32；**真机**导出诊断包 36,574 字节三处标识 **0 泄露**。**A3 另一半**：同一 30.6k 会话跨供应商压缩 —— deepseek **成功 7,206 ms**、moonshotai-kimi **807 ms 429 余额不足**、opencode-go-qwen **1,039 ms 429 月度上限**；**中止样本** `aborted:true`/`Compaction cancelled`/`elapsedMs=7078` ⇒ **客户端中止第一次有痕**（解释历史「abort 无痕」＝诊断面未开）。**两条自我更正**：诊断帧**有** RPC response 行且**带 elapsedMs**；qwen 那次**确实发过请求**（此前读的是滞后视图）。闸门：analyze 0 / 32-32 / 单包构建 / 产物双次哈希 + zip / 装机 1.2.11。花费 ≈$0.005。交付记录 `pipocket/releases/VERSIONS-v1.2.11.md` |\n| **v1.2.10 / 199** | phase-127 | 2026-10-10 |")

# ── TODO：A3 残余细化 + 当前交付行 ──
rep('TODO.md', "> 当前交付 = **v1.2.10 / 199**（phase-127），逻辑测试基线 = **32/32 文件**，构建 = **单包**（不再带 `--flavor`）。",
 "> 当前交付 = **v1.2.11 / 200**（phase-128），逻辑测试基线 = **32/32 文件**，构建 = **单包**（不再带 `--flavor`）。")
rep('TODO.md',
 "  - **仍未做**：跨供应商对照、客户端中止（abort）样本、诊断帧未落 RPC response（无 `elapsedMs=`）。",
 """  - ✅ **2026-10-10 第二轮（v1.2.11 / 200，再花 ≈$0.003）——A3 的另一半做完了**：
    - **跨供应商**（同一 30.6k 会话，各 1 次真实压缩）：`deepseek·v4-pro` **成功 7,206 ms**；
      `moonshotai-cn·kimi-k3` **807 ms 失败 429（账户余额不足/已暂停）**；`opencode-go·qwen3.8-max` **1,039 ms 失败 429（Go 月度用量上限）**。
    - **客户端中止样本（FACT）**：触发后 2 秒手动停引擎 ⇒ 日志留下完整链路
      `[diag →] compact` → `compaction_start` → `compaction_end(aborted:true, willRetry:false)` →
      `response(success:false, error="Compaction cancelled", elapsedMs=7078)` → `引擎退出 code=143`
      ⇒ **中止第一次有痕**（历史「3 次 abort 无痕」的解释＝**诊断面当时没开**，v1.2.9 实测 400 行日志零 compact 行）。
    - **两条自我更正**：诊断帧**确实**落 RPC response 帧且**带 `elapsedMs`**（上一轮说「未落」是没滚到那一行）；
      qwen 那次**确实发出了请求**（id=r30），上一轮读的是**滞后日志视图**。
    - **仍未做（残余）**：App 侧压缩期间**没有停止按钮**（历史「用户点停止」路径本版不可达，需另立小项）；只覆盖 3 家供应商。
    - **顺带（用户侧事实）**：`moonshotai-cn` 账户余额不足已被暂停、`opencode-go` 月度用量已达上限。""")

# ── PROJECT / MEMORY / RESEARCH ──
rep('PROJECT.md',
 "- 当前交付 **v1.2.10 / 199**（phase-127，2026-10-10；**B15 compact 诊断开关 UI 化**——A3 由此收尾；\n  上一版 v1.2.9 / 198 = ISSUE-088 重复气泡修复；v1.2.3/192 为中间构建已删除），minSdk 24 / targetSdk 36。\n  （pubspec.yaml:19；[pipocket/releases/VERSIONS-v1.2.10.md](pipocket/releases/VERSIONS-v1.2.10.md)）",
 "- 当前交付 **v1.2.11 / 200**（phase-128，2026-10-10；**ISSUE-089 诊断包脱敏漏口修复**——`ak-`/`org-`/`wrk_` 标识；\n  上一版 v1.2.10 / 199 = B15 诊断开关 UI 化；v1.2.3/192 为中间构建已删除），minSdk 24 / targetSdk 36。\n  （pubspec.yaml:19；[pipocket/releases/VERSIONS-v1.2.11.md](pipocket/releases/VERSIONS-v1.2.11.md)）")
rep('PROJECT.md',
 "- 代码基线 = HEAD `64138d3`（2026-10-10：**B15 compact 诊断开关 UI 化** + A3 收尾 + 升版 v1.2.10/199）；此前 `c439849`（ISSUE-088 重复气泡）、",
 "- 代码基线 = HEAD `675c859`（2026-10-10：**ISSUE-089 诊断包脱敏漏口修复** + A3 跨供应商/中止样本 + 升版 v1.2.11/200）；此前 `64138d3`（B15 诊断开关）、`c439849`（ISSUE-088 重复气泡）、")
rep('PROJECT.md', "**v1.2.10/199 构建于 `64138d3` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随）；",
 "**v1.2.11/200 构建于 `675c859` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随）；")
rep('PROJECT.md',
 "- 交付装机（2026-10-10 **v1.2.10/199** 本轮 `adb` 实测）：**平板** `com.pipocket.pipoc` **v1.2.10/199** ✅（覆盖升级，**数据保留**：引擎就绪 `deepseek-v4-pro`）；",
 "- 交付装机（2026-10-10 **v1.2.11/200** 本轮 `adb` 实测）：**平板** `com.pipocket.pipoc` **v1.2.11/200** ✅（覆盖升级，**数据保留**：引擎就绪 `deepseek-v4-pro`）；")
rep('PROJECT.md',
 "  （本轮 `adb -s 02888C1205441540 shell dumpsys package`；`_scratch/a3-diag-2026-10-10/`；\n  上一版平板装机 v1.2.9/198 的取证见 `_scratch/paid-round-2026-10-10/README.md`）",
 "  （本轮 `adb -s 02888C1205441540 shell dumpsys package`；`_scratch/a3-cross-2026-10-10/`；\n  上一版平板装机 v1.2.10/199 的取证见 `_scratch/a3-diag-2026-10-10/`）")
rep('MEMORY.md',
 "- 当前交付 **v1.2.10 / 199**（phase-127，2026-10-10，**B15 compact 诊断开关 UI 化**——A3 由此收尾；",
 "- 当前交付 **v1.2.11 / 200**（phase-128，2026-10-10，**ISSUE-089 诊断包脱敏漏口修复**——`ak-`/`org-`/`wrk_` 标识；")
rep('MEMORY.md',
 "  上一版 v1.2.9 / 198 = ISSUE-088 带附图消息重复气泡修复；v1.2.3/192 为中间构建已删除）；",
 "  上一版 v1.2.10 / 199 = B15 compact 诊断开关 UI 化；v1.2.3/192 为中间构建已删除）；")
rep('MEMORY.md',
 "→「v1.2.8 / 197」→「v1.2.9 / 198」→ 现「**v1.2.10 / 199**」（v1.2.3/192 为中间构建，依据",
 "→「v1.2.8 / 197」→「v1.2.9 / 198」→「v1.2.10 / 199」→ 现「**v1.2.11 / 200**」（v1.2.3/192 为中间构建，依据")
rep('MEMORY.md',
 "**当前三处一致 = v1.2.10 / 199，无漂移（2026-10-10 B15 实测：",
 "**当前三处一致 = v1.2.11 / 200，无漂移（2026-10-10 ISSUE-089 实测：")
rep('RESEARCH.md', "> 当前交付 **v1.2.10 / 199**（**单包**；", "> 当前交付 **v1.2.11 / 200**（**单包**；")

# MEMORY：把脱敏广度这条长期事实记下（避免下次再加 provider 时又漏）
anchor = "- **compact 诊断面（FACT，2026-10-10）**："
add = """- **脱敏广度（FACT，2026-10-10 / ISSUE-089）**：诊断帧与**导出的诊断包**在写入/导出时都过 `EngineLog.redactLine`，
  覆盖：JSON 凭据字段、token 前缀族（`sk|ak|pk|rk|api|key|tok|token`）、平台标识符（`org|wrk|acct|account|team|project|workspace|tenant|user|uid`）、
  `<id>` 形态、`Bearer`。**仍未覆盖**：`AKIA…`/`AIza…` 这类**无分隔符**形态 ⇒ 接新供应商时要回看这条。
  诊断包落点：`/sdcard/Android/data/com.pipocket.pipoc/files/diagnostics/`（**adb 可读**，便于自检脱敏）。
- **compact 诊断面（FACT，2026-10-10）**："""
rep('MEMORY.md', anchor, add)

print('miss =', len(miss))
for m in miss:
    print('MISS', m[0], '|', m[1])

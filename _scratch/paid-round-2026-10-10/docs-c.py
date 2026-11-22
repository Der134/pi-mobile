import pathlib
ROOT = pathlib.Path(r'F:\workspace\pi-mobile')
miss = []

def rep(fname, old, new):
    p = ROOT / fname
    t = p.read_text(encoding='utf-8')
    if old not in t:
        miss.append((fname, old[:55].replace('\n', '\\n')))
        return
    p.write_text(t.replace(old, new, 1), encoding='utf-8')

# ── CHANGELOG ──
rep('CHANGELOG.md',
 "- **代码 HEAD = `1c43d82`**（2026-10-10：**ISSUE-087 工具卡失败态徽标**（渲染层假成功）+ A12 残余/B11 引擎级验证）；\n  上一里程碑 = `309a4a8`（A5 会话类 RPC 成功位 + A1 真机收尾）、",
 "- **代码 HEAD = `c439849`**（2026-10-10：**ISSUE-088 带附图消息重复气泡**（回显去重失配）+ B12 图片附件真机验证）；\n  上一里程碑 = `1c43d82`（ISSUE-087 工具卡失败态徽标）、`309a4a8`（A5 会话类 RPC 成功位 + A1 真机收尾）、")
rep('CHANGELOG.md',
 "  **当前交付产物 = v1.2.8 / 197**（**单包** `pipocket-v1.2.8-arm64-release.apk` · 72,280,418 B · sha256 `8651422E…CD1B26`，\n  见 [pipocket/releases/VERSIONS-v1.2.8.md](pipocket/releases/VERSIONS-v1.2.8.md)），\n  **构建于工作区状态 = `1c43d82` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随，代码逐字节一致）。",
 "  **当前交付产物 = v1.2.9 / 198**（**单包** `pipocket-v1.2.9-arm64-release.apk` · 72,280,750 B · sha256 `2903E147…8765D5`，\n  见 [pipocket/releases/VERSIONS-v1.2.9.md](pipocket/releases/VERSIONS-v1.2.9.md)），\n  **构建于工作区状态 = `c439849` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随，代码逐字节一致）。")
rep('CHANGELOG.md',
 "- **口径区分**：phase/交付基线 = **phase-125 / v1.2.8 / 197**；**代码基线 = HEAD `1c43d82`**\n  （历史口径：phase-124 / v1.2.7 / 196 / `309a4a8`；",
 "- **口径区分**：phase/交付基线 = **phase-126 / v1.2.9 / 198**；**代码基线 = HEAD `c439849`**\n  （历史口径：phase-125 / v1.2.8 / 197 / `1c43d82`；phase-124 / v1.2.7 / 196 / `309a4a8`；")
rep('CHANGELOG.md', "## 版本总表（当前交付 = **v1.2.8 / 197**）", "## 版本总表（当前交付 = **v1.2.9 / 198**）")
rep('CHANGELOG.md',
 "产物体积（**当前版 = v1.2.8，单包**）：`pipocket-v1.2.8-arm64-release.apk` **72,280,418 B**（sha256 见",
 "产物体积（**当前版 = v1.2.9，单包**）：`pipocket-v1.2.9-arm64-release.apk` **72,280,750 B**（sha256 见")
rep('CHANGELOG.md', "`pipocket/releases/VERSIONS-v1.2.8.md`）；历史各版见", "`pipocket/releases/VERSIONS-v1.2.9.md`）；历史各版见")
rep('CHANGELOG.md', "（v1.2.7 为 72,280,498 B；", "（v1.2.8 为 72,280,418 B；v1.2.7 为 72,280,498 B；")

rep('CHANGELOG.md',
 "| **v1.2.8 / 197** | phase-125 | 2026-10-10 |",
 "| **v1.2.9 / 198** | phase-126 | 2026-10-10 | **ISSUE-088 带附图消息重复气泡**（回显去重失配）+ **B12 图片附件真机** + **F5 图像生成能力判定**（用户授权花费轮，**真实调用 2 次**）：带附件时 pi 会在用户消息文本后追加图片归一化注记 `[Image: original 2136x3200, displayed at 1335x2000 …]`，而 App 的回显去重是**精确文本比对** ⇒ 失配 ⇒ 引擎那条被当新消息吸收 ⇒ **同一条消息两条气泡**；修复 = `_matchPendingEcho()`（精确优先；**仅当**追加段以 `[Image: …]` 开头才认作同一条，避免误吞「hi」后真发的「hi there」）+7 条断言（含 2 条负例）⇒ 31/31。**A/B**：v1.2.8 双气泡 ⇒ v1.2.9 单气泡。同批 **B12**：`+` 附图 → 视觉模型 `deepseek-flash` 回复**图内文字**（`MCP mcpmock · echo_text`、`0:54 10月10日 周六`，均只存在于附图内）；**FACT（零成本 RPC）**：三家凭证 **35 个模型 `type` 全为 `chat`**（无 `image`/`classifier`）⇒ F5 的 codemode 图像生成/分类器**受能力阻塞而非预算**；并拿到视觉模型清单与 `inputLimits`（max 2000×2000 / 4.5 MB）。闸门：analyze 0 / 31-31 / 单包构建 / 产物双次哈希 + zip / 装机 1.2.9。交付记录 `pipocket/releases/VERSIONS-v1.2.9.md` |\n| **v1.2.8 / 197** | phase-125 | 2026-10-10 |")

# ── TODO ──
rep('TODO.md', "> 当前交付 = **v1.2.8 / 197**（phase-125），逻辑测试基线 = **31/31 文件**，构建 = **单包**（不再带 `--flavor`）。",
 "> 当前交付 = **v1.2.9 / 198**（phase-126），逻辑测试基线 = **31/31 文件**，构建 = **单包**（不再带 `--flavor`）。")

rep('TODO.md',
 "- **B12 1.0.4 未复测项**（与 079 同批）：compact 回执（小会话短路 + 大会话 stall 史）、图片附件（`prompt.images`）、",
 "- **B12 1.0.4 未复测项**（与 079 同批）：~~图片附件（`prompt.images`）~~ ⇒ ✅ **已真机验（2026-10-10，v1.2.9 同批，2 次真实调用）**：\n  `+` 附图（MIUI 文件选择器）→ 附件芯片 → 发送 → **视觉模型回复图内文字**（只存在于图内的字符串），\n  用户消息图片渲染为缩略图 + caption；pi 追加的 `[Image: original 2136x3200, displayed at 1335x2000 …]` 与目录 `inputLimits`（max 2000×2000 / 4.5 MB）吻合。\n  顺带发现并修复 **ISSUE-088**（带附图消息两条气泡）。**附**：设置页那句「附件输入属 ISSUE-010 余项、批次3后排期」**已过时**，待随下一版改文案。\n  compact 回执（小会话短路 + 大会话 stall 史）、")

rep('TODO.md',
 "- 阻塞：`>20k` 复现**未执行**（有界原则）；3 次 abort（3–5 秒客户端中止）在 logcat/诊断包均无痕。来源：ISSUE-061:17-21；INDEX:194；acc:212",
 "- 阻塞：`>20k` 复现**未执行**（有界原则）；3 次 abort（3–5 秒客户端中止）在 logcat/诊断包均无痕。来源：ISSUE-061:17-21；INDEX:194；acc:212\n- **2026-10-10 用户授权花费后的价格预估（FACT/INFERENCE 分开）**：\n  - **FACT**：需要 >20k tokens 的真实会话；本机可用**附件一张大文本**或长会话堆上下文来构造。\n  - **INFERENCE（预估）**：单轮约 2.2 万输入 token；按 deepseek 量级估算 **$0.005–0.02/轮**，计划 **3–5 轮**（含一次故意中止）\n    ⇒ **合计约 $0.02–0.1**。前置：启用 **Phase-4 诊断面**（默认关）才能量「请求已发出 → 收到响应帧」。\n  - **UNKNOWN**：现有 22 个模型中哪一个最适合（`deepseek/deepseek-flash` 上下文 1M、单价最低 ⇒ 倾向它，但未查单价表）。")

# ── MEMORY：模型能力事实 ──
rep('MEMORY.md',
 "- **生态包装入的实际含义（F6/ISSUE-086 回源，FACT）**：",
 "- **模型能力（2026-10-10 付费轮，零成本 RPC 实测，FACT）**：三家凭证（OpenCode Go / DeepSeek / Kimi 中国站）共 **35 个模型**，\n  `type` **全部是 `chat`** ⇒ **没有任何 `image` / `classifier` 类型模型** ⇒ pi 的 codemode `models.generateImages()` / `models.classify()`\n  **无可用模型**（要做得先加图像类凭证：OpenAI / Google 一类）。**支持图像输入**（`input:[\"text\",\"image\"]`）的有\n  `deepseek/deepseek-flash`、`moonshotai-cn/kimi-k2.6·k2.7-code·k3`、`opencode-go/{qwen3.7-plus,qwen3.8-flash,qwen3.8-max,glm-5.3-flash,mimo-*,gpt-5.6-luna,gpt-6-luna,grok-4.6/4.7,…}`；\n  **图像输入上限** = `inputLimits.images.resize{maxWidth:2000, maxHeight:2000, maxBytes:4718592(4.5MB), jpegQuality:80}`（真机注记 1335×2000 佐证）。\n  **聊天页附件入口确实可用**（`chat_page.dart` `_pickAndAttach` → `+` 按钮；设置页那句「批次3后排期」已过时）。\n- **生态包装入的实际含义（F6/ISSUE-086 回源，FACT）**：")

# ── PROJECT / RESEARCH ──
rep('PROJECT.md',
 "- 当前交付 **v1.2.8 / 197**（phase-125，2026-10-10；**ISSUE-087 工具卡失败态徽标**——渲染层假成功；\n  上一版 v1.2.7 / 196 = A5 会话类 RPC 成功位校验；v1.2.3/192 为中间构建已删除），minSdk 24 / targetSdk 36。\n  （pubspec.yaml:19；[pipocket/releases/VERSIONS-v1.2.8.md](pipocket/releases/VERSIONS-v1.2.8.md)）",
 "- 当前交付 **v1.2.9 / 198**（phase-126，2026-10-10；**ISSUE-088 带附图消息重复气泡**——回显去重失配 + B12 图片附件真机；\n  上一版 v1.2.8 / 197 = 工具卡失败态徽标；v1.2.3/192 为中间构建已删除），minSdk 24 / targetSdk 36。\n  （pubspec.yaml:19；[pipocket/releases/VERSIONS-v1.2.9.md](pipocket/releases/VERSIONS-v1.2.9.md)）")
rep('PROJECT.md',
 "- 代码基线 = HEAD `1c43d82`（2026-10-10：**ISSUE-087 工具卡失败态徽标** + 升版 v1.2.8/197）；此前 `309a4a8`（A5 会话类 RPC 成功位）、",
 "- 代码基线 = HEAD `c439849`（2026-10-10：**ISSUE-088 带附图消息重复气泡** + 升版 v1.2.9/198）；此前 `1c43d82`（ISSUE-087 工具卡失败态徽标）、`309a4a8`（A5 会话类 RPC 成功位）、")
rep('PROJECT.md', "**v1.2.8/197 构建于 `1c43d82` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随）；",
 "**v1.2.9/198 构建于 `c439849` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随）；")
rep('PROJECT.md',
 "- 交付装机（2026-10-10 **v1.2.8/197** 本轮 `adb` 实测）：**平板** `com.pipocket.pipoc` **v1.2.8/197** ✅（覆盖升级，**数据保留**：引擎就绪 `deepseek-v4-pro`）；",
 "- 交付装机（2026-10-10 **v1.2.9/198** 本轮 `adb` 实测）：**平板** `com.pipocket.pipoc` **v1.2.9/198** ✅（覆盖升级，**数据保留**：引擎就绪 `deepseek-v4-pro`）；")
rep('PROJECT.md',
 "  （本轮 `adb -s 02888C1205441540 shell dumpsys package`；`_scratch/a12-mcp-probe-2026-10-10/README.md`；\n  上一版平板装机 v1.2.7/196 的取证见 `_scratch/a5-verify-2026-10-10/README.md`）",
 "  （本轮 `adb -s 02888C1205441540 shell dumpsys package`；`_scratch/paid-round-2026-10-10/README.md`；\n  上一版平板装机 v1.2.8/197 的取证见 `_scratch/a12-mcp-probe-2026-10-10/README.md`）")
rep('RESEARCH.md', "> 当前交付 **v1.2.8 / 197**（**单包**；", "> 当前交付 **v1.2.9 / 198**（**单包**；")

print('miss =', len(miss))
for m in miss:
    print('MISS', m[0], '|', m[1])

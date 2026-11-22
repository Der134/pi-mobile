import pathlib
ROOT = pathlib.Path(r'F:\workspace\pi-mobile')

tl = """
### 2026-10-10（四十一期）— **ISSUE-088 带附图消息重复气泡** + **B12 图片附件真机** + **F5 图像生成能力判定**（v1.2.9 / 198）

**用户指令**：「可以花钱，继续」（授权付费轮）。本轮**真实调用 2 次**（各 <$0.01，UI 显示 `$0.00`），其余零成本。

1. **先决侦察（零成本，FACT）**：临时 agent 目录 + 三家**假 key**，跑 pi RPC `get_available_models` ⇒ **35 个模型**的能力矩阵：
   - **`type` 全部是 `chat`** —— **没有任何 `image` / `classifier`** ⇒ pi 的 codemode `models.generateImages()` / `models.classify()`
     **无可用模型** ⇒ **F5 的「图像生成 / 分类器端到端」受「能力/凭证」阻塞，不是预算**（要做得先加 OpenAI/Google 一类凭证）；
   - **支持图像输入**的模型清单（`input:["text","image"]`）与 **`inputLimits.images.resize`**
     （max 2000×2000 / **4.5 MB** / jpegQuality 80）一并拿到 —— 后者被真机注记 `1335×2000` 佐证。
2. **B12 图片附件真机（FACT，PASS）**：设置页那句「图片/文件附件输入…批次3后排期」**已过时** —— 入口早已可用
   （`chat_page.dart` `_pickAndAttach` → `+` 按钮）。真机：`+` → MIUI 文件选择器 → 附件芯片 → 发送 →
   **视觉模型 `deepseek · deepseek-flash` 回复图内文字**（两轮分别为 `MCP mcpmock · echo_text`、`0:54 10月10日 周六`，
   **均只存在于附图内部**）⇒ `prompt.images` 输入链路端到端贯通；用户消息里的图片同时被渲染成缩略图 + caption（F5 输入侧渲染）。
3. **ISSUE-088（真机发现 + 修复）**：同一条带图消息出现**两条气泡**。根因 = 用户回显去重是**精确文本比对**，
   而带附件时 pi 会在文本后追加图片归一化注记 `[Image: original 2136x3200, displayed at 1335x2000. Multiply coordinates by 1.60 …]`
   ⇒ 本地文本与引擎回显不再逐字相等 ⇒ 引擎那条被当**新用户消息**吸收。
   修复 = `ChatReducer._matchPendingEcho()`：精确优先；不中时**仅当**「以本地文本开头，且追加段以 `[Image: …]` 开头」才认作同一条
   （不做宽松前缀匹配，避免误吞「先发 hi、紧接着真发 hi there」）+ **7 条**断言（含 2 条负例）⇒ 逻辑测试 **31/31**。
   **A/B（FACT）**：v1.2.8 **两条气泡** ⇒ v1.2.9 **一条气泡**。
4. **闸门**：`dart analyze` 0；逻辑测试 31/31；**单包**构建；**产物复核按 AGENTS §5.2**（双次读取 sha256 + `zipfile.testzip()`，440 条目）；
   平板覆盖安装 `Success`（1.2.9/198，数据保留）。
5. **未做（如实）**：**A3（compact 大会话 stall）未做** —— 需 >20k tokens 会话；**价格预估 $0.02–0.1**（3–5 轮，含一次故意中止），
   前置是启用 Phase-4 诊断面（默认关）。
6. **未验证（UNKNOWN）**：v1.2.9 那轮助手回复正文的**字号/颜色明显小于正文**（疑似思考块误判或主题正文样式）**未判定**；
   其它「引擎追加文本」路径是否也会造成同类回显失配未排查；手机侧 A11 仍停在主题 02 / v1.2.6。
7. **文档口径**：ISSUE-088（INDEX 同步）、`releases/VERSIONS-v1.2.9.md`、`docs/progress.md` phase-126、`acceptance.md` §28；
   MEMORY 增「模型能力矩阵」；TODO 的 B12 图片附件项标完成、A3 记价格预估；PROJECT/RESEARCH 当前值回填。
"""

p = ROOT / 'CHANGELOG.md'
t = p.read_text(encoding='utf-8')
anchor = "## 时间线（倒序）\n"
if anchor in t:
    p.write_text(t.replace(anchor, anchor + tl, 1), encoding='utf-8')
    print('CHANGELOG 时间线已插入')
else:
    print('MISS CHANGELOG anchor')

# LESSONS L38：真机截图能一次暴露「重复渲染」这类只有真人一眼看得出的缺陷
p2 = ROOT / 'LESSONS.md'
t2 = p2.read_text(encoding='utf-8')
idx = "| L37 | 批量改文档别用 PowerShell 引号拼串（解析失败会**静默少改**）；`dart analyze` 通过 ≠ UI 读了这个字段（假成功可能在渲染层） |"
row = idx + "\n| L38 | **带附件/带注记的消息要用「结构化等同」而非逐字比对**做回显去重；真机截图能一眼看出单测发现不了的「重复渲染」 |"
if 'L38' in t2:
    print('LESSONS 索引已有 L38')
elif idx in t2:
    p2.write_text(t2.replace(idx, row, 1), encoding='utf-8')
    print('LESSONS 索引已加 L38')
else:
    print('MISS LESSONS 索引')

section = """

---

## L38 引擎会「改写」你发出去的消息：回显去重不能靠逐字比对（2026-10-10，v1.2.9 / ISSUE-088）

- **FACT**：App 把用户消息按**本地拼出的文本**入账（`pendingUserEcho`），等引擎回显时按**逐字相等**比对来抑制重复。
  带附件时，pi 会把图片归一化说明 `[Image: original 2136x3200, displayed at 1335x2000. Multiply coordinates by 1.60 to map to original image.]`
  **追加**到用户消息文本之后 ⇒ 回显文本 ≠ 本地文本 ⇒ 抑制失败 ⇒ **同一条消息两条气泡**。
- **为什么单测没抓到**：单测的夹具是**我们自己编的**文本（本地文本 == 回显文本），恰好绕过了真实差异；
  只有真机（真引擎 + 真附件）才会出现「引擎追加注记」这一层。
- **Rule**：
  ① 凡「本地先渲染一份、等对端回显再对齐」的机制（用户回显、乐观更新、pending 列表），**判等必须容忍受控改写**：
     要么结构化（id/引用）对齐，要么像本次一样**白名单式容错**（仅接受「追加段确为已知注记」的情形）；
  ② **禁止用宽松前缀/包含匹配**做这类判等 —— 会吞掉真实的新消息（本次特意写了 2 条负例锁住）；
  ③ 真机验页时要**故意看「有没有重复」**：重复渲染是静态闸门与单测的结构性盲区，但人眼一秒可见。
"""
if '## L38' not in t2:
    t2 = t2 + section
    print('LESSONS 正文已加 L38')
p2.write_text(t2, encoding='utf-8')

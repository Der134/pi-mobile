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

# ── TODO：A3 实测记录 + 新增小项（诊断开关 UI） ──
anchor = "- **2026-10-10 用户授权花费后的价格预估（FACT/INFERENCE 分开）**："
add = """- **2026-10-10 实测（用户授权花费；1 次 compact 调用 ≈$0.002，未超上限）**：
  - **FACT（方法）**：合成会话 JSONL（122,407 B / 51 条 ≈ **30.6k tokens**）→ F3 的 `/import` → **零成本建 `>20k` 上下文**（可复用）；
    小夹具（487 B）对照即时导入成功 ⇒ 夹具格式有效。
  - **FACT（本次现象）**：聊天页「更多 → 立即压缩上下文 → 压缩」后，**≥11 分钟无回执、无错误**（App 的 RPC 超时＝**10 分钟**，`chat_page.dart:1325`）；
    头部统计格恒为 `—`；**完整引擎日志（400 行）里没有任何 compact / 请求-响应行**。
  - **FACT（代码既有记载）**：~30k 会话一次 compact **要数分钟**；历史先例「180s 超时后 pi 实际已成功并计费，App 只报超时」。
  - **INFERENCE**：10 分钟超时很可能已触发；但**超时 ≠ 未完成/未计费**。
  - **UNKNOWN**：本次是否真的完成并计费；是 stall 还是正常慢压缩 —— 判定需要下方前置项。
  - **前置缺口（FACT）**：逐帧时间差取自 Phase-4 诊断帧（`engine_args.json: diagCompactFrames`），
    而 `SettingsManager` **没有写这个自定义键的 UI 路径** ⇒ **A3 在现装版本上够不着**；
    证据 `_scratch/a3-stall-2026-10-10/README.md`。
- **2026-10-10 用户授权花费后的价格预估（FACT/INFERENCE 分开）**："""
rep('TODO.md', anchor, add)

# 新增小项：诊断开关 UI（放在 B12 段之后 or §2 B 区；这里插到 B11 段后面）
rep('TODO.md',
 "  剩余：① ②（都需真实端点）——做什么=接入真实 MCP 端点后复测；验收=各有真机证据或明确放弃；阻塞=无可用端点/账号。",
 """  剩余：① ②（都需真实端点）——做什么=接入真实 MCP 端点后复测；验收=各有真机证据或明确放弃；阻塞=无可用端点/账号。
- **B15（新，2026-10-10）compact 诊断开关没有 UI 路径（卡住 A3）**：Phase-4 诊断帧的开关是 `engine_args.json` 的**自定义键**
  `diagCompactFrames`（`engine_service.dart:268`），而 `SettingsManager` 只能写 `args`（CLI 标志）/`namedArgs`/`extensions`
  ⇒ 用户在 App 里**无法开启**，release 版私有目录 adb 也不可写。
  做什么=把它做成「设置 → 压缩与重试」里的一个开关（与 `httpIdleTimeoutMs` 同组，注明「需重启引擎生效」）；
  验收=真机打开后触发一次 compact，能在引擎日志里看到 `[diag →] / [diag ←] … elapsedMs=` 两类行；阻塞=无（纯 App 侧小改）。""")

print('miss =', len(miss))
for m in miss:
    print('MISS', m[0], '|', m[1])

# ── CHANGELOG：四十二期（无版本变更） ──
tl = """
### 2026-10-10（四十二期）— **A3 compact 大会话实测**（无版本变更；当前交付仍 v1.2.9 / 198）

**用户指令**：「继续」（承接上一轮末尾给出的 A3 报价：3–5 轮 ≈ $0.02–0.1，上限 $0.1 超出即停）。

1. **FACT（方法，可复用）**：合成会话 JSONL（`{"type":"session",…,"cwd"}` + 25 组 user/assistant 填充，122,407 B / 51 条 ≈ **30.6k tokens**）
   经 F3 的 `/import` 导入 ⇒ **零成本**建 `>20k` 上下文；另用小夹具（487 B）对照，**即时导入成功** ⇒ 夹具格式有效。
2. **FACT（本次现象）**：聊天页「更多 → 立即压缩上下文 → 压缩」后 **≥11 分钟无回执、无错误**；
   头部统计格恒为 `—`；**完整引擎日志（展开 400 行）里没有任何 compact / 请求-响应行**；logcat 亦无相关行。
   代码既有记载（FACT）：App 的压缩 RPC 超时 = **10 分钟**，且注释写明「~30k 会话一次 compact **要数分钟**」+
   历史先例「180s 超时后 pi 实际已成功**并计费**，App 只报超时」。
3. **INFERENCE**：10 分钟超时很可能已触发；但**超时 ≠ provider 未完成/未计费** ⇒ **UNKNOWN**：本次是否真的完成并计费、
   是 stall 还是正常慢压缩，均**未判定**。
4. **前置缺口（FACT，卡住 A3）**：逐帧时间差只能来自 Phase-4 诊断帧（`engine_args.json` 的**自定义键** `diagCompactFrames`），
   而 `SettingsManager` **没有写该键的 UI 路径**（只能写 `args`/`namedArgs`/`extensions`），release 版私有目录 adb 不可写
   ⇒ **A3 在现装版本上够不着** ⇒ 已登记 **TODO B15**（把它做成「设置 → 压缩与重试」开关）。
5. **花费（FACT）**：本轮**真实调用 1 次**（compact，~30.6k 输入 token）；按项目同场景自测（30k compact = `$0.0287→$0.0307`）
   估算 **≈$0.002**，**未超 $0.1 上限**。**无代码改动 ⇒ 无版本变更**。
6. **附带澄清与存疑**：① **不开启诊断面时 compact 在 App 侧完全无痕**（连 400 行引擎日志都没有）——
   这直接解释了 ISSUE-061「3 次 abort 无痕」；② 一度以为「大会话在会话列表里看不到」，实为**列表里有**，其行标题是整段首消息
   （2,290 字符）⇒ 我的抓取正则限长才漏看（**已澄清**）；③ **仍存疑（UNKNOWN）**：大会话**首次**导入后聊天页停在「正在导入」
   >5 分钟未刷新，`force-stop` 后重试即成功（且列表出现**两份**同名会话 ⇒ 首次也已落盘）⇒ **INFERENCE**「导入完成但页面未刷新」，根因未判定。
7. **设备还原（FACT）**：两个探针会话（大/小）已删、`/sdcard` 与 `Download` 下本轮 105 个临时文件已删、
   导入的合成会话文件已删；用户会话 6 条完整；更早会话遗留的 12 个文件未动。
"""
p = ROOT / 'CHANGELOG.md'
t = p.read_text(encoding='utf-8')
a2 = "## 时间线（倒序）\n"
if a2 in t:
    p.write_text(t.replace(a2, a2 + tl, 1), encoding='utf-8')
    print('CHANGELOG 时间线已插入（四十二期）')
else:
    print('MISS CHANGELOG anchor')

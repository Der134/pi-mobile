import pathlib

ROOT = pathlib.Path(r'F:\workspace\pi-mobile')
p = ROOT / 'CHANGELOG.md'
t = p.read_text(encoding='utf-8')

tl = """
### 2026-10-10（三十九期）— **A5 会话类 RPC 补成功位校验** + **A1 空会话首条实跑收尾**（v1.2.7 / 196）

**用户指令**：「按顺序继续」（我给的顺序 = ①真机复验项 → ②未闭环小项 → ③需预算的端到端）。

1. **A5（ISSUE-075 同族，FACT）**：`EngineService.rpc()` 对任何 response 帧都正常返回 ⇒ 不校验 `success` 的方法把失败当成功。
   本批让 **`exportHtml` / `forkPoints` / `forkFrom` / `cloneSession` / `renameCurrent`** 五处都走既有 `_ensureRpcOk`
   （`export_html` / `get_fork_messages` / `fork` / `clone` / `set_session_name`），且**先校验、后副作用**。消掉的假成功：
   导出失败仍弹「已导出」、克隆/分叉失败仍弹「已克隆/已分叉」、改名失败仍弹「已重命名」、
   `forkPoints` 失败被显示成「没有可分叉的用户消息」（**把失败说成没有**）。调用点（`sessions_page`/`chat_page`/`engine_page`）
   本来就有 `catch` + toast/snackbar ⇒ **未改 UI**。契约测试 **+19 条**断言；全量逻辑测试 **30/30 文件**。
2. **A1（ISSUE-068 收尾，FACT）**：① 设置页「默认供应商 / 模型」=「（未设置 · 由引擎按可用凭证自动选择）」⇒ 出厂留空生效；
   ② 新建**空会话**首条消息 `reply with exactly A1CHECKOK` ⇒ 回复 **`A1CHECKOK`**，**无错误卡、无 410**；
   ③ 根因复核（零成本，回源随包资产）`dist/core/model-resolver.js:40` = `"opencode-go": "kimi-k3"`
   （旧 0.87.1 内置表为曾被网关 410 的 `kimi-k2.6`）⇒ **根因已随 ISSUE-079 换代消除**。
   **成本纪律（F-018）**：本项**只做 1 次真实调用**，会话列表显示 `<$0.01`。
3. **闸门**：`dart analyze` 0；逻辑测试 **30/30**；**单包**构建；**产物复核按 AGENTS §5.2**（双次读取 sha256 + `zipfile.testzip()`，440 条目）；
   平板覆盖安装 `Success`（1.2.7/196，数据保留）。
4. **真机失败路径（FACT）**：停引擎后「克隆」⇒ snackbar **「克隆失败：引擎未运行」**、「导出 HTML」⇒ **「导出失败：引擎未运行」**
   （原为假成功）；复拍确认提示为短时 snackbar；**验证后引擎已恢复运行**。
5. **A3 判定（如实）**：compact 大会话 stall **维持「不可判定」** —— 真实复现需 >20k tokens 大会话（**计费实验**，既有「有界原则」不做）；
   已把**零成本替代**（本地 mock 延迟首帧）登记为可选项待拍板，并明写其局限（mock 网络层 ≠ 真实供应商）。
6. **A11 手机侧（进行中，FACT + UNKNOWN）**：PMA110 已接入，pipoc 由 v1.1.75 **覆盖升级 v1.2.6**（数据保留）；
   选择器两列网格已标定，**01（便当盒网格）/ 02 两套已截图复核**；**用户取走手机 ⇒ 03–22 未做**。
   ⚠️ 手机停在 **主题 02**（03–07 是否已应用 = **UNKNOWN**）⇒ 已登记「待恢复主题 21 后续做」。
7. **文档口径**：ISSUE-075 §11、ISSUE-068 §11、`pipocket/docs/progress.md` phase-124、`acceptance.md` §25/§26、
   `releases/VERSIONS-v1.2.7.md`；TODO A1/A5 标闭环、A3 记判定、A11 记中断与设备状态；PROJECT/MEMORY/RESEARCH 当前值回填。
"""

anchor = "## 时间线（倒序）\n"
if anchor in t:
    t = t.replace(anchor, anchor + tl, 1)
    p.write_text(t, encoding='utf-8')
    print('CHANGELOG 时间线已插入')
else:
    print('MISS anchor')

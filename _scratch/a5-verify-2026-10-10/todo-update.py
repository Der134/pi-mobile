import pathlib

ROOT = pathlib.Path(r'F:\workspace\pi-mobile')
miss = []

def rep(fname, old, new):
    p = ROOT / fname
    t = p.read_text(encoding='utf-8')
    if old not in t:
        miss.append((fname, old[:60].replace('\n', '\\n')))
        return
    p.write_text(t.replace(old, new, 1), encoding='utf-8')

# ── A1 ──────────────────────────────────────────────────────────────
rep('TODO.md',
 "### A1 默认模型被网关 410 下架（ISSUE-068）【P0 · 根因随 ISSUE-079 换代消除；待真机】",
 "### A1 默认模型被网关 410 下架（ISSUE-068）【✅ 已闭环（2026-10-10，真机收尾；v1.2.7 同批取证）】")

rep('TODO.md',
 "- 待做：换代后真机空会话首条实跑（`kimi-k3` 在该网关可用性**未实测**）；② App 侧 410 友好归因 + 一键切仍**未拍板**（可选、不阻塞）。\n- 验收：空会话首条不再 410；默认命中的模型真机实跑一次成功。\n- 来源：ISSUE-068:133-147；INDEX:201；acc:223",
 """- ✅ **真机收尾（2026-10-10，FACT）**：① 设置页「默认供应商 / 模型」=「（未设置 · 由引擎按可用凭证自动选择）」⇒ 出厂留空生效；
  ② **新建空会话（0 条 / 上下文 0%）首条实跑成功** —— 提示词 `reply with exactly A1CHECKOK` ⇒ 回复 **`A1CHECKOK`**，**无错误卡、无 410**；
  ③ 根因复核（回源随包资产）`dist/core/model-resolver.js:40` = `"opencode-go": "kimi-k3"`（旧 0.87.1 为曾被 410 的 `kimi-k2.6`）⇒ 已随 ISSUE-079 换代消除；
  ④ **成本**：仅 **1 次**真实调用，会话列表显示 `<$0.01`（F-018 纪律）。
- **UNKNOWN（残余）**：`kimi-k3` 在 `opencode-go` 网关的**实际可用性**未测（本机未配该供应商凭证，命中用户已配置的 `deepseek-v4-pro`）；
  判定方式＝在该网关配一次凭证后用空会话实跑（**会产生真实调用**）。
- **仍开放（未拍板）**：② App 侧 410 友好归因 + 一键切（原判可选、不阻塞）。
- 证据：`_scratch/a1-verify-2026-10-10/README.md`；ISSUE-068 §11。
- 来源：ISSUE-068:133-147；INDEX:201；acc:223""")

# ── A3 ──────────────────────────────────────────────────────────────
rep('TODO.md',
 "- 阻塞：`>20k` 复现**未执行**（有界原则）；3 次 abort（3–5 秒客户端中止）在 logcat/诊断包均无痕。来源：ISSUE-061:17-21；INDEX:194；acc:212",
 """- 阻塞：`>20k` 复现**未执行**（有界原则）；3 次 abort（3–5 秒客户端中止）在 logcat/诊断包均无痕。来源：ISSUE-061:17-21；INDEX:194；acc:212
- **2026-10-10 判定（用户「按顺序继续」时评估，FACT/INFERENCE 分开）**：
  - **FACT**：真实复现需要 **>20k tokens 的大会话**（每轮输入即 2 万 token 量级）⇒ 属**计费实验**；本项目既有结论是「有界原则」不做。
  - **INFERENCE**：本项**维持「不可判定」**，本轮不新开计费实验；若要做，先向用户报**单价 × 轮次**再动手（F-018 口径）。
  - **可选零成本替代（未执行，供拍板）**：假 key + 设备本地 mock 把「首个响应帧延迟 N 秒」，即可在**零计费**下量出
    「请求已发出 → 收到响应帧」的端到端时间差与中止行为是否留痕（复用 `_scratch/codemode-activation-probe-2026-10-09/mock_openai.mjs` 基座）；
    局限：**mock 网络层与真实供应商不同**，只能验证诊断面与中止留痕，不能证明真实 provider 侧的 stall 机理。""")

# ── A5 ──────────────────────────────────────────────────────────────
rep('TODO.md',
 "### A5 同族：多个会话 RPC 仍不校验 `success`（ISSUE-075 未修同族）【P2】",
 "### A5 同族：多个会话 RPC 仍不校验 `success`（ISSUE-075 未修同族）【✅ 已完成（2026-10-10，v1.2.7 / 196）】")

rep('TODO.md',
 "- 做什么：`forkFrom`/`cloneSession`/`exportHtml`/`set_session_name`/`renameCurrent` 补 `_ensureRpcOk` 同口径校验。\n- 验收：任一失败时 UI 有可见反馈（toast/错误卡），不再静默 no-op；逻辑测试覆盖失败分支。\n- 阻塞：无（主体已修，仅同族未修）。来源：INDEX:208；acc:229",
 """- 做什么：`forkFrom`/`cloneSession`/`exportHtml`/`set_session_name`/`renameCurrent` 补 `_ensureRpcOk` 同口径校验。 → **已做（外加 `forkPoints`）**。
- ✅ **已落地（FACT）**：五处（+`forkPoints`）统一走 `_ensureRpcOk`（`export_html`/`get_fork_messages`/`fork`/`clone`/`set_session_name`），
  **先校验后副作用**（`_syncSessionFile()`/`sessionChanged++` 在校验之后）；调用点本来就有 `catch` + toast/snackbar ⇒ **未改 UI**。
  契约测试 +**19 条**断言（全量 30/30）；真机（**停引擎**）「克隆」⇒「克隆失败：引擎未运行」、「导出 HTML」⇒「导出失败：引擎未运行」
  （原为假成功），验证后引擎已恢复。证据 `_scratch/a5-verify-2026-10-10/README.md`；ISSUE-075 §11。
- **残余（未验证，不计 PASS）**：① 「引擎运行中 pi 回 `success:false`」真机样本未构造（本机验的是「引擎未运行」路径）；
  ② 回执 `cancelled: true` 仍不区分（`success:true`+`cancelled:true` 视为成功）。
- 来源：INDEX:208；acc:229""")

# ── A11 ─────────────────────────────────────────────────────────────
rep('TODO.md',
 "- 待做（手机侧）：OPPO PMA110 复验（用户 2026-10-08 拍板「等醒了再弄」）；每套至少一张手机截图。",
 """- **手机侧进行中（2026-10-10，FACT + UNKNOWN）**：OPPO PMA110 已接入并完成**标定与 01–02 两套**：
  pipoc 由 v1.1.75 **覆盖升级到 v1.2.6**（同签名，数据保留）；选择器标定（两列网格：顶行 y=1096、行距 368、左列 x=378 / 右列 x=1062；
  「外观」分区 y≈1176、「选择主题」行 [886,1344][1328,1536]）；`theme-01.png` 已逐项复核（App 主题 =「便当盒网格」、页面无溢出错位、关于卡版本 v1.2.6）。
  **中断**：用户取走手机（「我要用手机了，先做别的」）⇒ 03–22 未做。
  ⚠️ **手机当前状态（待还原）**：pipoc = **v1.2.6**、主题停在 **02**（03–07 那批是否已应用 = **UNKNOWN**，脚本在批量中途被中止）；
  待用户方便时先 `/`把主题恢复成 **21（PiPoC）** 再续做 22 套。证据目录 `_scratch/a11-phone-themes-2026-10-10/`（含可复用脚本 `run-themes.ps1`）。
- 待做（手机侧剩余）：03–22 逐套截图 + 复核；做完后把主题恢复到 21。""")

print('miss =', len(miss))
for m in miss:
    print('MISS', m[0], '|', m[1])

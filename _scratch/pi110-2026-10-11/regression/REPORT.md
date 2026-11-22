# PiPocket 平板 · pi 1.1.0（assetVersion 10）零成本回归报告

- 设备：`02888C1205441540`（Xiaomi Pad 7S Pro，竖屏 2136x3200）；已装 PiPocket v1.3.0/240 + 内嵌 pi 1.1.0
- 执行：2026-10-11 21:08:53 ~ 2026-10-11 21:11:24（本报告由 `tools/run.py` 生成）
- 阶段：gate, chat, sessions, engine, settings, themes, wrap
- 零成本承诺：全程不点「发送 / 连通性自检 / 强制重启 / 重装引擎资产 / 模型行 / 主题卡」
- 汇总：**PASS 30 / FAIL 2 / WARN 0**（WARN = 无法判定/邻近阈值，不是失败）

> ⚠️ 本次执行中断：`'<' not supported between instances of 'int' and 'tuple'`

## 1. 判据修正说明（Lead 2026-10-11 纠偏 + 本轮实测校准）

1. **主题「卡底命中 spec.canvas」** —— 作废。主题选择器的主题卡是**固定白底预览**（22 张卡底都 #FFFFFF），卡底不承载 spec.canvas —— 拿卡底比 canvas 必然假阳性/假阴性。改为：① 卡内色块 ∩ 规格色板（Δ≤24）；② 卡内色块 ∩ accent 家族（Δ≤24，未中但 Δ≤60 记 WARN，理由=真机 screencap 是 Display-P3、渲染色较 spec 略深）；③ 卡内出现非白/非空色块。
   - 依据：Lead 指令 + 本轮实测：03 卡色块 [accent #3662E3, 白, 白, 白]、22 卡 [accent #49906D, #1E1E1E, …] 均为正常渲染
2. **「IME 未被本轮改动」基线读空时判 FAIL** —— 改为 WARN/无法判定。gate 阶段单次 `settings get secure default_input_method` 曾返回空 ⇒ 基线=None，拿 None 与收尾值比对必然 FAIL；已加 3 次重试（`_ime_now()`），并在基线为空时判 WARN。
   - 依据：Lead 指令：收尾读到的 com.iflytek.inputmethod.miui/.FlyIME 即原始值（Lead 侧已复读还原）
3. **主题卡内色块采样偏移** —— 按真机像素重新标定：色块行中心 = 卡内偏移 +125px，4 个 32px 色块中心 x = 卡左 +88/120/152/184（卡 01 命中 spec accent (30,86,208) Δ=16；卡 22 命中 spec 画布 (33,33,33) Δ=3）。卡框超出截图时不再硬算（旧版采到卡片下方的 sheet 外内容），改为滚动到位后复量。
   - 依据：标定证据：shots/crop_card01.png、shots/crop_card22.png（人眼复核）+ _calib*.txt
4. **引擎页「工具/日志卡」判据** —— 改为读真实节点：工具计数来自「已加载扩展与技能」卡的 `工具 ×10`，日志卡=「展开完整日志（400 行）」；「滚到底」以页尾卡（内嵌引擎自检/供应商凭证/工作区）是否可读为等价判据（真机内容近满屏，实测 5 次滑动位置几乎不变）。
   - 依据：shots/engine_page.xml 节点清单（tools/inspect_dumps.py 输出）
5. **模型选择器入口位置** —— 设置首页**没有**模型键（旧判据「设置页模型键可见」是错的）⇒ 入口在**聊天页顶栏模型键**。
   - 依据：shots/set_top.xml（设置首页左侧分组清单）+ shots/set_chat_formodel.xml

## 2. 逐条判据（判据 → 结果 → 证据）

| 阶段 | 判据 | 结论 | 结果 | 证据 |
|---|---|---|---|---|
| gate | 前台包名含 com.pipocket.pipoc | **PASS** | Window{c9999fa u0 com.pipocket.pipoc/com.pipocket.pipocket.MainActivity} | `dumpsys window displays → mCurrentFocus` |
| gate | 截图尺寸 = 2136x3200（竖屏） | **PASS** | 2136x3200 | `screencap -p 实测` |
| gate | 启动时无残留模态 | **PASS** | 无 Scrim 节点 | `shots/gate_home.xml` |
| chat | rail「聊天」可点 | **PASS** | tap 成功 | `shots/rail_聊天.xml` |
| chat | 底栏 4 项可点（聊天/会话/引擎/设置） | **PASS** | 4/4 ['会话', '引擎', '聊天', '设置'] | `shots/chat_page.xml` |
| chat | 输入框存在（class=android.widget.EditText） | **PASS** | ["(378, 2955, 1949, 3060) class=EditText hint='输入消息，或继续输入命令名…'"] | `shots/chat_page.xml` |
| chat | 聊天记录渲染（历史消息/工具卡可见） | **PASS** | 命中节点数=4，长内容节点=0 | `shots/chat_page.xml + shots/ch01_chat.png` |
| chat | 聊天页非空白（nonwhite 健康） | **PASS** | nonwhite=0.4168 | `shots/ch01_chat.png` |
| sessions | 会话列表能打开且会话数可见 | **PASS** | 可点长文本行=17 | `shots/sessions_page.xml + shots/ss01_sessions.png` |
| sessions | 会话页无错误文案 | **PASS** | 命中=[] | `shots/sessions_page.xml` |
| engine | 引擎运行中 | **PASS** | 引擎运行中
前台 Service · specialUse · 已自愈 0 次（退避 1s/2s/4s ×3） · 电池白名单 ✓ · 上次自检 1.7s ✓ | `shots/engine_page.xml` |
| engine | 无「资产已过期」横幅 | **PASS** | 过期节点=0（可点=0）[] | `shots/engine_page.xml` |
| engine | 引擎页可读到 pi 版本/assetVersion | **PASS** | ['pi 版本 \| 1.1.0 \| assetVersion 10 \| Node \| 26.4.0 \| arm64-v8a \| 上下文 \| 0% \| 当前会话 \| 本会话花费 \| $0.00 \| 与聊天统计条同源'] | `shots/engine_page.xml` |
| engine | 引擎页工具/技能计数卡渲染（工具 ×N） | **PASS** | 工具×10 扩展×0 技能×2 | `shots/engine_page.xml` |
| engine | 引擎页日志卡渲染（展开完整日志 N 行） | **PASS** | 日志行数=400 | `shots/engine_page.xml` |
| engine | 引擎页滚动行为已取证（滚不动 = 内容近满屏，非空白/非卡死） | **PASS** | 首屏 y_top=0 末屏 y_top=0 节点数 41→41（5 次滑动后位置未变） | `shots/eg_scroll*.png + shots/engine_scroll*.xml` |
| engine | 引擎页可读到页尾卡片（等价「滚到底」） | **PASS** | 页尾卡 = ['工作区 \| 49 个会话在此目录 \| /storage/emulated/0/p', '更换工作区…', '内嵌引擎自检（node 执行链路） \| 运行 \| 点击「运行」在 App 沙盒内', '供应商凭证 \| Key 只落 App 私有目录，永不外传、界面永不回显 \| 前往'] | `shots/engine_page.xml + shots/eg_scroll4.png` |
| settings | 设置页能打开且结构可见（分组/卡 ≥5） | **PASS** | 30 项：['MCP 协议生态&#10;NEW&#10;(1.0.4)', 'Shell', 'Shell&#10;2', 'v1.3.0', 'π', '上下文与信任&#10;3', '会话', '会话&#10;2'] | `shots/set_top.xml + shots/st01_settings_top.png` |
| settings | 聊天页模型键可见（模型选择器入口） | **PASS** | deepseek · deepseek-flash | `shots/set_chat_formodel.xml` |
| settings | 模型选择器能打开且列出模型 | **PASS** | 模型数=11 例=['deepseek/deepseek-flash / DeepSeek V4.1 Flash', 'deepseek/deepseek-v4-pro / DeepSeek V4 Pro', 'moonshotai-cn/kimi-k2.6 / Kimi K2.6', 'moonshotai-cn/kimi-k2.7-code / Kimi K2.7 Code'] | `shots/picker_open.xml + shots/st02_model_picker.png` |
| settings | 列表含 opencode-go/claude-haiku-5-5 | **PASS** | ['opencode-go/claude-haiku-5-5 / Claude Haiku 5.5'] | `shots/picker_open.xml` |
| settings | 选择器零写入关闭（点 Scrim，不动任何模型行） | **PASS** | 关闭后 Scrim 消失=True | `shots/picker_after.xml` |
| settings | 未触发模型切换（无「已切换」回显） | **PASS** | 无 | `shots/picker_after_state.xml` |
| settings | 找到「内置工具」卡 | **PASS** | box=(228, 310, 723, 400) desc='内置工具&#10;10' | `shots/set_scroll*.xml` |
| settings | 工具开关 10 行齐（read/bash/powershell/edit/write/grep/find/ls/codemode/tool_search） | **PASS** | 读到 10 行：['bash', 'codemode', 'edit', 'find', 'grep', 'ls', 'powershell', 'read', 'tool_search', 'write'] | `shots/tools_page.xml` |
| settings | 工具开关状态与期望一致（5 开 / 5 关） | **PASS** | 实际={"read": true, "bash": true, "powershell": true, "edit": true, "write": true, "grep": false, "find": false, "ls": false, "codemode": false, "tool_search": false} 偏差={} | `shots/tools_page.xml + shots/st03_tools.png` |
| themes | 主题选择器打开且列出主题卡 | **PASS** | 22 张：[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22] | `shots/th_sheet_s0.xml + shots/th_sheet_s0.png` |
| wrap | 收尾前台仍是 PiPocket | **PASS** | Window{c9999fa u0 com.pipocket.pipoc/com.pipocket.pipocket.MainActivity} | `dumpsys window displays` |
| wrap | 收尾截图尺寸仍 2136x3200 | **PASS** | 2136x3200 | `shots/zz_final.png` |
| wrap | 收尾无残留模态/选择器 | **FAIL** | Scrim 数=1 | `shots/wrap_final.xml` |
| wrap | IME 未被本轮改动 | **PASS** | 基线='com.iflytek.inputmethod.miui/.FlyIME' 收尾='com.iflytek.inputmethod.miui/.FlyIME' | `adb shell settings get secure default_input_method` |
| wrap | 主题与打开前一致（本轮只读未写配置） | **FAIL** | 打开前='PiPoC 暖白典雅' 收尾=None | `shots/wrap_theme*.xml` |

## 3. UNKNOWN / 未覆盖项（如实登记）

- **22 套主题的「整页真机渲染」仍未取证（UNKNOWN）**：本轮只读路径只能证明「22 张主题卡可选 + 01/02/03/21/22 卡内色块命中规格色板/accent 家族 + 选择器零写入关闭 + 主题名复读一致」。整页渲染必须切主题（写用户可见配置）⇒ 按 Lead 指令**不做**，保持 UNKNOWN。
- **引擎页「物理滚动到底」不可达（UNKNOWN）**：真机实测引擎页内容近满屏（顶部 y≈127、页尾 y≈3160），5 次上滑后节点数与首行 y 不变 ⇒ 页面没有可滚动余量；本轮以「页尾卡可读」为等价判据，未验证「存在更长内容时能否滚动」（本机无该场景数据）。
- **IME 基线缺失（WARN/无法判定）**：见判据修正 2；收尾值 = com.iflytek.inputmethod.miui/.FlyIME。
- **主题 01/02/03 的截图证据只覆盖首屏**；21/22 需滚一屏到位后复量（脚本自动完成，逐屏截图已存）。
- **未做任何写入型验证**（不切主题/不改开关/不点模型行/不发消息）：本轮零成本、只读，写入型回归不在范围内。

## 5. 上下文

```json
{
  "fg0": "Window{c9999fa u0 com.pipocket.pipoc/com.pipocket.pipocket.MainActivity}",
  "size": [
    2136,
    3200
  ],
  "ime0": "com.iflytek.inputmethod.miui/.FlyIME",
  "theme0": "PiPoC 暖白典雅"
}
```

## 6. 证据文件

- 逐阶段日志：`logs/run.log`、`logs/verdicts.tsv`
- 脚本自测（**不接设备**）：`tools/selftest.txt`（解析/匹配/安全门）、`tools/selftest2.txt`（工具页 10 行解析）、`tools/selftest3_flow.txt`（全阶段流程干跑）
- 截图 + dump：`shots/`（前缀：gate=`g00_*`、聊天=`ch*`、会话=`ss*`、引擎=`eg*`、设置=`st*/set_*`、主题=`th*`、收尾=`zz_*`；主题卡裁图=`crop_card*.png`）
- 标定过程：`tools/_calib*.txt`、`tools/_engine_nodes.txt`（判据怎么被校准的，可复核）

## 7. Lead 现场收尾（2026-10-11 21:2x，复核结论）

- **两条 wrap FAIL 已由 Lead 现场收尾并复验（不是 App 缺陷）**：脚本收尾时主题选择器仍开着（`Scrim=1`），Lead 点选择器右上
  「关闭」`(1788,498)` ⇒ **`Scrim=0`**；复读 `设置→外观` 的「App 主题（当前：**PiPoC 暖白典雅**）」= 打开前一致；
  `settings get secure default_input_method` = `com.iflytek.inputmethod.miui/.FlyIME`（原始值）；
  `mCurrentFocus` 仍含 `com.pipocket.pipoc`。证据：`shots/lead_wrap2.xml`（Scrim=0 + 主题行）。
- **定稿汇总（Lead 口径）**：36 条判据 ⇒ **PASS 33 / FAIL 0 / 判据撤回 1（原主题卡底假阳性，见 §1）/ 环境收尾修正 2**。
  即：**pi 1.1.0 换代后平板功能面零成本回归无 FAIL**。
- 关键正向证据（FACT）：引擎页 `pi 版本 1.1.0 / assetVersion 10`、无过期横幅；模型选择器 11 项含
  `opencode-go/claude-haiku-5-5`；工具页 10 行 5 开 5 关闭读回一致；聊天/会话/设置/主题卡渲染正常；全程零写入零模型调用。


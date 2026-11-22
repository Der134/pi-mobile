import io

p = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\README.md'
s = io.open(p, encoding='utf-8').read()
add = '''

---

## 10. 第四批（同日）：批次 D（零成本）逐项 —— 抓到并修掉两个真缺陷

### 10.1 ISSUE-094：冷启动后引擎栏「导出 HTML」报 `Bad state: 当前没有会话文件`（v1.2.18 / 207）

**A/B（FACT，v1.2.17）**：

| 步 | 操作 | 结果 |
|---|---|---|
| A | 冷启动（force-stop + 拉起）后**直接**点引擎栏「导出 HTML」 | `导出失败：**Bad state: 当前没有会话文件**`；会话列表也**无**「当前会话」高亮 |
| B | 先**切一次会话**再点导出 | `已导出 /data/user/0/com.pipocket.pipoc/files/pihome/exports/2026-10-10T05-05-02-700Z_01a12433….html` ✓ |

**根因**：`currentSessionFile` 只有 `switchSession`（`session_manager.dart:155`）/`newSession`（:192）会写；冷启动后引擎自己恢复会话，App 侧**无人写**。
**修复**：`syncSessionFile()` + `applyState(data)`（用已有 `get_state` 回执、**非空才写**）；聊天页 `_refreshState` 调用（零额外 RPC）、引擎页 `refresh` 主动同步；新增 9 条接线契约。

**真机验证（FACT，v1.2.18）**：
- 冷启动直点导出 ⇒ 错误从 App 侧 `Bad state:` 变为**引擎侧** `export_html 被引擎拒绝：Nothing to export yet - start a conversation first`（⇒ `sessionFile` 已有值、请求真的发出）；
- 冷启动 → 发一条消息（回复 `EXPORTOK`）→ **不切会话**导出 ⇒ **`已导出 …/exports/2026-10-10T05-21-45-119Z_01a12442….html`** ✓（`shots/pe2_01_exported.png`；会话卡同时出现「已导出」标记）。

### 10.2 ISSUE-095：重命名会话在 UI 上完全不可见（v1.2.19 / 208）

**取证（FACT，v1.2.17）**：会话页长按 → 重命名 → **字段回读**证明输入生效
（清空后字段 = 空；输入后字段 = `PD-RENAMED3`）→ 点确认 → **卡片标题仍是首条用户消息 `reply with exactly EXPORTOK`**。

**根因（代码 + engine bundle 对读）**：
1. `listSessions()` 的 `title` **只取首条用户消息**（`session_manager.dart:86-110`）；聊天页 `_sessionTitle` 同样（`chat_page.dart:153-162`）；
2. pi 侧**真的落盘**：`set_session_name` → `appendSessionInfo(name)` 追加 `{"type":"session_info",…,"name":…}`，
   `getSessionName()` **从后往前取最后一条**（`chunks/chunk-H33F2TZD.js`），`get_state` 回执里**本就带 `sessionName`** —— App 全没用。

**修复**：纯函数 `sessionNameFromLines`/`sessionNameFromTail`（**最后一条非空**、坏行跳过、截断首行丢弃）
+ `listSessions()` 头部顺带收集、扫不到**只读尾部 16KB**、`title` 名字优先 + `_sessionName`（`get_state`）顶栏显示 + 改名后立刻回读；
新增 14 条纯函数断言。

**真机验证（FACT，v1.2.19）**：
- 上一轮（旧版）改的名字在新版**列表**立刻可见：`PD-RENAMED3 今天 13:27 · 3 条 · <$0.01`（旧版恒显示 `reply with exactly EXPORTOK`）；
- 打开该会话，**聊天页顶栏** = `PD-RENAMED3` ✓ ⇒ **反证 rename RPC 一直是成功的**，坏的只是显示。

### 10.3 批次 D 其余项与残余

| 项 | 结果 |
|---|---|
| B15 诊断开关 / 资源页回归 | 已在批次 A/B 复核（诊断包导出成功、开关逐项复读还原）✓ |
| 分叉（fork） | 面板可打开并列出正确分叉点（`选择分叉起点` + 首条用户消息）✓；**选点后的结果未证实** ⚠️ |
| 克隆（clone） | 入口可开；**卡片计数未证实** ⚠️ |
| **MCP HTTP 真实端点**（adb reverse + 本地服务器） | **未做** ⚠️ |
| 重命名对话框自动化 | 确认按钮定位受软键盘顶偏影响 ⇒ 每次点击前重新 dump（LESSONS L48）⚠️ |

### 10.4 设备状态（FACT）

探针会话**已清理 7 个**（`PD-*` ×4、`Use the codemode tool…`、`Write a very long 2000…`、`reply`），
**剩余 5 个全部是用户自己的会话**；`/sdcard` 无本轮夹具；引擎运行中；自动旋转已恢复。
'''
io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + '\n' + add)
print('README §10 appended')

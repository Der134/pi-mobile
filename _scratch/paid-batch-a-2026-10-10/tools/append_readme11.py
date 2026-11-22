import io

p = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\README.md'
s = io.open(p, encoding='utf-8').read()
add = '''

---

## 11. 第五批（同日）：批次 D 收尾 —— MCP HTTP 真实端点 + 克隆/分叉结果（零成本；**无代码改动 ⇒ 无版本变更**）

### 11.1 MCP Streamable-HTTP 真实端点（端到端 PASS）

**方法**：本机启一个零依赖的 MCP 探针服务器（`tools/mcp_probe_server.py`，实现 `initialize` / `notifications/initialized` /
`tools/list` / `tools/call`，暴露工具 `echo_probe`）→ `adb reverse tcp:8899 tcp:8899` → App 里真加一个 HTTP 服务器。

| 步 | 真机结果（FACT） |
|---|---|
| 入口 | 设置 → MCP 协议生态卡片（整卡可点）→ `MCP 服务器管理` → `＋ 添加 Server` → `添加 HTTP Server` |
| 表单 | `服务器标识` / `URL（Streamable HTTP）` / `工具暴露等级`（默认 `direct（直接作为模型工具可用）`）/ `保存并重启引擎生效` |
| 提交 | 弹层关闭；列表出现 `probe-http http **已连接** URL: http://127.0.0.1:8899/mcp 暴露策略: direct · 运行态工具 ×1` |
| **服务器侧真凭据** | 日志出现**设备侧**握手：`{"id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{"roots":{}},"clientInfo":{…}}}` → `notifications/initialized`(202) → `GET /mcp`(405 探测) → `tools/list`(200) |
| 暴露策略 UI | 点服务器行 → `暴露策略 · probe-http`：`写入全局 mcp.json（pihome）；重启引擎生效` + `服务器级 exposure: direct` + `工具级覆盖（toolExposure）＋ 添加` + `保存并重启引擎生效` |
| 诊断信息 | 展开 `诊断信息（项目级配置 · CLI 原文）`：`项目级：未找到 /storage/emulated/0/pi agent/default/.pi/mcp.json（需文件存在且项目被信任）` ⇒ **项目级只读未动** ✓ |
| **删除还原** | 行 `删除` → 确认框 `删除 MCP 服务器「probe-http」？从 mcp.json 中移除该服务器…` → 删后管理页 `未配置 MCP 服务器。点击右上「＋ 添加 Server」新增（stdio 或 HTTP）。` ✓ |
| 收尾 | `adb reverse --remove-all`、探针服务器停止、引擎重启（计数回到 `工具 ×10` / `MCP 生态 0 次`） |

**注（FACT）**：引擎页「已加载」卡的 `工具 ×N` 统计的是**内置工具开关数**（不含 MCP 工具）⇒ MCP 加载与否要看
管理页的 `已连接 / 运行态工具 ×1` + 服务器侧握手日志，不能拿 `工具 ×N` 判。

**方法学（沿用 LESSONS L48）**：HTTP 表单里两个字段**分别聚焦后每次都要重新 dump**——
本轮第一次把两段文本都打进了「服务器标识」（软键盘弹出把弹层顶偏），第二次按**几何定位**（弹层内宽度>1000 的可点框按 y 排序）
才正确填好；提交按钮 `保存并重启引擎生效` 也在键盘弹出后换了位置。

### 11.2 克隆 / 分叉结果（PASS）

| 项 | 方法 | 结果（FACT） |
|---|---|---|
| **克隆** | 零成本 `/import` 小夹具建探针会话 → 长按 → `克隆` | 会话数 **6 → 7**，同名卡 **2** ⇒ **真的另存为新会话** ✓ |
| **分叉** | 零成本 `/import` 多消息夹具（51 条）→ 长按 → `分叉` → 面板列出多个分叉点（`Part 1…7`）→ 选 `Part 3` | 会话数 **6 → 7**，列表出现**两张同源卡** ⇒ **分叉另存为新会话** ✓；聊天页分叉回执未捕获到 toast（UNKNOWN，不影响结论） |

**说明**：此前两轮「分叉无结果」是**我的选点 bug**（第一次取到页面角落的 `v1.2.19` 版本标签、更早那次会话只有 1 个用户消息
⇒ 等于在叶子上分叉），不是应用缺陷——`分叉面板 + 分叉点列表 + 另存新会话` 三件都正常。

### 11.3 设备状态（FACT，本轮收尾）

探针会话**全部删除**（A3SMALL / A3FILL 系列 4 个：导入、克隆、分叉、原始导入；残留 0），**剩余 5 个全部是用户自己的会话**；
`/sdcard/Download` 无本轮夹具（仅剩用户自己的 `yuan_f8a3a86….jpeg` 与旧 `PiPocket-debug.apk`）；自动旋转已恢复（`accel=1`）；
MCP 全局配置经 UI 删除（`未配置 MCP 服务器`）、`adb reverse` 已撤、探针服务器已停、引擎运行中。
'''
io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + '\n' + add)
print('README §11 appended')

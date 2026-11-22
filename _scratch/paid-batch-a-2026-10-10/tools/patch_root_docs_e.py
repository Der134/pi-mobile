import io

ROOT = r'F:\workspace\pi-mobile'
N = [0]


def sub(path, old, new, tag, count=1):
    p = ROOT + '\\' + path
    s = io.open(p, encoding='utf-8').read()
    if old not in s:
        print('MISS  %-14s %s' % (path, tag))
        return False
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new, count))
    print('HIT   %-14s %s' % (path, tag))
    N[0] += 1
    return True


ok = True
entry = '''### 2026-10-10（五十七期）— **批次 D 收尾：MCP HTTP 真实端点 + 克隆/分叉结果**（零成本；**无代码改动 ⇒ 无版本变更**，当前交付仍 v1.2.19 / 208）

**用户指令**：「都做」⇒ 批次 D 剩余项（MCP HTTP 真实端点、克隆/分叉逐项跑到底）。

1. **MCP Streamable-HTTP 真实端点（PASS，FACT）**：本机起零依赖 MCP 探针服务器（`initialize`/`initialized`/`tools/list`/`tools/call`，工具 `echo_probe`）
   + `adb reverse tcp:8899` ⇒ App 内**真加**一个 HTTP 服务器（设置 → MCP 卡片 → `MCP 服务器管理` → `添加 Server` → `添加 HTTP Server` →
   标识 `probe-http` / URL `http://127.0.0.1:8899/mcp` / 暴露 `direct` → `保存并重启引擎生效`）：
   - 列表显示 **`已连接 … 运行态工具 ×1`**；**服务器侧日志**出现设备侧真实握手
     `initialize(protocolVersion 2025-11-25, capabilities.roots)` → `notifications/initialized` → `tools/list` ⇒ **引擎真连上了**；
   - 暴露策略面板（服务器级 `direct` + **工具级覆盖 `toolExposure` ＋ 添加**）可读；
   - `诊断信息（项目级 · CLI 原文）`显示 `未找到 .pi/mcp.json` ⇒ **项目级只读未动**（符合 D23 纪律）；
   - **删除还原**：确认框「删除 MCP 服务器「probe-http」？从 mcp.json 中移除该服务器…」→ 删后回到 `未配置 MCP 服务器`；
     `adb reverse` 撤除、探针服务器停止、引擎重启（`工具 ×10`、`MCP 生态 0 次`）。
   - 口径提醒（FACT）：引擎页 `工具 ×N` 只数**内置工具开关**，不含 MCP 工具 ⇒ MCP 是否加载要看管理页 `已连接/运行态工具 ×1` + 握手日志。
2. **克隆 / 分叉逐项跑到底（PASS，FACT）**：用**零成本** `/import` 夹具建探针会话：
   - **克隆**：会话数 **6 → 7**、同名卡 2 ⇒ 真另存为新会话；
   - **分叉**（多消息夹具，面板列出 `Part 1…7` 分叉点，选 `Part 3`）：会话数 **6 → 7**，列表出现**两张同源卡** ⇒ 真另存为新会话。
   - 更正前两轮的「分叉无结果」：那是**我的选点 bug**（取到角落 `v1.2.19` 版本标签 / 会话只有 1 个用户消息=在叶子上分叉），**非应用缺陷**。
3. **方法学（沿用 [LESSONS.md](LESSONS.md) L48）**：MCP 表单两个字段**各聚焦后必须重新 dump**——首次把两段文本都打进「服务器标识」
   （软键盘顶偏弹层），改用**几何定位**（弹层内宽度>1000 的可点框按 y 排序）才正确；提交按钮在键盘弹出后同样换位。
4. **闸门**：本轮**无代码改动** ⇒ `dart analyze`/逻辑测试/构建/装机**不适用**；交付物仍为 **v1.2.19 / 208**（`A2788CD5…4DC9`，三处哈希一致，已于 phase-137 复核）。
5. **设备还原（FACT）**：探针会话全删（A3SMALL/A3FILL 系列 4 个，残留 0），**剩 5 个全是用户自己的会话**；
   `/sdcard` 无夹具；MCP 全局配置经 UI 删除；`adb reverse` 撤除；自动旋转恢复；引擎运行中。
6. **残余（UNKNOWN）**：分叉成功后的聊天页回执 toast 未捕获；MCP **stdio** 类型与 **OAuth 登录**流程未验证（本轮只验 HTTP + direct）。

'''
ok &= sub('CHANGELOG.md', '### 2026-10-10（五十六期）', entry + '### 2026-10-10（五十六期）', 'CHANGELOG 五十七期')

# TODO：B17 结项 + B18 分叉/克隆已证 + B21 批次 D
ok &= sub('TODO.md', '- **B17（新，2026-10-10）MCP UI 添加/删除 Server**',
          '- **B17**（2026-10-10）MCP UI 添加/删除 Server：✅ **已真机验证（2026-10-10，批次 D，零成本；无代码改动）** ——\n'
          '  设置 → MCP 卡片 → `MCP 服务器管理` → `＋添加 Server` → `添加 HTTP Server`（标识/URL/暴露等级 `direct`）→ `保存并重启引擎生效`；\n'
          '  列表出现 `已连接 … 运行态工具 ×1`，**服务器侧真凭据**：`initialize(2025-11-25, roots)` → `notifications/initialized` → `tools/list`；\n'
          '  暴露策略（服务器级 + 工具级覆盖 `toolExposure`）可读；`诊断信息` 显示项目级 `.pi/mcp.json` **未找到**（只读未动 ✓）；\n'
          '  `删除` → 确认框 → 回到 `未配置 MCP 服务器` ✓。**残余（UNKNOWN）**：stdio 类型与 OAuth 登录流程未验。\n'
          '  原条目：- **B17（新，2026-10-10）MCP UI 添加/删除 Server**',
          'TODO B17')

ok &= sub('TODO.md', '  ③ **分叉**：面板可开且列出正确分叉点（`选择分叉起点` + 首条用户消息）✓，**选点后的结果未证实**；**克隆**计数未证实；',
          '  ③ **分叉 ✓ / 克隆 ✓**（2026-10-10 批次 D 复测）：多消息夹具面板列出 `Part 1…7` 分叉点，选 `Part 3` ⇒ 会话数 **6→7**、两张同源卡；'
          '克隆 ⇒ 会话数 **6→7**、同名卡 2（此前「无结果」是我的选点 bug，非应用缺陷）；',
          'TODO B18 分叉克隆')

# MEMORY：MCP 添加/验证知识
ok &= sub('MEMORY.md', '- **会话名是 pi 的一等数据**（2026-10-10 ISSUE-095，v1.2.19）：',
          '- **MCP 添加/验证口径**（2026-10-10 批次 D 实测，零成本）：入口 = 设置 → MCP 协议生态**整卡可点** → `MCP 服务器管理` →\n'
          '  `＋添加 Server` → `添加 HTTP Server`（标识 / URL / 工具暴露等级 `direct`）；保存写**全局 `pihome/mcp.json`**，**重启引擎生效**。\n'
          '  判「是否加载」**不要**看引擎页 `工具 ×N`（那只数内置工具开关）——要看管理页 **`已连接 … 运行态工具 ×1`** + **MCP 服务器侧握手日志**\n'
          '  （`initialize` → `notifications/initialized` → `tools/list`）；项目级 `.pi/mcp.json` **只读**（诊断信息会显示「未找到」，属正常）。\n'
          '  删除：点服务器行 → `删除` → 确认框（`从 mcp.json 中移除…`）。表单两字段**各聚焦后必须重新 dump**（软键盘顶偏弹层，见 L48）。\n'
          '- **会话名是 pi 的一等数据**（2026-10-10 ISSUE-095，v1.2.19）：',
          'MEMORY MCP 口径')

print('\n共 %d 处命中' % N[0])
if not ok:
    print('!! 有 MISS')

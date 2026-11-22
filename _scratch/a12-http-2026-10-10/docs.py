import pathlib
PK = pathlib.Path(r'F:\workspace\pi-mobile\pipocket')
ROOT = pathlib.Path(r'F:\workspace\pi-mobile')
miss = []
def rep(path, old, new):
    p = pathlib.Path(path)
    t = p.read_text(encoding='utf-8')
    if old not in t:
        miss.append((p.name, old[:60].replace('\n', '\\n')))
        return
    p.write_text(t.replace(old, new, 1), encoding='utf-8')

# ── ISSUE-080：A12 残余（HTTP + OAuth）补验 ──
with (PK / 'issues' / 'ISSUE-080.md').open('a', encoding='utf-8') as f:
    f.write("""

---

## A12 残余补验（二）：**HTTP 通道 + OAuth 登录**（2026-10-10，v1.2.13 同批，**零成本**）

> 上轮（v1.2.8）只验了 stdio；本轮把「HTTP 新增」与「OAuth 登录」两项 `[未验证]` 补上。
> **方法（可复用）**：host 侧起一个最小 **Streamable HTTP MCP 服务器**（`_scratch/a12-http-2026-10-10/mcp_http_server.mjs`）
> + **`adb reverse tcp:8899 tcp:8899`**（把设备 `127.0.0.1:8899` 接到 host）⇒ 设备侧得到**真实可用的 HTTP MCP 端点**，
> 全程**不碰用户 MCP 配置**（只写临时 agent 目录 `/data/local/tmp/u9probe/agentH/`），模型调用由**假 key + mock provider** 驱动。

### 1. 配置形状（FACT，由设备上的 pi 自己写出）

`pi mcp add mcphttp --url http://127.0.0.1:8899/mcp --exposure direct` 落盘为：

```json
{ "mcpServers": { "mcphttp": { "url": "http://127.0.0.1:8899/mcp", "exposure": "direct" } } }
```

⇒ **HTTP 服务器无 `type` 字段，靠 `url` 判别**（与 stdio 的 `command`/`args` 互斥）。

### 2. 链路自检（FACT）

设备侧 node 脚本直连 `http://127.0.0.1:8899/mcp`（走 adb reverse）：
`initialize → tools/list → tools/call` 全 200/SSE，回执 `MCPHTTP:DEVLINK` ✓。

### 3. pi 的真实 HTTP MCP 流程（FACT，host 侧服务器日志逐条）

`exposure: direct`（`clientInfo: {"name":"pi","version":"1.0.4"}`）：

```
POST /mcp  initialize(protocolVersion=2025-11-25, capabilities={roots:{}})   → SSE
POST /mcp  notifications/initialized (mcp-session-id: probe-session-1)      → 202（无响应体）
GET  /mcp  (accept: text/event-stream, 长连通道)                            → 405（本探针不支持）
POST /mcp  tools/list                                                        → SSE
POST /mcp  tools/call {name:echo_text, arguments:{text:"A12PROBE"}, _meta:{progressToken:3}} → MCPHTTP:A12PROBE
DELETE /mcp （会话拆除）
```

- 会话文件侧佐证：`MCPHTTP:A12PROBE` + `"isError":false` ✓
- **FACT**：pi 会额外尝试 `GET /mcp` 打开 SSE 长连；本探针 405 拒绝后 **pi 照常完成全部流程** ⇒ 该流**非必需**（可作客户端兼容性参考）。
- **FACT**：pi 用 `protocolVersion=2025-11-25` 发起（比常见 `2025-06-18` 新），并把 `_meta.progressToken` 带进 `tools/call`。

`exposure: hidden`（同一 URL，只改 exposure）：

```
POST /mcp  initialize → SSE
DELETE /mcp
```
⇒ **没有 `notifications/initialized`、没有 `tools/list`、没有 `tools/call`**；会话文件侧为 `not found` + `"isError":true`
⇒ **HTTP 下的启停语义与 stdio 完全一致**：`hidden` = 从模型可见面移除（服务器仍被 initialize 探到）。

### 4. OAuth 登录路径（FACT，engine 级）

服务器在 `/mcp-auth` 返 `401 + WWW-Authenticate: Bearer resource_metadata="…"`，然后 `pi mcp login mcpauth` 的实际请求序列：

```
POST /mcp-auth                              → 401（带 resource_metadata）
GET  /.well-known/oauth-protected-resource  → 200（RFC 9728）
GET  /.well-known/oauth-authorization-server→ 200（RFC 8414）
POST /oauth/register                        → 201（DCR / RFC 7591）
→ pi 打印授权 URL（PKCE S256 + loopback redirect + state + resource）：
  http://127.0.0.1:8899/oauth/authorize?response_type=code&client_id=probe-client
    &code_challenge=mYIvBxRy0ogbSX1Ijo_IBt62nLxr17D9oonkneI4nAo&code_challenge_method=S256
    &redirect_uri=http%3A%2F%2F127.0.0.1%3A32869%2Fcallback
    &state=89728f3fcd30fcf830f165b90d60c6430d26b4d1560054289560bbb76f76cba0
    &resource=http%3A%2F%2F127.0.0.1%3A8899%2Fmcp-auth
→ 探针端无浏览器回调 ⇒ `Sign-in to MCP server "mcpauth" failed: OAuth callback timed out`
```

**FACT（对 App 设计的影响）**：`mcp login` 会**阻塞等待回调超时**；App 侧对应实现是
`mcp_manager.dart:82` = `['mcp','login',name,'--timeout','90']`（Dart 侧 120s 上限）+ 注释「App 负责把输出里的 URL 复制给用户兜底」
+ `openInBrowser`（ACTION_VIEW，失败降级「已复制链接」）⇒ **设计匹配 pi 行为**。

### 5. 未验证（如实，不计 PASS）

- **App UI 点击链路未跑**：要让 App 的「登录」按钮指向本探针，必须把 `mcpauth` 写进**用户的** `mcp.json`
  ⇒ 按纪律**不碰用户 MCP 配置**，故只做到 engine 级 + 代码级印证（`mcp_manager.dart:82`）。
- **OAuth 成功态（拿到 token 后真正调用工具）未验**：探针未实现回调注入；`/oauth/token` 已就绪但未被走到。
- 「App 发起 → 引擎执行 MCP 工具」的**实时链路**仍未取真机证据（本轮同前，仍是会话文件 + 引擎级驱动）。
""")

# ── TODO A12 ──
rep(ROOT / 'TODO.md',
"""- 残余：HTTP 新增与 OAuth 登录复制未真机验（离线无端点）；进程级「启停」首版用 `exposure=hidden` 表达
  ⇒ 见下方 **B11**。""",
"""- ✅ **残余已补验（2026-10-10，v1.2.13 同批，零成本）**：用 **host 侧 Streamable HTTP MCP 服务器 + `adb reverse tcp:8899 tcp:8899`**
  造出真实 HTTP 端点（**不碰用户 MCP 配置**，只写临时 agent 目录）+ 假 key mock 驱动 ⇒
  ① **HTTP 通道**：pi 1.0.4 走完 `initialize(2025-11-25) → notifications/initialized → GET /mcp(405 可容忍) → tools/list → tools/call`，
  会话文件 `MCPHTTP:A12PROBE` + `isError:false`；② **hidden 同语义**：只 `initialize`+`DELETE`，会话文件 `not found` + `isError:true`；
  ③ **OAuth 登录**：401+`resource_metadata` → RFC 9728/8414 发现 → DCR 注册 → pi 打印 **PKCE(S256)+loopback+state** 授权 URL（随后回调超时，符合预期）；
  App 侧 `mcp_manager.dart:82` 正是 `mcp login <name> --timeout 90` + 「复制授权 URL 兜底」⇒ 设计匹配。
  **配置形状**：HTTP 服务器无 `type`，靠 `url` 判别。证据 `_scratch/a12-http-2026-10-10/`。
- ⚠️ **仍未验证**：App UI「登录」按钮点击（需写入用户 `mcp.json` ⇒ 按纪律不做）；OAuth 成功态（拿到 token 后调用工具）；
  「App 发起 → 引擎执行」的**实时**链路。""")

with (PK / 'docs' / 'progress.md').open('a', encoding='utf-8') as f:
    f.write("""

---

## phase-133（2026-10-10）— A12 残余补验：HTTP 通道 + OAuth 登录（v1.2.13 / 202，无代码改动）

- **方法（零成本，可复用）**：host 侧最小 **Streamable HTTP MCP 服务器** + **`adb reverse tcp:8899 tcp:8899`** ⇒
  设备侧获得真实 HTTP MCP 端点；**不碰用户 MCP 配置**（只写 `/data/local/tmp/u9probe/agentH/`），假 key + mock provider 驱动工具调用。
- **HTTP 通道（FACT）**：pi 1.0.4 走完 `initialize(protocolVersion=2025-11-25, capabilities={roots:{}}) → notifications/initialized
  → GET /mcp（405，**可容忍、非必需**）→ tools/list → tools/call（带 `_meta.progressToken`）→ DELETE`；
  会话文件 `MCPHTTP:A12PROBE` + `isError:false`。**配置形状**：`{"mcpServers":{"n":{"url":…,"exposure":"direct"}}}`（HTTP 无 `type` 字段）。
- **hidden 同语义（FACT）**：只 `initialize` + `DELETE`（无 initialized/list/call）；会话文件 `not found` + `isError:true`
  ⇒ **HTTP 与 stdio 的启停语义一致**。
- **OAuth（FACT）**：401 + `WWW-Authenticate(resource_metadata)` → RFC 9728 / RFC 8414 发现 → DCR 注册 →
  pi 打印 **PKCE(S256) + loopback redirect + state + resource** 授权 URL（随后 `OAuth callback timed out`，探针无浏览器回调，符合预期）。
  **App 侧印证**：`mcp_manager.dart:82` = `mcp login <name> --timeout 90`（Dart 120s 上限）+ 注释「复制授权 URL 兜底」+ `openInBrowser` ⇒ 设计匹配 pi 的阻塞行为。
- **未验证**：App UI 点击链路（需写用户 `mcp.json`，按纪律不做）；OAuth 成功态；实时链路。
- 无代码改动 ⇒ 无版本变更；证据 `_scratch/a12-http-2026-10-10/`（服务器脚本、host 日志、两份会话文件、设备侧探针脚本、README）。
""")

with (PK / 'docs' / 'acceptance.md').open('a', encoding='utf-8') as f:
    f.write("""

## 35. A12 残余：HTTP MCP 通道 + OAuth 登录（phase-133，2026-10-10，v1.2.13 / 202，无代码改动）

| # | 验收项 | 判据 | 结果 |
|---|--------|------|------|
| 1 | HTTP 通道走完协议 | host 日志依次出现 initialize / notifications/initialized / tools/list / tools/call | ✅ |
| 2 | 真实回执 | 会话文件含 `MCPHTTP:A12PROBE` + `"isError":false` | ✅ |
| 3 | HTTP 的 hidden 语义 | 只 initialize + DELETE；会话文件 `not found` + `"isError":true` | ✅ |
| 4 | OAuth 发现与授权 URL | 401 → RFC 9728 → RFC 8414 → DCR → PKCE(S256)+state+resource 授权 URL | ✅ |
| 5 | 配置形状 | `pi mcp add --url` 落盘为 `{url, exposure}`（无 `type`） | ✅ |
| — | **未验证（不计 PASS）** | App UI「登录」点击（需写用户 `mcp.json`）；OAuth 成功态（token 后调用）；实时链路 | ⚠️ |
""")

rep(PK / 'releases' / 'VERSIONS-v1.2.13.md', "## 5. 花费", """## 4bis. 同批补验：A12 残余 HTTP MCP 通道 + OAuth（**无版本变更**）

host 侧 Streamable HTTP MCP 服务器 + `adb reverse tcp:8899 tcp:8899`（**不碰用户 MCP 配置**）⇒ pi 1.0.4 走完
`initialize(2025-11-25) → notifications/initialized → GET /mcp(405 可容忍) → tools/list → tools/call(带 _meta.progressToken) → DELETE`，
会话文件 `MCPHTTP:A12PROBE`/`isError:false`；`exposure=hidden` 只 `initialize`+`DELETE`、会话文件 `not found`/`isError:true`（**与 stdio 同语义**）；
OAuth：401+`resource_metadata` → RFC 9728/8414 → DCR → pi 打印 **PKCE(S256)+loopback+state** 授权 URL（回调超时符合预期）。
App 侧 `mcp_manager.dart:82` = `mcp login <name> --timeout 90` + 「复制授权 URL 兜底」⇒ 设计匹配。详见 ISSUE-080 末段。

## 5. 花费""")

print('docs 更新；miss =', len(miss))
for m in miss:
    print('MISS', m[0], '|', m[1])

tl = """
### 2026-10-10（四十九期）— **A12 残余补验：HTTP MCP 通道 + OAuth 登录**（无版本变更；当前交付仍 v1.2.13 / 202）

**用户指令**：「继续」（继 A6 / A10 之后，把 A12 的两项 `[未验证]` 补掉）。

1. **方法（FACT，零成本且可复用）**：host 侧写一个最小 **Streamable HTTP MCP 服务器**，用 **`adb reverse tcp:8899 tcp:8899`**
   把设备的 `127.0.0.1:8899` 接到 host ⇒ 设备侧得到**真实可用的 HTTP MCP 端点**；全程**不碰用户 MCP 配置**
   （只写临时 agent 目录 `/data/local/tmp/u9probe/agentH/`），模型调用由**假 key + mock provider** 驱动。
2. **HTTP 通道（FACT）**：pi 1.0.4（`clientInfo: {"name":"pi","version":"1.0.4"}`）实际请求序列 ——
   `POST initialize(protocolVersion=2025-11-25, capabilities={roots:{}})` →
   `POST notifications/initialized`（带 `mcp-session-id`）→ **`GET /mcp`（SSE 长连尝试，本探针 405，pi 照常继续 ⇒ 该流非必需）** →
   `POST tools/list` → `POST tools/call`（带 `_meta.progressToken`）→ `DELETE`（会话拆除）；
   会话文件侧 `MCPHTTP:A12PROBE` + `"isError":false` ✓。
3. **配置形状（FACT）**：`pi mcp add <名> --url … --exposure direct` 落盘为 `{"mcpServers":{"<名>":{"url":…,"exposure":"direct"}}}`
   ⇒ **HTTP 服务器无 `type` 字段，靠 `url` 判别**（与 stdio 的 `command`/`args` 互斥）。
4. **hidden 在 HTTP 下同语义（FACT）**：同 URL 只改 `exposure` ⇒ **只 `initialize` + `DELETE`**（无 initialized / tools/list / tools/call），
   会话文件为 `not found` + `"isError":true` ⇒ **与 stdio 的启停结论完全一致**。
5. **OAuth 登录（FACT）**：服务器 `/mcp-auth` 返 `401 + WWW-Authenticate(resource_metadata=…)` 后，pi 依次请求
   `/.well-known/oauth-protected-resource`（RFC 9728）→ `/.well-known/oauth-authorization-server`（RFC 8414）→ `POST /oauth/register`（DCR），
   然后打印**完整授权 URL**（`response_type=code` + `client_id` + `code_challenge(S256)` + loopback `redirect_uri` + `state` + `resource`）；
   随后 `OAuth callback timed out`（探针端无浏览器回调，符合预期）。
   **对 App 的意义**：`mcp login` **会阻塞等待回调超时** —— App 侧对应实现是 `mcp_manager.dart:82`
   `['mcp','login',name,'--timeout','90']`（Dart 侧 120s 上限）+ 注释「App 负责把输出里的 URL 复制给用户兜底」+ `openInBrowser` ⇒ **设计匹配**。
6. **未验证（如实，不计 PASS）**：**App UI「登录」按钮点击链路**未跑 —— 要让 App 的按钮指向本探针必须把服务器写进**用户的** `mcp.json`，
   按纪律**不碰用户配置**，故只做到 engine 级 + 代码级印证；**OAuth 成功态**（拿到 token 后真正调用工具）未验；
   「App 发起 → 引擎执行 MCP 工具」的**实时**链路仍未取真机证据。**无代码改动 ⇒ 无版本变更**；**零真实调用花费**。
7. 设备已还原：mock 进程 kill、`adb reverse` 拆除、`agentH` 与推送脚本删除（既有 `agent*`/`pi` 探针目录按惯例保留）。
"""
p = ROOT / 'CHANGELOG.md'
t = p.read_text(encoding='utf-8')
a = "## 时间线（倒序）\n"
if a in t:
    p.write_text(t.replace(a, a + tl, 1), encoding='utf-8')
    print('CHANGELOG 时间线已插入（四十九期）')
else:
    print('MISS CHANGELOG anchor')

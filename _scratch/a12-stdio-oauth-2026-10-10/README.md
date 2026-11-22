# A12 / B11 / B17 残余收口 —— MCP **stdio 类型 UI** + **OAuth 登录 UI**（2026-10-10，零成本）

> 设备：平板 Xiaomi Pad 7S Pro `02888C1205441540`；被测版本 **v1.2.36 / 225**（含本轮 A13/A3 改动，MCP 部分未改码）。
> 手法：**纯 shell stdio mock**（设备端 `/system/bin/sh` + toybox sed，杜绝 node 路径依赖）+ **host HTTP mock + `adb reverse`**（沿用 a12-http 探针）。
> 纪律：不碰用户既有配置的语义（新增服务器用完即删）；每步断言前台包名；结束清理设备与 host 侧一切临时物。

## 1. stdio 类型 UI（B17 残余）

| 步 | 动作 | 结果（FACT） |
|---|---|---|
| 1 | 设备端单测 mock：`sh /sdcard/Download/mcpmock/shmock.sh` 喂 initialize/tools/list/tools/call | 3 条响应逐字正确，`SHMOCK:A12STDIO`（`pw5_stdio.txt` 前置证据） |
| 2 | App：设置 → MCP 协议生态（整卡）→ `MCP 服务器管理` → `＋ 添加 Server` → **添加 stdio Server** | 表单字段数 = 3（标识/执行命令/命令行参数） |
| 3 | 填 `probe-stdio` / `/system/bin/sh` / `/sdcard/Download/mcpmock/shmock.sh` → 保存 | 回执 **`已保存并重启引擎：probe-stdio`** |
| 4 | 引擎重启后列表 | **`probe-stdio 已连接 命令: /system/bin/sh /sdcard/Download/mcpmock/shmock.sh 暴露策略: direct · 运行态工具 ×1`** ⇒ 引擎真拉起进程、走完协议并列出工具 |
| 5 | 点卡片右下 `删除` → 确认弹层（`取消`/`删除`）→ 删除 | 回执 **`已删除：probe-stdio（重启引擎生效）`** → 列表回 **`未配置 MCP 服务器`**，无残留 |

**UI 结构（供后续自动化直接复用）**：管理页 `添加 Server` 在右上 `(2904,108,3200,196)`；
卡片删除按钮在底行右侧（`(2965,495,3125,615)` / HTTP 卡为 `(2965,547,3125,667)`）；
确认弹层 = `取消 (1755,1135,1915,1255)` / `删除 (1935,1135,2125,1255)`；
暴露策略行（点击开抽屉）**不是**删除入口 —— 卡片中心点会开暴露抽屉（首轮误点即此）。

## 2. OAuth 登录 UI（A12 残余 ② / B11 残余 ②）

| 步 | 动作 | 结果（FACT） |
|---|---|---|
| 1 | host `node mcp_http_server.mjs`（`/mcp-auth` 恒 401 + `resource_metadata`）+ `adb reverse tcp:8899` | mock 起、reverse up |
| 2 | App 添加 HTTP 服务器：`probe-oauth` / `http://127.0.0.1:8899/mcp-auth` | 列表出现（`未连接`，因 401 属预期） |
| 3 | 点卡片 `登录 OAuth` | `pi mcp login probe-oauth --timeout 90` 走完 **RFC 9728 → RFC 8414 → DCR**（mock 日志三条命中）→ **t=95s** 弹出授权对话框 |
| 4 | 授权 URL（逐字，HTML 实体 `&amp;` 为 dump 转义） | `http://127.0.0.1:8899/oauth/authorize?response_type=code&client_id=probe-client&code_challenge=KOf8CP36owdTb8n_DjO8LEJl4FQD2rmMM3hTrIoLBtU&code_challenge_method=S256&redirect_uri=http%3A%2F%2F127.0.0.1%3A43527%2Fcallback&state=1f548048c2209900babf6fb78c55b7bd5f3343153ebad7c9338198de25bb3b5e&resource=http%3A%2F%2F127.0.0.1%3A8899%2Fmcp-auth` |
| 5 | App 侧兜底 | 点 **`复制链接`** 成功（对话框含该按钮）；「打开浏览器」为原生 `openUrl`（本机 loopback 无法真回调，未作为判据） |
| 6 | 删除还原 | `已删除：probe-oauth` → 列表回 `未配置 MCP 服务器` |

**结论**：App 的「登录 OAuth = 复制授权 URL + pi 自身尝试拉起浏览器」设计在**真实端点形状**下走通；
pi 的 PKCE(S256) / loopback / state / resource 参数齐全，App 对话框正确呈现并复制。回调成功态（拿到 token 后调用工具）
仍属**未验证**（mock 只到授权 URL，不实现回调换取 token）。

## 3. 设备与 host 还原（FACT）

- `/sdcard/Download/mcpmock/shmock.sh` 已删除；host mock 进程已 terminate；`adb reverse tcp:8899` 已移除；
- MCP 服务器列表 = **`未配置 MCP 服务器`**（无 probe-stdio / probe-oauth 残留）；
- 前台 = `com.pipocket.pipoc`；`accel=1`；引擎运行中。

## 4. 证据文件

`pw5_stdio.txt`（stdio 全链路）、`pw6_oauth.txt`（OAuth 全链路 + mock 日志摘录）、
`shots/pw5_01_stdio_added.png`、`shots/pw6_01_oauth_dialog.png`、`shots/pw6_02_cleanup.png`（在 paid-batch shots 目录）。

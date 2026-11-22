# 四行 OAuth 外部验收包

**FACT**：原四行均为部分，当前表 owner 逐字保留；执行分工为 C1 准备用例、账户使用者提供外部同意、C3/W6核验设备回调。30 个受控 URL 案例不重跑。来源：原续做 OPEN-ITEMS.json 对应 `coding-agent-020/032`、`ai-018`、`mcp-002`；R4/scripts/oauth.mjs。

**FACT**：固定实现与本轮两次无授权头的公开 GET 分开记录。本轮没有请求授权码、设备码或令牌，没有账户登录、推理或工具调用。`PUBLIC-METADATA.json` 保存时间、URL、状态、响应字节和 SHA；源码来源在 ../CONSUMER-SOURCES.json 及 PROVIDER-SOURCE-SHA.json。公开 metadata 可读不等于授权接受。

**FACT**：本轮读到 `https://pi.dev/oauth/client.json` HTTP 200，声明 public/native 客户端、authorization_code/refresh_token、`none` 认证和 `http://127.0.0.1/callback`／`http://localhost/callback`。`https://radius.pi.dev/v1/oauth` HTTP 200，实际授权入口为 `https://radius.earendil.com/oauth/authorize`，token/device 入口仍为 radius.pi.dev；响应不含授权凭证。来源：PUBLIC-METADATA.json、pi-client.body、radius-discovery.body。

**UNKNOWN**：尚无用户指定的真实受保护 MCP 服务 URL、该服务所需账户/组织、准许 scope、可无副作用调用的工具名/参数及账户同意；缺这些不能完成 020/032/mcp-002。Radius 默认服务可定位，但该账户可用性/同意仍缺；Copilot/Kimi/Meta 同意和 entitlement 未提供。缺项仅是服务、账户使用许可及用例约束，不索取任何密钥或令牌。

## 共同执行与恢复

1. 执行者先核对固定 `pi.tgz` SHA `65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c`、Node 实际版本/平台及最终 C3/C2 组合。每用例新建系统临时 HOME/PI_CODING_AGENT_DIR 和 cwd，隔离配置命名 `probe-c1r5-<case>`。不读出或复制真实 auth.json；只在隔离账户存储操作。App 设备用例等待 C3→C2→C4，由 C3/W6 绑定设备 UID、APK、浏览器回调和截图。
2. 操作者在本地浏览器自行登录；不将密码、设备码、code/state、回调完整查询串、Cookie、Authorization 或令牌写入交付。记录 URL 的 origin/path、metadata 的公开字段、状态码及客户端注册选择；授权 code/state 仅在进程内校验，日志仅记录匹配与否。
3. 每入口先做取消/拒绝（应无凭证落盘），再做同意。MCP 按实际流程校验 state、redirect 及适用的 issuer 参数；Radius browser 校验 state/PKCE 和 redirect，不把它当 MCP issuer 校验；device-code 无 loopback，关联本次设备授权与轮询。超时不能记拒绝，已有登录不能记首次注册。
4. 授权成功后先用同一凭证完成指定受保护资源，再执行同一入口的最小无副作用工具（MCP）或单次明确允许的模型工具回合（供应商）。后者可能计费：当前未获此授权，不执行。`tools/list`、model catalog、token mint 和完成推理是不同阶段，逐项留记录。
5. 结束时关闭回调监听及子进程，退出本次隔离登录、服务端撤销本次授权/注册（平台支持时由账户持有人操作），删除本次 probe 配置并复读列表空态；只清理本轮绝对范围已核验临时根。若平台无撤销入口，记录具体缺项，不宣称服务端已清除。App 配置写入仍走 SettingsManager；项目 `.pi/mcp.json` 只读，不替换用户配置。

**FACT**：固定 ai CLI 是开发登录消费者：`packages/ai/src/cli.ts:9,25–31,49–85`，凭证仅写当前 cwd 的 auth.json。以下 CLI 命令是待账户同意后的执行步骤，不代表本轮已运行；使用固定已解包包，不用 npx 拉最新版。

```powershell
# 在全新系统临时 cwd 中，且操作者已同意该供应商登录后
$piAi = Join-Path $fixedPi 'node_modules/@earendil-works/pi-ai/dist/cli.js'
& $fixedNode $piAi login github-copilot
# Kimi / Meta 对应独立 cwd，分别 login kimi-coding / login meta
# Radius 内置 provider 使用 login radius；自定义 gateway 则用固定 createRadiusOAuth({name,gateway}) 的 login 入口。
```

## coding-agent-020：客户端 metadata、动态注册与旧注册复用

**FACT**：真实消费者是 `coding-agent/src/extensions/mcp/cli.ts:221–264,547–609` 的 `pi mcp login <server> --timeout 90`，先受保护连接获 challenge，再 signIn 并 reconnect。默认 metadata 地址为 `https://pi.dev/oauth/client.json`；metadata 未声明授权响应支持 iss 参数时，会使用 server 专属 client 文档/回调。`oauth.ts:39–44,247–280`、`mcp/src/oauth/flow.ts:352–377` 为选择路径。App 入口为设置→MCP→该服务器→登录 OAuth（`consumers/.../ui/mcp_page.dart:167–185`），经 McpManager 一次性 CLI，不是供应商 OAuth 登录页。

1. 账户使用者提供实际 `$serviceUrl`、只读工具 `$toolName`/最小参数和 scope；先匿名连接，保存 401/403 challenge 的公开 resource_metadata/authorization_servers（不保存 Cookie）。依 challenge 做 PRM/授权服务器 metadata 发现，核对 issuer、authorization/token/registration URL、`client_id_metadata_document_supported`、`token_endpoint_auth_methods_supported`。
2. 用隔离 HOME 执行固定 `pi mcp add probe-c1r5-cimd --url <serviceUrl>`，随后 `pi mcp login probe-c1r5-cimd --timeout 90`。默认 auto、public client 且服务端支持时记录 client_id 使用 metadata 文档；不支持时记录真实 DCR 请求及结果。不能人为修改服务 metadata 充当真实接受。
3. 独立用例检验 add 的 `--oauth-client-registration dcr`、`--oauth-client-name probe-c1r5-name`（auto）、auto+非默认 callbackUrl；每项只在服务政策允许注册时执行。CLI 只有 `--oauth-callback-port`，没有 callbackUrl 参数；改端口不代替改路径。非默认路径用例只在全新隔离 PI_CODING_AGENT_DIR/mcp.json 中写入 `{"mcpServers":{"probe-c1r5-callback":{"url":"<账户使用者指定的serviceUrl>","oauth":{"clientRegistration":"auto","callbackUrl":"http://127.0.0.1/oauth/callback"}}}}`，随后 login 对应名称；正式 App 的配置写入仍归 SettingsManager。来源：固定 cli.ts:322–324,368–376；callback 支持范围应回读固定 core/mcp-servers.ts（当前仅端口变化不排除 CIMD）。不能用一次默认成功覆盖这些分支。已有注册在 redirect URI 匹配时复用；变更 redirect 的独立配置应重新选择/注册，不改用户原服务器。
4. 浏览器同意后核对实际 loopback host/随机或固定 port、callback path、state/issuer；非同设备浏览器须有执行者可达的回调安排。随后 reconnect，`tools/list`，调用指定只读 `$toolName` 一次，保存脱敏请求 ID、工具名/参数摘要、结果及同一用例关联。
5. 每次注销/remove、服务端撤销（若支持）及空态复读；分列 metadata / DCR / 旧注册三个结果与未提供服务能力。**UNKNOWN**：当前具体服务和允许的注册分支未给出，全部实际外部接受仍待执行。

## coding-agent-032：coding-agent 的 MCP URL 安全与合法服务完整链

**FACT**：本行消费者仍为上述 MCP CLI/App MCP 登录，不是 Copilot/Kimi/Meta。`mcp/src/oauth/flow.ts:189–191` 的 startAuthorization 对 endpoint 作 HTTP/HTTPS 检查，metadata 发现路径在 discovery.ts；原受控拒绝证据已在 R4，新增拒绝运行 0。

1. 独立命名 `probe-c1r5-mcp-url`，使用账户使用者指定的实际服务及它返回的 metadata。记录每个被消费 URL 的字段名、origin/path、HTTP/HTTPS 及来源；不注入恶意 metadata，不重复30受控案例。
2. 实际 `pi mcp login`→本地浏览器同意→loopback callback→token exchange→受保护 reconnect→指定最小只读工具一次；明确每阶段实际消费者/状态及超时结果。合法 URL 能打开不是最终成功，MCP 返回可控响应也不证明其他供应商接受。
3. 与020分开记录用例 ID、metadata 快照、注册模式、回调/工具结果和清理。**UNKNOWN**：还缺真实 MCP URL、scope/账户同意和工具名/参数；本行保留部分。

## ai-018：五个供应商入口逐个验收

**FACT**：固定源码的五入口分别为 Radius browser/device、Copilot、Kimi Coding、Meta。供应商页对 OAuth 仅展示说明（`consumers/.../ui/providers_page.dart:179–224`）；不能把 App 的 MCP 登录控件当这些登录入口。以下服务 URL 是固定实现/公开 Radius metadata 中的值，除上面两个公开 GET 外未宣称本轮可登录。

| 入口（各独立 cwd/用例） | 真实服务与 metadata 来源 | 登录消费者/回调 | 授权后受保护资源、最小工具步骤 | 当前具体缺项 |
|---|---|---|---|---|
| FACT Radius browser | 默认 gateway `https://radius.pi.dev`；GET `/v1/oauth` 实读授权 endpoint 为 `https://radius.earendil.com/oauth/authorize`；token `/v1/oauth/token`；scope `gateway offline_access` | `createRadiusOAuth(...).login` 选 browser；`http://127.0.0.1:1456/oauth/callback`；PKCE/state，`radius.ts:19–27,136–187` | 同凭证读取 gateway config（`providers/radius.ts:76–77`）；固定 pi-messages stream 发一条只调用 `probe_echo({text:'ok'})` 的指令，得到工具调用后本地返回 ok，再取终稿；只有明确计费授权后执行 | UNKNOWN 账户同意、账户模型权限、单次推理额度同意、同设备回调安排 |
| FACT Radius device | 同 gateway；POST `/v1/oauth/device`，verification_uri 由真实服务返回并校验 HTTP/HTTPS，不能预填 | login 选 device-code；轮询 `/v1/oauth/token`，无 loopback；`radius.ts:190–269` | 与 browser 分开的 gateway config 与单工具回合；不复用 browser 成功 | UNKNOWN 账户同意、设备码授权/权限及推理同意 |
| FACT Copilot | 默认 `github.com`（enterprise 由用户指定）；`https://github.com/login/device/code`、`/login/oauth/access_token`；scope `read:user`；`https://api.github.com/copilot_internal/v2/token` | `pi-ai login github-copilot`→`githubCopilotOAuth.login`，真实 verification_uri；设备轮询，无 loopback（github-copilot.ts:54–62,209–247,429–445） | token 后实际 `fetchGitHubCopilotModels`→由 token 选择的 `<baseUrl>/models`（170–193）；再用可用模型做一回合 probe_echo 工具调用，仅获计费/额度同意后 | UNKNOWN GitHub 账户/组织及 Copilot entitlement、同意、可用模型及推理额度授权 |
| FACT Kimi Coding | `https://auth.kimi.com/api/oauth/device_authorization`、`/api/oauth/token`；verification_uri 与 complete 取自真实响应；推理 base `https://api.kimi.com/coding/v1`（auth/oauth/kimi-coding.ts:15–16,59–90；providers/kimi-coding.ts:11） | `pi-ai login kimi-coding`→kimiCodingOAuth.login；device 轮询，无 loopback | 固定 Kimi provider 的实际模型请求为受保护资源；最小一回合 probe_echo 工具请求，不能用 MCP 工具结果替代；无推理授权时仅记登录阶段 | UNKNOWN Kimi Coding 订阅 entitlement、账户同意及最小模型请求额度授权；没有已验证免费的模型 catalog 步骤，不编造 |
| FACT Meta | `https://auth.meta.com/oidc/device/authorization/`、`/oidc/device/token/`；`https://api.meta.ai/muse-code/key`（meta.ts:21–25） | `pi-ai login meta`→metaOAuth.login；verification URI 来自真实响应，device 轮询，无 loopback | 真实 identity→mint 是受保护阶段（meta.ts:134–163），凭证只进隔离存储；实际 provider base `https://api.meta.ai/v1` 的一回合 probe_echo 须另有额度同意；不把 mint 当推理通过 | UNKNOWN Meta 账户及 Model API setup/资格、同意和推理额度授权；若 action_url 则由用户自行完成 setup |

1. 各入口先由操作者确认账户和 scope，再执行对应固定消费者；Radius browser 与 device 各自独立。保存非敏感 metadata、HTTP 状态、回调/轮询类别、开始/结束及取消/超时。当前不执行任何 grant。
2. 工具回合共同输入为本地临时工具 `probe_echo`（object，必填 text:string，返回相同 text），单条用户消息“只调用 probe_echo，text 为 ok”。记录真实供应商返回的 toolCall ID/name/arguments 与本地工具结果、最终停因；模型未调用就如实未命中，不伪造帧。此步骤是待批准的外部验收输入，不向项目添加工具/运行依赖。
3. 分别撤销该登录、关闭轮询/回调、删除隔离 auth 并复读目录；Meta mint 的服务端 key/identity 如无撤销方式必须单列剩余。不读取凭证内容做归档，也不将 Windows 文件权限当 POSIX 600。

## mcp-002：MCP 包直接消费者

**FACT**：本行目标为固定 `packages/mcp`，直接 `startAuthorization()` 与 discovery 的 HTTP/HTTPS 约束；coding-agent 是它的一名消费者。`sources/packages/mcp/src/oauth/flow.ts:171–202`、discovery.ts 为回源入口。已有控制拒绝不再运行。

1. 对同一经账户同意的实际 MCP 服务，使用固定包建立 HTTP transport→匿名受保护请求→discovery→auth provider；记录调用栈确实进入 packages/mcp（不能只拿其他供应商登录日志）。
2. 执行者使用真实 service metadata 及其 scope/resource，取授权 URL、在用户浏览器同意、同一个 loopback callback 交换，再通过同一 transport `tools/list` 及一次指定只读 tool call。可复用020的同一真实传输证据，但必须另列 mcp 包命中的入口与断言，不计作新增第二次请求。
3. 验证 endpoint 来源、HTTP/HTTPS、state/issuer、受保护结果及清理；直接包路径与 App 页面观察分列。**UNKNOWN**：当前仍缺服务 URL、scope/同意、只读工具定义和实际 transport/callback 结果；保持部分。

**INFERENCE**：现有证据足以准备上述任务，尚不足以提升四行状态。依据为固定消费者、公开 metadata 和明确缺项；未来四入口分别取得真实接受、受保护调用和清理证据后可推翻此未完成判断。没有以建议替代用户账户同意。

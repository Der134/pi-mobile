# web 命令来源与五次本地请求复核

**FACT**：本复核只读固定包、C3-R4/final-v2 源归档及已产生的 tablet 前缀证据，只写本文件；未操作设备、网络、TEMP 或产品，未新增测试。范围为 `server/requests.jsonl` 前 14 行、早期 `session-actual.jsonl` 前 15 行，并纳入同轮补取的 `session-after-commands.actual.jsonl` 前 19 行及命令后配置复读，不计之后的 model-fix 工作；即使原文件后来追加，以下前缀 SHA 仍可独立重算。

**FACT**：实际命令来源已由当前 App 的既有 piCommands 对象读取，不再从目标目录拼接。`commands-objects-v2.json:25–33` 的 websearch 和 `:36–44` 的 curator 均为 `source=extension`，其 `sourceInfo.path` 实际值为 `/data/user/0/com.pipocket.pipoc.debug/files/pihome/npm/node_modules/pi-web-access/dist/index.js`，元信息是 `source=cli/scope=temporary/origin=top-level`。该记录 VM PID=expectedAppPid=26672，库 URI 为 `package:pipocket/engine_service.dart`；记录中的命令版本前后为 2、长度为 15、sameContents=true。它证明该次缓存读取，不替代后续版本或页面结果。

**FACT**：当前 App 路由取自 final-v2 源归档：`app/lib/local_commands.dart:113–120` 优先读 sourceInfo.path，空缺时才回退顶层 path；`:137–140` 仅在 Android、路径包含 pi-web-access 且命令名为 websearch 时返回提示。`app/lib/chat_page.dart:1012–1026` 根据实际命令表找到条目并添加提示，随后 `:1027–1032` 仍把该 slash 命令经 SessionManager.runPrompt 转发。/curator 没有被这个函数提示或拦截。

**FACT**：当前冻结 `673e72061ef92d4b983bf95227bb5f25a1fa0f54e336ea0ad668d6afca638008` APK 对应的 `consumer-fix/candidate-source.zip` 已独立复算为 `676459fa773b416da2452e637322be8d1c0ff03cf5f6164e0c3c10e9fc6c74e9`；该 zip 的 local_commands.dart、chat_page.dart 与 final-v2 对应成员逐字节相同，完整 SHA 见下表。对全部 app/lib 成员的只读比较，差异仅为 `app/lib/ui/providers_page.dart`。因此这里的当前路由身份有新冻结源绑定，不只沿用旧归档；这项源码比较不把早期设备样本提升为新 APK 的整体验收。

| 固定命令 | 回源行为 | 能据此认定的边界 |
|---|---|---|
| `/curator off` | FACT：`fixed-index.js:29001–29032` 将 workflow 设为 none 并 saveConfig；发送 customType=curator-config、display=true、`triggerTurn:false` | FACT：该 handler 不直接要求模型再跑一轮；不能把五次本地模型请求全归到 /curator。实际配置落盘与 App 可见消息仍需各自设备证据 |
| `/websearch` 无参数 | FACT：`:28756–28757` 得空 queries，`:28785` 为本次 curator 新建 collected Map，`:28799` 启动本地 HTTP curator server；`:28991–28992` 在无 queries 时直接标记 searchesDone | FACT：本次 curator 的空 Map 不等于之前 web_search/source_check 工具没有成功返回；无参数本来没有发起该命令的新查询 |
| `/websearch` 有 queries | FACT：`:28952–28989` 在 server 启动后执行后台 search；`:28942–28949` 自动浏览器打开失败会通知手动 URL，未因打开失败直接放弃后续搜索 | FACT：App 提示后仍转发，可以继续发生后端工作。不能用 App 没出现浏览器界面或结果消息，直接断言搜索没有执行 |
| curator 提交/超时返回 | FACT：`:28825–28845` 提交、`:28847–28864` timeout 分支都可 buildSearchReturn；它们调用 `:28790–28796` 的 sendFollowUpFromReturn，后者显式 `triggerTurn:true` | FACT：固定包存在额外模型回合的路径。timeout 分支可以在 collected 为空时生成空摘要；具体哪次设备事件走到该分支仍须实际消息/事件绑定 |

**FACT**：当前固定 `/websearch` 是本地 HTTP server + browser 机制，不是 `ctx.ui.custom()` 在 RPC 下返回 undefined 的终端工厂。浏览器入口 `fixed-index.js:27276–27298` 对非 darwin/win32 平台使用 `spawn("xdg-open",[url])`；`:28916–28949` 还支持配置为不自动打开、只通知手动 URL。实际 Android 是否存在可执行的 xdg-open、是否成功打开页面，仍需要该设备的 stderr/界面证据，不能只凭平台名宣称所有浏览器通道不存在。

**FACT（本地审计发现）**：App 现有 literal 提示 `local_commands.dart:141–144` 把 `/websearch` 称为“终端 curator 搜索界面/终端界面”；这与本轮固定 bundle 的 HTTP/browser 实现不符。历史 R1 材料中的“RPC custom no-op”归因同样不能套到此 bundle。这里证明的是提示措辞的本地误述，不是上游官方声明的已知限制，也不能在完整 Android GUI 支持契约缺失时扩大成“必须新建 GUI”的功能缺陷；本复核没有改 App 或冻结 R1。

**FACT**：本地 server 前 14 行实际有 5 个 `/v1/chat/completions` 请求，模型字段均为 `probe-c4-r2-model`，另有 4 个本地 GET；这是受控 server 看到的请求数，不是五个独立用户任务、五次收费调用或五个 slash 命令。`controlled_server.py:59–75` 按实际 role=tool 的消息数选择三个工具调用或最终文本。

| 原始请求行 | completedToolMessages | 请求/回合依据 |
|---|---:|---|
| FACT：server 第 1 行 | 0 | FACT：用户输入 probe-C4-web-run，返回 fetch_content tool call |
| FACT：第 4 行 | 1 | FACT：已有 fetch_content 结果，返回 web_search tool call |
| FACT：第 7 行 | 2 | FACT：已有 fetch_content/web_search 结果，返回 source_check tool call |
| FACT：第 11 行 | 3 | FACT：已有三个工具结果，返回普通最终文本 |
| FACT：第 13 行 | 3 | FACT：最后一条 user 消息变为 `No completed search results were available when the curator session finished.\n\nSources\n- None`，附新的 search responseId；请求体 SHA 为 `fbaeb1278256d2e086506add6534d12f6d3aaa8c3a6b70b9e5b879ee7fd894c5` |

**FACT**：早期 session 前 15 行包含最初用户输入、3 个工具结果及 4 个 assistant 回合；同轮新取的 `session-after-commands.actual.jsonl` 第 16 行补出 curator-config、workflow=none，第 18 行为 web-search-results custom_message，其完整 content 与 server 第 13 行第五次请求的最后 user content 逐字一致；第 19 行是 parentId 指向第 18 行的 assistant stop 回复。`web-config-after-commands.actual.json` 同时复读 workflow=none。fetch/search/source_check 各自已返回本地正文、单个受控来源与引文段落；source_check 仍明确声明 status=unclear、confidence=0.30，不能把取到引文说成已自动证实主张。

**INFERENCE**：第五次请求与 `/websearch` 空 curator 超时追加模型回合相符：其最后 user 文本与固定空摘要字面量 `fixed-index.js:12374–12380`、`:12427–12429` 一致，且 timeout 分支会以 triggerTurn:true 返回它。新增 session 已补齐该返回消息及其后续回复，具体 timeout 回调的原因枚举仍未记录；实际 onSubmit 或另一来源发送同样返回消息的证据可推翻这一具体归因，因此不把“timeout 就是唯一原因”写成 FACT。

**UNKNOWN**：现有前缀不能证明完整 Android curator GUI 可用、全部自动浏览器失败原因或第五次回合的最终页面。关闭这些项需要对应实际输入、消息/事件、配置复读、截图及最终源码/APK绑定；后续 model-fix 结果应另立范围，不能回填到这份旧前缀。

**FACT**：输入身份及完整 SHA256 如下；App 两个文件来自该 final-v2 zip，已直接复算。

| 输入 | SHA256 |
|---|---|
| C3-R4/final-v2/candidate-source.zip | `9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c` |
| consumer-fix/candidate-source.zip，当前 673e 冻结对应 | `676459fa773b416da2452e637322be8d1c0ff03cf5f6164e0c3c10e9fc6c74e9` |
| consumer-fix/pipocket-C4-R2-provider-debug.apk，实际复算 | `673e72061ef92d4b983bf95227bb5f25a1fa0f54e336ea0ad668d6afca638008` |
| zip: app/lib/local_commands.dart | `4cdb6137ec140ac744a68f805a33ed1ffb4b0529d87ac4df5d0f8dad7dc716b5` |
| zip: app/lib/chat_page.dart | `df3efee254bb090ae51ec8bd9b5a470da52b325761f56b3fd95ef4d6b51ff095` |
| web-prep/closure/fixed-index.js | `5c29722416ef5dd2a6e075899f8bdeb8ef285ee32258ac5e9c61ac5f6bee31e6` |
| web-prep/controlled_server.py | `13108264b0a07ac9892b79aebc2152a9c141a6b632ea13d99349f81e87788614` |
| web-device/commands-objects-v2.json | `20d7ddd1fa6ad506ca60e1d26eb716f071dfce9e92854c96e8c8ad5038b35768` |
| web-device/server/requests.jsonl 前 14 行，保留原换行 | `d929b7bf626970d93dde92d7562f432cbc930c463fc264159235d31aa0efc7c1` |
| web-device/session-actual.jsonl 前 15 行，保留原换行 | `15c1c7bdc1b04b781c3f8dd9f4c91dc965f32558c26cc5779fb9618f57554140` |
| web-device/session-after-commands.actual.jsonl 前 19 行，本次共 19 行 | `0918851c9a8dba3617d9ba16c25e7903a6e63fe0625c87675a9057585633cd5d` |
| web-device/web-config-after-commands.actual.json | `0e7c626ab0c4db4eec94c095f8903b166b01de7fd0e043a559ba3178e8329e03` |
| web-device/DEPLOYED.json | `bb00b503fca2db438527711f9f588fba5e24313c6a9eac7e768c60a3c8bfc46e` |

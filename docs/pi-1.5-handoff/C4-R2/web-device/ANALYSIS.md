FACT：本报告只覆盖平板上已安装 APK `673e72061ef92d4b983bf95227bb5f25a1fa0f54e336ea0ad668d6afca638008` 的 web 运行前缀，源码归档 `676459fa773b416da2452e637322be8d1c0ff03cf5f6164e0c3c10e9fc6c74e9`。后续模型选择及提示修复包不在本报告验证范围内。绑定来自 `ANALYSIS-INPUTS.json` 的逐字节快照，原始设备文件没有被本分析改写。

FACT：`python docs/pi-1.5-handoff/C4-R2/web-device/analyze_web.py` 实跑 exit 0，76 项窄核对满足、0 项差异。完整命令、工作目录、脚本 SHA、stdout/stderr 分别保存在 `ANALYSIS-command.json`、`ANALYSIS-run.stdout`、`ANALYSIS-run.stderr`。最初 69 项的输出保留为 `*-initial-69.*`；追加的 7 项核对使用新拉回的独立 session、配置和原始 PID 文件，没有替换旧运行结果。

| FACT 绑定项 | 实际证据与边界 |
|---|---|
| 固定 web 资产 | pi-web-access 0.46.0，dist/index.js SHA `5c29722416ef5dd2a6e075899f8bdeb8ef285ee32258ac5e9c61ac5f6bee31e6`；closure tar SHA `779d114201662826a4ec8f3ccd9383a9e287eeb2f847cf0fca5cacfce8f178b0`。 |
| 实际部署 | 10,677 个 payload 路径/哈希与固定 closure 清单逐项相等；设备实际 `sha256sum -c` exit 0，10,677 行全部 `OK`。传入清单与设备复读清单 SHA 同为 `94fbcf182006d108a4759767399b315a653bff2503554a1fc74269f55122e3d3`，见 `DEPLOYED.json`、`commands.jsonl`、`web-full-sha-check.stdout`。 |
| 已有 powerline 与 cwd | 本次 `tablet/RUNTIME-BINDING-web-provider-build.json` 另列 34 个 powerline 文件全部 expected=actual；`/data/data/.../files` 与 `/data/user/0/.../files` 均为 `65086:1409083`。这份表不替代 web 的 10,677 文件部署核验。 |
| 实际 App 命令缓存 | VM PID 26672 与紧邻的原始 `pidof` 输出一致；74 个 RPC 仅为 getVM/getIsolate/getObject，15 条命令。commandsVersion=2 三次一致、notifier hash 一致，两次独立完整解码同内容/同长度；列表 identityHashCode 为 0，未将 0 当身份保证。 |
| websearch 与 curator 来源 | 两条实际缓存的 `sourceInfo.path` 都是 `/data/user/0/com.pipocket.pipoc.debug/files/pihome/npm/node_modules/pi-web-access/dist/index.js`；`source=cli / scope=temporary / origin=top-level`。路径与实际部署的固定 dist 哈希绑定，不根据包名推测已加载。 |
| 受控模型路由 | 发送前实际复读 `models.json` SHA `9b3b1625981437e148f784a1106c1ca1d4c59c8561da614b8cacdd841d6637e5`，已有 `openai / openai-completions / probe-c4-r2-model` 指向 `http://127.0.0.1:18745/v1`；同一时点 reverse 列出 `tcp:18745 tcp:18745`。没有新增产品供应商。 |

| FACT 工具链 | 会话行 / 调用 ID | 服务端对应与实际结果 | App 截图 |
|---|---|---|---|
| fetch_content | 6→8 / `call_probeC4_web_0` | response 行 2；实际结果正文逐字出现在后续 request 行 4/7/11/13，抓取本地 `/article`，成功，220 字符。 | 189 显示相同 URL、成功卡和首段标题。 |
| web_search | 9→11 / `call_probeC4_web_1` | response 行 5；结果正文逐字出现在 request 行 7/11/13。provider searxng、本地 `/search`，1 条来源。 | 189 显示相同 query/provider、成功卡。 |
| source_check | 12→14 / `call_probeC4_web_2` | response 行 8；结果正文逐字出现在 request 行 11/13。实际 artifact 为 1 来源、4 passages、`unclear / confidence 0.30`，没有支持/反驳语义判定。 | 189 成功卡；196 展开后，197 同时显示 unclear、0.30 和 p-1-0…p-1-3 四段。 |

FACT：UI 不显示工具调用 ID。ID 由 server↔session 核对；UI 则以工具名、实参、结果文本对应，不能把截图当作 ID 证据。189、195、197 三张 PNG 已逐张目视，均为 2136×3200，图片哈希与 capture 元数据相同，前台为 `com.pipocket.pipoc.debug`。188/191/194/196 的原始命令顺序均为前台校验、尺寸 PNG、重新 dump、tap；本分析没有操作设备。完整图片/尺寸门/布局/焦点均在 `ANALYSIS-INPUTS.json` 留 SHA 和不可变快照。

FACT：服务端实际有 **5 次**模型 HTTP 请求。前四次为上述三个工具调用及结束回复，`completedToolMessages=0/1/2/3`；第五次 request 行 13 的最后 user 内容是 `No completed search results were available when the curator session finished. … Sources - None`，不是原始 `/websearch` 字符串。第五次发生在 194 `/websearch` 点击之后；191 `/curator off` 到 194 之间没有新模型请求。本地 fixture 明确返回 usage=0；这不能证明产品的全部斜杠流程零模型调用或零费用。

FACT：新增独立的 `session-after-commands.actual.jsonl` SHA `0918851c9a8dba3617d9ba16c25e7903a6e63fe0625c87675a9057585633cd5d` 保留原 15 行会话前缀，随后行 16 记录 `curator-config` 的 `workflow:none` 和 disabled 文本，行 18 的 custom_message 正文逐字等于第五次请求的最后 user 内容（0 queries/0 results），行 19 是第五次模型完成回复。`web-config-after-commands.actual.json` SHA `0e7c626ab0c4db4eec94c095f8903b166b01de7fd0e043a559ba3178e8329e03` 复读 workflow 仍为 none。

FACT：原始引擎日志记录了 `Opening web search curator...`、本地 `http://localhost:42321/?session=...` 手动访问通知，以及 `spawn xdg-open EACCES`。195 的 PNG **和当前语义布局 content-desc** 均包含 Android 降级提示及“命令仍会转发给引擎”。固定包实际实现是本地 HTTP curator + 浏览器页面，App 此前提示中的“终端界面”措辞与固定机制不符；详见 `route-source-review.md` 的回源行号。此处记录实测差异，不代替后续提示修复的装机验证。

INFERENCE：空结果 custom_message、第五次模型请求和固定包 `/websearch` 取消/超时分支 `sendMessage(triggerTurn:true)` 相吻合；`/curator off` 则为 `triggerTurn:false`。当前日志未单独记录触发原因枚举，故“具体为 timeout 回调”仍是推断，可被更具体的 callback/会话日志推翻。完整 Android curator GUI 未在本次显示或完成，不以空结果扩大成没有支持契约的 App GUI 缺陷，也不称为上游官方声明的已知限制。

UNKNOWN：公网/收费供应商、PDF/视频/可选原生路径及 Android 浏览器通道的普遍可用性没有被这个 loopback 样本验证；各自需要相应授权输入、固定依赖与实际入口证据。后续模型选择/提示修复包需要独立源码、安装哈希与同入口复跑。实际受控 fetch/search/source_check 链已完成，但不能外推为全部 web 功能通过。

复跑：在工作区执行 `python docs/pi-1.5-handoff/C4-R2/web-device/analyze_web.py`。脚本复用 `ANALYSIS-INPUTS.json` 内不可变快照并校验 SHA，不重新操作设备，不把后续 APK 证据混入 673e 前缀；原始 command/stdout/stderr 与本报告的散列见 `ANALYSIS-SHA256.json`。

INFERENCE（复盘）：本轮需要保留的规则是“命令机制必须回源当前固定 bundle，App 提示和历史报告不能替代实现”；原始 VM 失败也说明引用 ID 不能直接充当对象身份。相应修订已在独立证据脚本/报告中留基线与原始失败，没有改写冻结 R1 或擅自升级项目规则。

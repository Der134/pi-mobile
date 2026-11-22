# C1-R3 未关闭项

**FACT**：本轮推进了具体输入/真实入口/响应断言；C1仍未全部关闭。下列UNKNOWN/FACT_PARTIAL均保留缺失证据，不把转交当关闭。详见COVERAGE-ROWS.json。

|行|优先级 / 负责方|已得范围|关闭需要的具体证据|
|---|---|---|---|
| coding-agent-002 | P1 / C3 | FACT_PARTIAL: Flutter真实ChatReducer多工具卡片归属/覆盖/终态检查；既有大参数证据复用。 | 真实Flutter渲染速度、Markdown/高亮缓存性能未测；不能由reducer纯逻辑结果宣称页面提速。 |
| coding-agent-003 | P2 / C1 | UNKNOWN: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 | 只读定位App资产安装入口及引擎update-command解析；以本地release metadata和无副作用wrapper替身断言环境变量/全局setting优先级，不执行真实自更新。 |
| coding-agent-009 | P2 / C1 | UNKNOWN: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 | 用本地新release metadata触发pi update wrapper；捕获packageName/version/installSpec三占位实际展开，不安装包。 |
| coding-agent-017 | P2 / C1 | UNKNOWN: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 | 固定1.3/1.5同一资源loadout，捕获实际system prompt并逐段对账；不凭英文changelog推定移动行为。 |
| coding-agent-018 | P2 / C1 | UNKNOWN: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 | 在独立managed-install测试替身捕获npm ci argv，断言不含min-release-age；不得跑真实安装更新。 |
| coding-agent-020 | P1 / C1（受控URL路径）/用户授权服务（外部）/C3-W6（回调页面） | FACT_PARTIAL: 既有受控URL拒绝、auto/dcr/旧client路径保留，C1输入1894清单复核成功；本轮没有擅自执行外部授权。 | 外部缺明确授权服务URL/metadata、账户同意、可达回调以及可调用的受保护工具；不索取API key。; 仍缺Radius browser/device URL及Copilot/Kimi/Meta各真实OAuth入口的scheme组合调用；MCP旧受控URL拒绝不能替代这些入口。 |
| coding-agent-023 | P1 / C1 | UNKNOWN: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 | 从固定官方glob安全回归取放大模式，在隔离进程设超时运行实际matcher，记录匹配值及资源界限。 |
| coding-agent-030 | P1 / C3 / W6-A（设备）；C1（POSIX宿主） | FACT_PARTIAL: Windows宿主timeout和abort均实际终止返回；记录运行平台与耗时。 | Android/Linux忽略SIGTERM的子进程在约5秒后SIGKILL、进程组/后代零残留；Windows信号行为不能替代。 |
| coding-agent-031 | P2 / C1 | UNKNOWN: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 | 自建symlink agent目录、本地npm替身；实际install/remove两轮，比较lock嵌套深度及npm cwd realpath。 |
| coding-agent-032 | P1 / C1（受控URL路径）/用户授权服务（外部）/C3-W6（回调页面） | FACT_PARTIAL: 既有受控URL拒绝、auto/dcr/旧client路径保留，C1输入1894清单复核成功；本轮没有擅自执行外部授权。 | 外部缺明确授权服务URL/metadata、账户同意、可达回调以及可调用的受保护工具；不索取API key。; 仍缺Radius browser/device URL及Copilot/Kimi/Meta各真实OAuth入口的scheme组合调用；MCP旧受控URL拒绝不能替代这些入口。 |
| coding-agent-033 | P2 / C1 | UNKNOWN: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 | 在隔离工具下载入口注入ARM32 platform/arch；不得下载，捕获警告与包管理建议，确认无x64 URL请求。 |
| coding-agent-036 | P2 / C1 | UNKNOWN: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 | 真实引擎生成上千条隔离session后export_html并在离线浏览器加载，检查可见页与脚本错误，不只检查非空文件。 |
| coding-agent-037 | P1 / C1 | UNKNOWN: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 | 在真实session包含initial system/tools与reload变更后export_html，逐项读取导出JSON并检查显示。 |
| coding-agent-038 | P2 / C1 / macOS执行者 | UNKNOWN: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 | macOS专用进程组脚本long_step;next_step，abort后next_step哨兵不得存在；Windows结果不适用。 |
| coding-agent-039 | P1 / C1 / C3（像素） | FACT_PARTIAL: 此前两版162次流式保持；本轮只补独立代理/pi-messages入口及真实多工具归并；500KiB终稿结构无内部字段。 R3: Bedrock加密reasoning合为AQID、参数终稿/partial/internal fields正确；资源计数见summary。 | 其他provider全部流状态与完整资源界限尚未逐项覆盖；Flutter渲染性能/像素归C3。 |
| coding-agent-043 | P1 / C1 | FACT_PARTIAL: 旧日志固定精确版本六包、offline启动加载命令并复读包hash，满足固定离线缓存子项。 | 本地registry unpinned自动刷新/失败缓存、git branch与commit区别未执行；固定精确版本离线启动不能关闭刷新逻辑。 |
| coding-agent-044 | P1 / C1 | FACT_PARTIAL: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 R3: trust读取匹配；尚不能由此推出skills/resume/package remove。 | 真实资源加载的user/project skills去重、跨大小写resume选择和package remove路径未执行。 |
| coding-agent-047 | P2 / C1 | UNKNOWN: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 | 只读构造PNPM_HOME wrapper安装判定，实际update错误输出不得误称global pnpm。 |
| coding-agent-052 | P2 / C1 | UNKNOWN: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 | Windows独立安装替身故障注入git clean失败，确认警告、后续依赖安装及下次清理；不操作共享包。 |
| coding-agent-055 | P2 / C1 | UNKNOWN: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 | 本地registry元数据旧版本返回，实际update --extensions捕获installed/expected警告，不称成功升级。 |
| coding-agent-056 | P2 / C1 | UNKNOWN: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 | 只含validation warning而无同名skill，实际资源加载输出标签Skill warnings。 |
| coding-agent-057 | P1 / C1 | UNKNOWN: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 | 真实codemode describeTool与请求描述：object union字段/判别式摘要，多行类型指向完整声明。 |
| coding-agent-059 | P2 / C1 | UNKNOWN: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 | 只删除自建空cwd后从同进程启动实际CLI，捕获可读change-directory提示与非uv_cwd堆栈边界。 |
| coding-agent-063 | P2 / C1 | UNKNOWN: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 | 本地npm替身或离线registry调用install/remove捕获argv及输出，audit/fund建议不出现。 |
| coding-agent-070 | P1 / C1 | UNKNOWN: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 | 本地缺包配置启动记录warning、reload重试；显式install独立非零退出。原离线固定包结果不关闭缺包分支。 |
| coding-agent-071 | P2 / C1 | UNKNOWN: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 | 固定todo示例通过真实extension loader发非法参数，验证错误渲染；Flutter不调用TUI的边界另查源码。 |
| coding-agent-072 | P2 / C1 | UNKNOWN: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 | 固定candidate lock与示例包版本逐项核对undici8.12.3/Gondolin0.14.0；不把App未使用示例当全闭包通过。 |
| coding-agent-086 | P1 / C1 | FACT_PARTIAL: 5个固定K3.1模型各由真实适配器产生签名thinking作为历史，再分别low/high/max实际complete，思考保留且late_tool声明；Kimi Coding与Moonshot对应价格相等。 | k3-256k目录快照已保存，但其K3数值未独立对照固定官方定价断言；不以K3.1价格相等关闭该子项。 |
| coding-agent-091 | P1 / C1 | FACT_PARTIAL: 本行pi-messages非法index子项有12案真实适配器证据。 | 终端标题控制字符注入子项未执行；先查实际移动消费者；不能由pi-messages子项闭整行。 |
| coding-agent-096 | P2 / C1 | UNKNOWN: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 | 查固定引擎examples与依赖树确认移除sandbox并记录替代文档；App源码无直接调用需限定搜索范围。 |
| coding-agent-098 | P2 / C1 / C4 | UNKNOWN: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 | 实际models.schema和生成参考文档provider/model/override/compat字段逐项对齐；App SettingsManager保留未知键单独已验证。 |
| coding-agent-107 | P1 / C1 | FACT_PARTIAL: 实际AgentSession before_provider_headers看不到OpenRouter归属头；设置null去掉最终头；无session默认归属由身份测试另覆盖。 | Cloudflare和GitHub工具下载release-check详细User-Agent发送路径尚未逐项捕获；NIM/OpenCode扩展hook组合未执行。 |
| coding-agent-115 | P2 / C1 / C4 | FACT_PARTIAL: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 R3: 指定provider/model字段带说明，产物与固定官方相同。models/modelOverrides容器、input/cost等不均有直接description，不宣称每字段均有编辑器提示。 | 需定义并验证所有目标编辑器提示字段（含容器和$ref跟随）的范围；本轮仅核验列出的非空说明字段与固定官方字节。 |
| coding-agent-116 | P2 / C1 | UNKNOWN: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 | 只在独立managed-install标记加入BOM，实际解析/update preflight不触更新；普通/BOM结果一致。 |
| coding-agent-117 | P2 / C1 | UNKNOWN: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 | 真实HTML export包含CJK标点旁粗斜体，在离线浏览器验证样式，不能用FlutterMarkdown代替。 |
| coding-agent-124 | P1 / C1 | FACT_PARTIAL: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 R3: split multi-turn实际0/1/1，split单turn历史空实际0/0/1；所有summary请求含指令。 | 上次压缩已存在，且此后唯一新增内容恰为当前split turn的专门边界尚未生成；不能由无previousSummary的单turn代替。 |
| coding-agent-134 | P1 / C1 | FACT_PARTIAL: 沿用C1-v1已捕获的指定真实适配器/调用证据；本轮不重复已充分通过的请求。 | 已保存OpenAI additional_tools移除/再加载前缀；真实tool_search及Kimi tool messages在remove/redeclare后一次改写与随后稳定锚点尚未执行。 |
| ai-005 | P2 / C1 / C3 | UNKNOWN: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 | 先查实际device_code消费者，分别false/default两字段消费断言；App未支持交互OAuth不能声称新增支持。 |
| ai-014 | P1 / C1 / C3（像素） | FACT_PARTIAL: 此前两版162次流式保持；本轮只补独立代理/pi-messages入口及真实多工具归并；500KiB终稿结构无内部字段。 R3: Bedrock加密reasoning合为AQID、参数终稿/partial/internal fields正确；资源计数见summary。 | 其他provider全部流状态与完整资源界限尚未逐项覆盖；Flutter渲染性能/像素归C3。 |
| ai-016 | P1 / C1 | UNKNOWN: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 | 四种有界错误实际入口做独立进程GC/堆保留检查；500字符长度不证明原大字符串已释放。 |
| ai-017 | P1 / C1 | FACT_PARTIAL: 5个固定K3.1模型各由真实适配器产生签名thinking作为历史，再分别low/high/max实际complete，思考保留且late_tool声明；Kimi Coding与Moonshot对应价格相等。 | k3-256k目录快照已保存，但其K3数值未独立对照固定官方定价断言；不以K3.1价格相等关闭该子项。 |
| ai-018 | P1 / C1（受控URL路径）/用户授权服务（外部）/C3-W6（回调页面） | FACT_PARTIAL: 既有受控URL拒绝、auto/dcr/旧client路径保留，C1输入1894清单复核成功；本轮没有擅自执行外部授权。 | 外部缺明确授权服务URL/metadata、账户同意、可达回调以及可调用的受保护工具；不索取API key。; 仍缺Radius browser/device URL及Copilot/Kimi/Meta各真实OAuth入口的scheme组合调用；MCP旧受控URL拒绝不能替代这些入口。 |
| ai-020 | P1 / C1 / C3 | UNKNOWN: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 | 隔离pi-ai CLI假auth写入，在POSIX stat0600；WindowsACL不能声称POSIX mode通过。 |
| ai-035 | P1 / C1 | FACT_PARTIAL: 分类器与pi-messages真实发送头及身份头有证据；保留每案实际headers。 | Bedrock和OpenRouter image-generation实际请求User-Agent未在R2执行；不能由文本请求推定。 |
| ai-037 | P1 / C1 | FACT_PARTIAL: 官方前7个参数化用例接真实Models/Telemetry实现：request/poll、parent span、content-free字段/metrics、provider_error500上限与aborted ok；测试provider只生成合法事件序列。 | 其余setup失败、非scalar reasoning、交错计数、metrics instrument缓存与内存保留断言尚未执行；不由这7案闭整份遥测规格。 |
| ai-038 | P1 / C1 | FACT_PARTIAL: 官方前7个参数化用例接真实Models/Telemetry实现：request/poll、parent span、content-free字段/metrics、provider_error500上限与aborted ok；测试provider只生成合法事件序列。 | 其余setup失败、非scalar reasoning、交错计数、metrics instrument缓存与内存保留断言尚未执行；不由这7案闭整份遥测规格。 |
| ai-051 | P1 / C1 | FACT_PARTIAL: 沿用C1-v1已捕获的指定真实适配器/调用证据；本轮不重复已充分通过的请求。 | 已保存OpenAI additional_tools移除/再加载前缀；真实tool_search及Kimi tool messages在remove/redeclare后一次改写与随后稳定锚点尚未执行。 |
| mcp-002 | P1 / C1（受控URL路径）/用户授权服务（外部）/C3-W6（回调页面） | FACT_PARTIAL: 既有受控URL拒绝、auto/dcr/旧client路径保留，C1输入1894清单复核成功；本轮没有擅自执行外部授权。 | 外部缺明确授权服务URL/metadata、账户同意、可达回调以及可调用的受保护工具；不索取API key。; 仍缺Radius browser/device URL及Copilot/Kimi/Meta各真实OAuth入口的scheme组合调用；MCP旧受控URL拒绝不能替代这些入口。 |
| mcp-003 | P1 / C1 | UNKNOWN: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 | 实际StreamableHTTP错误大body，记录excerpt边界并独立GC/堆保留验证，不以字符串长度推断内存释放。 |
| schema-001 | P1 / C1 | FACT_PARTIAL: 15种builder实际构造/check；draft7与2020-12基本实例在禁止eval/Function时编译；coerce只复制变化路径、无变化同一对象，无选项缺coerce/parse；166官方validator探针另执行。 | 已覆盖固定83样例、编译器16 builder及工具coercion；draft2020-12/7完整conformance与全部嵌套coerce边界尚未执行。 |
| schema-003 | P1 / C1 | FACT_PARTIAL: 15种builder实际构造/check；draft7与2020-12基本实例在禁止eval/Function时编译；coerce只复制变化路径、无变化同一对象，无选项缺coerce/parse；166官方validator探针另执行。 | 已覆盖固定83样例、编译器16 builder及工具coercion；draft2020-12/7完整conformance与全部嵌套coerce边界尚未执行。 |
| schema-007 | P2 / C1 | UNKNOWN: 本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。 | 固定bench依赖与机器，运行指定bench并保留每比较库版本/资源；本轮没有benchmark结论。 |

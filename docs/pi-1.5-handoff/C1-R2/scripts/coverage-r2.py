from run import *
import re,collections
rows=json.loads((OUT/'inputs/docs/pi-1.5-handoff/C1/COVERAGE-ROWS.json').read_text(encoding='utf8'))
w0=SHARED/'docs/pi-1.5-handoff/W0-F/pi-1.3-to-1.5-audit-2026-11-04.md'
text=w0.read_text(encoding='utf-8-sig');allids=re.findall(r'^\| ((?:coding-agent|ai|agent|mcp|codemode|schema|tui|durable|chord|env|telemetry)-\d+)\b',text,re.M)
assert len(allids)==377,(len(allids),len(set(allids)))
assert len(rows)==134 and len({x['id'] for x in rows})==134
registry={}
def group(ids,status,evidence,hit,remaining,owner='C1',priority='P1'):
 for key in ids.split():
  assert key not in registry,key
  registry[key]=dict(status=status,evidence=evidence,conditionsHit=hit,remainingAssertions=remaining,owner=owner,priority=priority)
group('coding-agent-005 ai-001 ai-002 ai-003','FACT_PARTIAL',['schema-runtime/result.json','types/RESULT.json','upstream/packages/ai/test/validation-probes.test.ts'],'真实1.5 validateToolArguments执行固定上游探针；不是自写合并/分类；严格类型编译另存。',['补同一官方输入在1.3逐值对照；自注册Format.Set及plain/MCP工具执行次数未由这份新日志单独关闭。'])
group('coding-agent-016 agent-001 schema-004','FACT_PARTIAL',['types/RESULT.json','types/lock.json','logs/types-host.stdout','logs/types-schema.stdout'],'宿主兼容声明映射下Static/TSchema、StringEnum、AgentToolParams和createReadTool严格编译；SDK三个named type负例为TS2305。',['完整列举的TypeBox kinds（readonly/record/unsafe等）及prepareArguments/outputSchema的全部推导尚未穷举；六包真实消费者的全量编译仍需逐包，不以模块导入代替。'])
group('coding-agent-007 coding-agent-068 coding-agent-069','FACT_LOCAL',['exec-r2/summary.json','logs/exec-r2.command.json'],'真实扩展工厂获得pi.exec；10字节联合stdout/stderr上限、跨字节中文/emoji、ENOENT均实际执行并断言。',[])
group('coding-agent-029','FACT_PARTIAL',['exec-r2/combined-cap.json','engine150 source hash: FINAL-engine150.json'],'显式maxBuffer溢出确实truncated且非零；源码默认上限min(256MiB,MAX_STRING_LENGTH)。',['默认上限巨大输出未执行；需在独立有内存预算进程实际越过默认上限并确认子进程终止，不能由显式10字节用例推定。'])
group('coding-agent-030','FACT_PARTIAL',['exec-r2/timeout.json','exec-r2/abort.json'],'Windows宿主timeout和abort均实际终止返回；记录运行平台与耗时。',['Android/Linux忽略SIGTERM的子进程在约5秒后SIGKILL、进程组/后代零残留；Windows信号行为不能替代。'],'C3 / W6-A（设备）；C1（POSIX宿主）')
group('coding-agent-054','FACT_LOCAL',['photo-pipeline/result.json','photo-pipeline/independent-decode.json','public-images/SOURCES.json'],'授权自然全景照片实际resizeImage；Pillow独立读MIME、尺寸、像素模式；透明PNG原样RGBA、缩放选JPEG丢alpha的边界明确。',[])
group('coding-agent-073 ai-025','FACT_LOCAL',['protocol-r2-v2/reported-cost-*.result.json','classifier-catalog-r2-v2/actual-reported-cost-components.json'],'Completions和Anthropic各normal/BYOK真实complete；total=.12且totalFromProvider=true，BYOK=.02+.1；每项component实测值对照catalog估算。',[])
group('coding-agent-074 ai-026','FACT_LOCAL',['protocol-r2-v2/endpoint-*.frozen.json','protocol-r2-v2/endpoint-*.result.json'],'Zen5个实际API与Go目录中4个API分别真实complete/classify；捕获协议专属URL；Go目录没有SystemOne，不伪造条目。',[])
group('coding-agent-084 ai-012','FACT_LOCAL',['protocol-r2-v1/claude-system-empty.result.json','protocol-r2-v1/claude-system-foreign-thinking.result.json','logs/protocol-r2-v1.command.json'],'v1在后续Kimi测试失败之前已完成本两案断言：mid-conversation system update后的空assistant与外模型纯thinking不导致system错位；完整body留存。',[])
group('coding-agent-085 ai-013','FACT_LOCAL',['protocol-r2-v1/claude-effort-*.result.json'],'low/medium/high分别实际Anthropic complete；top-level effort固定low且消息内effort正确；不声称真实组织账号接受。',[])
group('coding-agent-086 ai-017','FACT_PARTIAL',['protocol-r2-v2/*k3.1*.frozen.json','protocol-r2-v2/*k3.1*.result.json','classifier-catalog-r2-v2/catalog.json'],'5个固定K3.1模型各由真实适配器产生签名thinking作为历史，再分别low/high/max实际complete，思考保留且late_tool声明；Kimi Coding与Moonshot对应价格相等。',['k3-256k目录快照已保存，但其K3数值未独立对照固定官方定价断言；不以K3.1价格相等关闭该子项。'])
group('coding-agent-090 ai-024','FACT_LOCAL',['protocol-r2-v1/*alias*.result.json','protocol-r2-v2/reported-cost-anthropic-*.result.json'],'实际OpenRouter最新Claude alias选择Anthropic API，先前签名thinking在tool历史后保留；费用案独立走同API。',[])
group('ai-019','FACT_LOCAL',['proxy-r2-v2/summary.json','proxy-r2-v2/invalid-*.json'],'真实pi-messages适配器分别处理start/delta中的__proto__、巨数、负数、小数、数字字符串、null；12案各1次发送并以error拒绝，无稀疏大数组。',[])
group('agent-002','FACT_LOCAL',['proxy-r2-v2/proxy.json','logs/proxy-r2-v2.command.json'],'真实streamProxy处理512000字节内容/16001余delta；参数长度单调、终稿相同，content block不携带内部解析字段，terminal namespace保留。',[])
group('coding-agent-039 ai-014','FACT_PARTIAL',['proxy-r2-v2/proxy.json','proxy-r2-v2/pi-messages.json','multi-v2/*.rpc.jsonl','../C1/a/','../C1/a-v2/'],'此前两版162次流式保持；本轮只补独立代理/pi-messages入口及真实多工具归并；500KiB终稿结构无内部字段。',['每个provider全部流状态（含Bedrock加密reasoning）与grammar线性资源界限未逐项覆盖；Flutter性能/像素另需C3，不用终端缓存推定。'],'C1 / C3（像素）')
group('coding-agent-002','FACT_PARTIAL',['multi-v2/','logs/multi-final.stdout','../C1/a/'],'Flutter真实ChatReducer多工具卡片归属/覆盖/终态检查；既有大参数证据复用。',['真实Flutter渲染速度、Markdown/高亮缓存性能未测；不能由reducer纯逻辑结果宣称页面提速。'],'C3')
group('coding-agent-091','FACT_PARTIAL',['proxy-r2-v2/invalid-*.json'],'本行pi-messages非法index子项有12案真实适配器证据。',['终端标题控制字符注入子项未执行；先查实际移动消费者；不能由pi-messages子项闭整行。'])
group('coding-agent-097 coding-agent-103 ai-041 ai-042','FACT_PARTIAL',['protocol-r2-v2/classifier-*.result.json','classifier-config-r2/provider-compat-jpeg.result.json','classifier-config-r2/extension-compat-jpeg.result.json','classifier-config-r2/invalid-mime.json'],'6个目录分类器PNG实际Models.classify，显式compat和缺省fallback各1；JPEG、全局compat、扩展compat及非法MIME零发送另测，逐服务wire form和opt-in头断言。',['codemode models.classify入口仍需同图实际执行；本轮直接Models路径不能冒充codemode路径；无真实厂商图像准确率结论。'])
group('coding-agent-104','FACT_LOCAL',['classifier-config-r2/models.json','classifier-config-r2/provider-compat-jpeg.result.json','classifier-config-r2/extension-compat-jpeg.result.json','logs/classifier-catalog-r2-v2.command.json'],'真实ModelRuntime读取models.json provider compat改为images+无opt-in；扩展注册模型override为assets+opt-in，两次classify捕获不同wire；v1失败发生在后续错误选Clef做Flash价格断言，原成功请求保留。',[])
group('ai-043','FACT_LOCAL',['protocol-r2-v2/classifier-cloudflare-workers-ai-@cf_cloudflare_clef-omni-false.result.json','protocol-r2-v2/classifier-cloudflare-workers-ai-typesafe_jev-1.14.0-false.result.json'],'两条新增目录条目分别取得真实classifier模型并实际调用，不误当chat。',[])
group('coding-agent-135 ai-045','FACT_LOCAL',['classifier-catalog-r2-v2/catalog.json','logs/classifier-catalog-r2-v2.command.json'],'精确Clef Flash条目input=.038/context24576、Jev=.042；原错误选Clef(.24)的断言失败保留，不归因产品。',[])
group('ai-034 ai-036','FACT_LOCAL',['identity-r2/result.json','upstream/packages/ai/test/identity.test.ts'],'11个固定官方用例执行真实API；identity层级、formatUserAgent、自定义OpenRouter/NIM/OpenCode归属头和custom OpenCode session头均实际捕获。',[])
group('agent-003','FACT_PARTIAL',['identity-r2/result.json','header-hook-r2/summary.json'],'Models identity与实际AgentSession默认identity请求均经过真实调用。',['AgentOptions.identity与Agent.identity运行中赋值的自定义覆盖尚未直接通过Agent loop执行。'])
group('coding-agent-107','FACT_PARTIAL',['header-hook-r2/normal.json','header-hook-r2/remove.json','identity-r2/result.json'],'实际AgentSession before_provider_headers看不到OpenRouter归属头；设置null去掉最终头；无session默认归属由身份测试另覆盖。',['Cloudflare和GitHub工具下载release-check详细User-Agent发送路径尚未逐项捕获；NIM/OpenCode扩展hook组合未执行。'])
group('ai-035','FACT_PARTIAL',['proxy-r2-v2/pi-messages.json','protocol-r2-v2/classifier-*.result.json','identity-r2/result.json'],'分类器与pi-messages真实发送头及身份头有证据；保留每案实际headers。',['Bedrock和OpenRouter image-generation实际请求User-Agent未在R2执行；不能由文本请求推定。'])
group('ai-037 ai-038','FACT_PARTIAL',['telemetry-r2/result.json','upstream/packages/ai/test/telemetry.test.ts'],'官方前7个参数化用例接真实Models/Telemetry实现：request/poll、parent span、content-free字段/metrics、provider_error500上限与aborted ok；测试provider只生成合法事件序列。',['其余setup失败、非scalar reasoning、交错计数、metrics instrument缓存与内存保留断言尚未执行；不由这7案闭整份遥测规格。'])
group('ai-050','FACT_LOCAL',['numeric-r2/','../C1/q-more/q-numeric-id.json'],'真实AgentSession maxRetries=1：400含5242880 bytes与864503000各1次终态error；既有req_011CU503xyz另保留，非只数一个数字ID。',[])
group('coding-agent-133','FACT_PARTIAL',['numeric-r2/','../C1/q-errors/','../C1/q-vertex/result.json'],'数字误匹配新增两个真调用；既有gateway、proxy断流、Vertex token=2/model=1证据按各自子项沿用。',['真实外部OAuth不在受控刷新证据内；适配器型号/所有错误样式完整范围仍按旧行保留，不宣称全厂商兼容。'])
group('coding-agent-123','FACT_PARTIAL',['settings-manager-final-v2/','../C1/f-config/bom.json','../C1/c-http/'],'App真实SettingsManager plain/BOM mcp读取、合法写回/字段保留/拒绝写入已实测；引擎BOM读沿用旧证据。',['引擎pi mcp add/remove在BOM配置实际调用子项需独立保留；不能由App写回关闭CLI增删。'])
group('coding-agent-020 coding-agent-032 mcp-002 ai-018','FACT_PARTIAL',['../C1/oauth/','../C1/c-http/','../C1/c-v3/'],'既有受控URL拒绝、auto/dcr/旧client路径保留，C1输入1894清单复核成功；本轮没有擅自执行外部授权。',['真实已授权服务地址/metadata、账户同意、回调到达和token访问受保护工具四项缺失；另按各provider实际OAuth入口补样式，不以注册/字符串校验冒充授权完成。'],'C1（受控补测） / leader（外部授权材料）')
# R2 late evidence, read from the actual archived calls, not repeated suites.
for key in ['coding-agent-005','ai-001','ai-002','ai-003']:
 registry[key]['evidence']+=['schema-paired-r2-v2/130.json','schema-paired-r2-v2/150.json','custom-format-r2-v2/result.json']
 registry[key]['conditionsHit']+=' 同一83个官方输入逐值跑1.3/1.5；另以各引擎自身TypeBox Format注册并记录回调，1.3执行回调拒绝、1.5不执行回调；Void/字段名/additionalProperties另留成对结果。'
 registry[key]['remainingAssertions']=['真实plain/MCP工具调用执行次数与错误传播仍需按宿主工具入口核对；本轮直接validate调用不冒充工具实际执行。']
for key in ['coding-agent-097','coding-agent-103','ai-041','ai-042']:
 registry[key]['evidence']+=['codemode-classifier-r2/summary.json','codemode-classifier-r2/*-frozen.json','codemode-classifier-r2/*-classifier-transport.json']
 registry[key]['conditionsHit']+=' 本轮另经真实codemode tools.read读取JPEG，三服务族各1次classifier请求并回显图片及0.9结果；不是直接SDK返回值冒充codemode。'
 registry[key]['status']='FACT_LOCAL';registry[key]['remainingAssertions']=[]
group('schema-005 schema-006','FACT_LOCAL',['schema-options-r2/result.json','logs/schema-options-r2.command.json'],'直接compile的默认throw/unresolvedRefs:reject以及只在悬空位置拒绝、url/json-pointer-uri-fragment有效/无效与未启用formats注解行为均实际断言。',[])
group('schema-001 schema-002 schema-003','FACT_PARTIAL',['schema-options-r2/result.json','schema-runtime/result.json','types/RESULT.json'],'15种builder实际构造/check；draft7与2020-12基本实例在禁止eval/Function时编译；coerce只复制变化路径、无变化同一对象，无选项缺coerce/parse；166官方validator探针另执行。',['底层draft完整conformance与builder全部静态类型推导尚未穷举；本轮记录的运行/编译样例已通过，不泛化为全部JSON Schema规范通过。'])
group('coding-agent-024','FACT_LOCAL',['../C1/f/trust-150-result.json','../C1/f/trust-150.jsonl','../C1/f/trust-130-result.json'],'回源旧原始记录：仅AGENTS资源目录、trust.json保存false，1.5两次独立启动ctx.isProjectTrusted均false；两版结果保留，不重复实验。',[])
group('coding-agent-043','FACT_PARTIAL',['../C1/f-v2/result.json','../C1/f/fixed-packages.json'],'旧日志固定精确版本六包、offline启动加载命令并复读包hash，满足固定离线缓存子项。',['本地registry unpinned自动刷新/失败缓存、git branch与commit区别未执行；固定精确版本离线启动不能关闭刷新逻辑。'])
group('coding-agent-100 coding-agent-121','FACT_PARTIAL',['../C1/c-v3/three-codemode.json','../C1/c-v3/cancel-codemode.json','../C1/c-v3/post-cancel.json'],'回源既有真实codemode三500ms任务：三者成功，前两约0.6秒第三约1.1秒；取消后idle且下一任务成功。时序支持排队推断，但没有worker内部审计。',['MAX_WORKERS调大和60秒无空闲超时未覆盖；独立worker开始/释放事件用于直接断言队列深度，不能只由总耗时断言内部调度。'])
# Existing partial evidence remains partial, with original per-row references and exact residual from original source.
for x in rows:
 if x['id'] not in registry and x['status']=='FACT_PARTIAL':
  group(x['id'],'FACT_PARTIAL',['../C1/'+p.strip() for p in x['evidence'].split(';')], '沿用C1-v1已捕获的指定真实适配器/调用证据；本轮不重复已充分通过的请求。', ['逐行尚缺：'+re.sub(r'\[原文\].*','',x['requirement']).strip()+'；须对照原始日志中每个子断言，不由族内其他行通过推定整行。'])
# Explicit remaining plans; each keeps its verbatim W0 assertion below.
plans={
'coding-agent-003':('C1','P2','只读定位App资产安装入口及引擎update-command解析；以本地release metadata和无副作用wrapper替身断言环境变量/全局setting优先级，不执行真实自更新。'),
'coding-agent-009':('C1','P2','用本地新release metadata触发pi update wrapper；捕获packageName/version/installSpec三占位实际展开，不安装包。'),
'coding-agent-017':('C1','P2','固定1.3/1.5同一资源loadout，捕获实际system prompt并逐段对账；不凭英文changelog推定移动行为。'),
'coding-agent-018':('C1','P2','在独立managed-install测试替身捕获npm ci argv，断言不含min-release-age；不得跑真实安装更新。'),
'coding-agent-023':('C1','P1','从固定官方glob安全回归取放大模式，在隔离进程设超时运行实际matcher，记录匹配值及资源界限。'),
'coding-agent-024':('C1','P1','原C1 f-v2/result.json有持久不信任证据；复核原始trust.json重启结果与仅AGENTS目录条件后补行级断言。'),
'coding-agent-028':('C1','P1','真实扩展反序setActiveTools后捕获两次请求，旧工具顺序不变、新工具追加，system update不重复。'),
'coding-agent-031':('C1','P2','自建symlink agent目录、本地npm替身；实际install/remove两轮，比较lock嵌套深度及npm cwd realpath。'),
'coding-agent-033':('C1','P2','在隔离工具下载入口注入ARM32 platform/arch；不得下载，捕获警告与包管理建议，确认无x64 URL请求。'),
'coding-agent-036':('C1','P2','真实引擎生成上千条隔离session后export_html并在离线浏览器加载，检查可见页与脚本错误，不只检查非空文件。'),
'coding-agent-037':('C1','P1','在真实session包含initial system/tools与reload变更后export_html，逐项读取导出JSON并检查显示。'),
'coding-agent-038':('C1 / macOS执行者','P2','macOS专用进程组脚本long_step;next_step，abort后next_step哨兵不得存在；Windows结果不适用。'),
'coding-agent-043':('C1','P1','原C1 f-v2固定离线扩展证据先回源；补本地registry unpinned升级与失败缓存、git branch/commit区别，禁止真实npm更新。'),
'coding-agent-044':('C1','P1','Windows自建两种drive大小写cwd/home，实际资源加载/trust/resume/remove分别复核；不以单路径normalize函数关闭。'),
'coding-agent-045':('C1','P2','实际路径显示入口以home与home2相邻路径输入，断言只有home后代缩写~；保留路径函数调用输出。'),
'coding-agent-046':('C1','P1','本地假server分别全局/项目运行mcp login/logout -l及未知参数、近似server名；不得触真实OAuth。'),
'coding-agent-047':('C1','P2','只读构造PNPM_HOME wrapper安装判定，实际update错误输出不得误称global pnpm。'),
'coding-agent-050':('C1','P1','固定peekaboo同名/描述噪声及长instructions，真实tool_search与codemode searchTools分别排名断言。'),
'coding-agent-051':('C1','P1','中文/日文/泰文/café组合等价语料，真实searchTools/tool_search逐种命中目标；不以ASCII样本关闭。'),
'coding-agent-052':('C1','P2','Windows独立安装替身故障注入git clean失败，确认警告、后续依赖安装及下次清理；不操作共享包。'),
'coding-agent-055':('C1','P2','本地registry元数据旧版本返回，实际update --extensions捕获installed/expected警告，不称成功升级。'),
'coding-agent-056':('C1','P2','只含validation warning而无同名skill，实际资源加载输出标签Skill warnings。'),
'coding-agent-057':('C1','P1','真实codemode describeTool与请求描述：object union字段/判别式摘要，多行类型指向完整声明。'),
'coding-agent-059':('C1','P2','只删除自建空cwd后从同进程启动实际CLI，捕获可读change-directory提示与非uv_cwd堆栈边界。'),
'coding-agent-060':('C1','P1','自建会话文件故障注入write失败，断言内存leaf/entries不前进且下一parent仍可读；本轮history重启不替代写失败实验。'),
'coding-agent-063':('C1','P2','本地npm替身或离线registry调用install/remove捕获argv及输出，audit/fund建议不出现。'),
'coding-agent-065':('C1','P1','自建lone CR文件，真实grep工具对照rg行号，context行不偏移。'),
'coding-agent-067':('C1','P2','真实fork隔离大session，通过故障/计数型文件操作观察句柄次数及父链完整，不用耗时单项推断。'),
'coding-agent-070':('C1','P1','本地缺包配置启动记录warning、reload重试；显式install独立非零退出。原离线固定包结果不关闭缺包分支。'),
'coding-agent-071':('C1','P2','固定todo示例通过真实extension loader发非法参数，验证错误渲染；Flutter不调用TUI的边界另查源码。'),
'coding-agent-072':('C1','P2','固定candidate lock与示例包版本逐项核对undici8.12.3/Gondolin0.14.0；不把App未使用示例当全闭包通过。'),
'coding-agent-096':('C1','P2','查固定引擎examples与依赖树确认移除sandbox并记录替代文档；App源码无直接调用需限定搜索范围。'),
'coding-agent-098':('C1 / C4','P2','实际models.schema和生成参考文档provider/model/override/compat字段逐项对齐；App SettingsManager保留未知键单独已验证。'),
'coding-agent-100':('C1','P1','实际codemode同时3脚本：2占worker第三排队，释放后完成；另取消/60秒超时及MAX_WORKERS；不启动agent协作者。'),
'coding-agent-102':('C1 / C4','P2','生成的Models Configuration参考每个字段与固定schema对照，新增字段描述完整。'),
'coding-agent-115':('C1 / C4','P2','读取ModelsJsonSchemas provider/model各properties描述，核验models.schema.json相同提示；不由兼容配置调用推断。'),
'coding-agent-116':('C1','P2','只在独立managed-install标记加入BOM，实际解析/update preflight不触更新；普通/BOM结果一致。'),
'coding-agent-117':('C1','P2','真实HTML export包含CJK标点旁粗斜体，在离线浏览器验证样式，不能用FlutterMarkdown代替。'),
'coding-agent-121':('C1','P1','同coding-agent-100共享真实3任务worker实验时分别断言60秒等待和环境变量提高限额；当前未执行。'),
'coding-agent-122':('C1','P1','原C1六包host loader证据回源确认pi-ai/models与clampThinkingLevel实际执行，再做逐行映射；独立SDK入口单列。'),
'coding-agent-124':('C1','P1','真实split compact(customInstructions=W0-COMPACT)捕获前缀摘要请求标记；已有四案未断言customInstructions，不能代用。'),
'coding-agent-126':('C1','P1','真实输出limit截断toolcall后恢复，再一次request，断言被略toolcall和其toolResult均不发送。'),
'coding-agent-127':('C1','P1','设置自建RIPGREP_CONFIG_PATH --fixed-strings配置，实际grep regex仍命中，记录argv --no-config。'),
'ai-005':('C1 / C3','P2','先查实际device_code消费者，分别false/default两字段消费断言；App未支持交互OAuth不能声称新增支持。'),
'ai-006':('C1','P1','真实StreamingJsonParser/ToolCallArgumentsStream append变更JsonChange与已返回snapshot不可变单独断言；大参数终稿相等不证明snapshot不变。'),
'ai-010':('C1','P1','直接实际faux provider partial工具参数长度增长；本地OpenAI faux/SSE不能冒充faux provider实现覆盖。'),
'ai-015':('C1','P1','实际grammar/customInput路径append+close，跨分片最终内容相等且资源线性；普通function工具不覆盖grammar。'),
'ai-016':('C1','P1','四种有界错误实际入口做独立进程GC/堆保留检查；500字符长度不证明原大字符串已释放。'),
'ai-020':('C1 / C3','P1','隔离pi-ai CLI假auth写入，在POSIX stat0600；WindowsACL不能声称POSIX mode通过。'),
'mcp-001':('C1','P2','真实MCP schema echo通过AgentTool普通JSON包装而非Type.Unsafe，编译+执行输入转换；README变更不等于全部SDK调用。'),
'mcp-003':('C1','P1','实际StreamableHTTP错误大body，记录excerpt边界并独立GC/堆保留验证，不以字符串长度推断内存释放。'),
'codemode-001':('C1','P2','固定README schema示例实际类型编译+codemode工具执行，不把schema单包编译当README已跑。'),
'schema-001':('C1','P1','真实compile对draft7/2020-12本地conformance，check typeguard/errors JSONPointer；禁eval检查与formats入口独立。'),
'schema-002':('C1','P1','types/schema.ts已编译核心builders；补全部str/num/int/bool/nul/unknown/lit/oneOf/obj/opt/arr/tuple/map/union/nullable/bytes静态+运行断言。'),
'schema-003':('C1','P1','schema-runtime已有转换探针；补coerce structural-sharing不变返回原对象、无选项没有coerce/parse两个分支。'),
'schema-005':('C1','P1','已有validation悬空ref位置拒绝；再直接compile unresolvedRefs:reject与默认throw对照，不能由上层validate等同底层全选项。'),
'schema-006':('C1','P1','真实formats子入口url/json-pointer-uri-fragment有效与无效样本对照，TypeBox Format.Set不替代。'),
'schema-007':('C1','P2','固定bench依赖与机器，运行指定bench并保留每比较库版本/资源；本轮没有benchmark结论。')}
for x in rows:
 if x['id'] in registry:continue
 assert x['id'] in plans,x['id']
 owner,priority,plan=plans[x['id']]
 old='' # Prior prose is preserved in inputs; unknown status must not invent a path.
 status='UNKNOWN'
 registry[x['id']]=dict(status=status,evidence=[old] if old else [],conditionsHit='本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。',remainingAssertions=[plan],owner=owner,priority=priority)
# Record read-only source boundaries, without claiming absent consumers based on a name.
result=[]
for x in rows:
 assert x['id'] in allids
 entry={**x,**registry[x['id']]}
 entry['priorStatus']=x['status'];entry['w0Source']={'path':w0.relative_to(SHARED).as_posix(),'sha256':digest(w0),'line':x['line']}
 entry['requiredAssertionsVerbatim']=re.sub(r'\[原文\].*','',x['requirement']).strip()
 entry['experimentThisRound']=entry['conditionsHit'] if entry['status']!='UNKNOWN' else entry['remainingAssertions'][0]
 entry['closure']=('已满足本行所列本地受控断言；不代表真实供应商接受、设备像素或C1整体通过。' if not entry['remainingAssertions'] else '关闭前必须取得：'+'；'.join(entry['remainingAssertions']))
 result.append(entry)
save('COVERAGE-ROWS.json',result)
counts=dict(collections.Counter(x['status'] for x in result));save('COVERAGE-SCOPE.json',{'w0Changes':len(allids),'c1Subset':len(result),'prior':{'FACT_PARTIAL':25,'UNKNOWN':109},'now':counts,'wholeC1Closed':False})
lines=['# C1-R2 逐行覆盖表','','**FACT**：W0固定原文377条变更；此表仅追踪C1既定134行。旧25个FACT_PARTIAL不是25行完整通过。完整原文、输入SHA、优先级、负责方与关闭条件在COVERAGE-ROWS.json。','', '**FACT**：本轮状态统计 '+json.dumps(counts,ensure_ascii=False)+'。FACT_LOCAL仅指原文对应本地受控断言；不代表正式发布通过。','','|要求|状态 / 优先级 / 负责方|已有证据与命中条件|仍缺断言 / 下一实验|','|---|---|---|---|']
for x in result:
 clean=lambda s:s.replace('|','\\|').replace('\n',' ')
 evidence='；'.join(x['evidence'])
 lines.append('|'+clean(x['id']+' / '+x['probe'])+'|'+clean(x['status']+' / '+x['priority']+' / '+x['owner'])+'|'+clean(evidence+'；'+x['conditionsHit'])+'|'+clean('；'.join(x['remainingAssertions']) or '本地断言已满足；外部与设备边界见专项')+'|')
(OUT/'COVERAGE.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
openlines=['# C1-R2 开放项','','**FACT**：C1未关闭。下列逐行未满足断言继续保留；Android承担方与外部授权材料单列，不能由文字交接视为关闭。','']
for x in result:
 if x['remainingAssertions']:openlines+=['- **UNKNOWN '+x['id']+' / '+x['priority']+' / '+x['owner']+'**：'+'；'.join(x['remainingAssertions'])+' 来源：W0-F:'+str(x['line'])+'；证据见COVERAGE-ROWS.json。']
openlines+=['','**UNKNOWN Android / C3、W6-A**：pending关联/单次完成/停止重启/旧代末帧隔离、实时partial文字图片可见、500KiB/abort/断流后新请求、6MiB输入限制/回显唯一/输出放大。关闭需最终候选源码、依赖、资产、APK与设备包名/截图尺寸及操作后截图对应证据；C3-INTERFACE.md给可运行夹具。','','**UNKNOWN 外部MCP OAuth / leader提供材料，C1验证**：缺已获授权service URL/metadata、可用账户同意、可达回调和token调用受保护工具。假token、DCR和state拒绝只关闭受控子项。不得索取API key。','','**FACT 历史范围**：history-r2实际重启读取未保存本轮partial文本，产品修复仅当前实时界面；若要求跨会话恢复须另定义上游持久化契约并补写盘/恢复，不把本轮归并写成历史已修复。']
(OUT/'OPEN-ITEMS.md').write_text('\n'.join(openlines)+'\n',encoding='utf8')
print(counts)

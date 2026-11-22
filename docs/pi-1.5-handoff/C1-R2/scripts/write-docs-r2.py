from run import *
ph={x['path']:x['sha256'] for x in json.loads((OUT/'PATCHES.json').read_text())}
save('VERSIONS.json',{'upstreamCommit':'f9a26365568127461c47a07a37dcb42c140a3ac5','rootHeadAtStart':'69ec483749f2139a548b6e2de4df968ca04e81b9','pipocketHeadAtStart':'7182ed947b97aba909dd39858d0ac0455b53262f','assetVersion':13,'piVersion':'1.5.0','piSha256':'65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c','w4v2Sha256':'ca4bd7757538cc703e4fe20c6f04582f612a0cd5b47909a8b536b3efecc09282','patches':ph,'compiler':'typescript@7.0.2/native-win32-x64@7.0.2','typebox':'1.3.27','declarations':'coding-agent/ai/agent-core/schema@1.5.0','C3AppliedToMainSuite':False})
shutil.copyfile(OUT/'images/alpha.png',OUT/'c3/image.png')
save('c3/models.fixture.json',{'providers':{'probe-c1-r2':{'baseUrl':'http://127.0.0.1:18765/v1','api':'openai-completions','apiKey':'C1-R2-FAKE-ONLY','models':[{'id':'c1-r2','name':'C1-R2 local faux (zero billing)','reasoning':False,'input':['text','image'],'cost':{'input':0,'output':0,'cacheRead':0,'cacheWrite':0},'contextWindow':128000,'maxTokens':4096}]}}})
docs={
'SETTINGS-MANAGER.md':'''# SettingsManager专项

**FACT**：产品SettingsManager没有修改；实际入口为SettingsManager.instance，沿用ConfigStore/EngineSetup/EngineService实现。测试只把现有PathProviderPlatform支持目录指向自建临时目录，没有重写合并器、没有新增依赖。新增显式入口files/app/test/host/settings_manager_host.dart，不进入默认Flutter测试发现。

**FACT**：plain/BOM两案最终命令与退出码见logs/settings-host-final-v2.command.json；逐步原始字节、损坏备份、恢复与operation.json在settings-manager-final-v2。auth.json全部由测试创建且只有假字段；未读/复制用户实际auth.json。

|真实调用与条件|FACT断言|
|---|---|
|read/writeSettings、setNested、setValue/删除、并发同文件修改|未知嵌套键/其他键保留；普通/BOM相同|
|MCP四枚举、toolExposure、别名、codemode|url/env/headers/未知字段保留；non-override写codemode删exposure，override-only保留显式codemode；空toolExposure删键|
|非法枚举/未知server/空pattern|拒绝且原字节不变|
|save/delete假credential及route/models|其他provider、headers、models数组/未知键保留；跨文件部分失败按真实CredentialPartialFailure断言，不伪称原子事务|
|settings/models/mcp/auth损坏与恢复|拒绝写回、保留损坏备份、恢复测试输入后再次修改成功|
|项目.pi四文件哨兵|每一步复读逐字节不变；不声称项目models被引擎支持|

**FACT**：C4责任产品文件本轮不改；读C4提示词时未发现C4交付目录。新增宿主测试与C3-R2 async_runs补丁无重叠。

**UNKNOWN**：Android设置页面点击、显示、落盘和恢复仍需C3/W6的最终APK/截图证据；宿主测试不替代页面验收。
''',
'TYPE-CHECK.md':'''# 类型与参数校验

**FACT**：固定上游f9a26365568127461c47a07a37dcb42c140a3ac5，官方root package固定TypeScript7.0.2。npm声明/编译器/native包metadata与tar已归档并校验SHA512 integrity；SHA256见types/lock.json和总清单。声明只补入独立types目录，未改运行包。

**FACT**：host.ts以真实extension compat view声明映射pi-ai，schema.ts实际编译；Static/TSchema、StringEnum、AgentToolParams、createReadTool用严格类型等式与负例避免退化成any。直接SDK三个named import负例为3条TS2305、预期退出1。skipLibCheck只跳第三方声明内部，样例保持strict。实际命令/结果见types/RESULT.json与logs/types-*。

**FACT**：schema-runtime把固定官方166探针接到真实1.5 validateToolArguments；schema-paired-r2-v2把83个相同输入跑真实1.3/1.5。custom-format-r2-v2分别注册各引擎自身TypeBox registry并记录回调，1.3调用拒绝、1.5不调用；Void/字段名/additionalProperties另成对。早稿注册到另一模块实例的结果留存，不作该注册行为证据。

**FACT**：schema-options-r2实际调用15种builder、基本draft7/2020-12、禁止eval/Function编译、coerce结构共享、无选项缺coerce/parse、悬空引用默认throw/可选reject、url与json-pointer-uri-fragment格式选项。

**UNKNOWN**：底层draft全量conformance、全部TypeBox kinds/prepareArguments/outputSchema推导、六包全部消费者类型编译仍未完成；旧host/独立SDK导入证据单列，不以类型擦除称兼容。
''',
'PROTOCOL.md':'''# 实际协议与图片证据

**FACT**：protocol-r2-v1的Claude空assistant/外模型thinking、effort三档、OpenRouter alias在后续Kimi手写历史失败前已断言；原失败保留。v2改由真实适配器先产生带签名thinking，五个Kimi模型各low/high/max真实complete，思考保留且late_tool声明正确。未把夹具失败当产品bug。

**FACT**：Completions/Anthropic各normal/BYOK四案真实complete：reported total=.12，BYOK=.02+.1，totalFromProvider=true；实际component另对照catalog估算。Zen五协议、Go目录四协议分别真实complete/classify捕获专属端点；Go无SystemOne目录条目，不造模型。全部发送层保留实际域名判断，不真实DNS/计费。

**FACT**：SystemOne六目录模型×显式compat/缺省fallback各一次真实classify，分别断言assets/images data URL/state image_url与opt-in头。全局models.json provider compat和extension compat另测；JPEG经真实resizeImage后由codemode tools.read→models.classify走三服务族，每族一次classifier发送并输出受控0.9与图；非法MIME零发送/error。不是厂商接受或识图准确率结论。

**FACT**：numeric-r2真实AgentSession maxRetries=1，400含5242880 bytes及864503000分别仅一次发送/error；旧request ID/gateway/Vertex刷新沿用原各自日志。proxy-r2-v2分别走真实streamProxy/pi-messages处理512000字节工具内容，检查增量/终稿/内部字段/namespace；非法索引12案各一次发送并拒绝。

**FACT**：identity-r2官方11案真实API及发送头；header-hook-r2真实AgentSession钩子不见归属头、null去掉最终头；telemetry-r2官方前七参数化案真实Models/Telemetry检查parent span、request/poll、无内容字段/usage/metrics、provider_error500字符上限、aborted ok。测试provider合法事件序列不冒充远端供应商。

**FACT**：compaction-r2-v2仅补新分支：阈值实际G/H/P=1/1/1，手动扩展替代0/0/0、取消0/0/0。源为C1真实引擎生成会话，原件前后hash相同；用户会话未访问。阈值usage由真实prompt产生10010 tokens再启用压缩；freeze记录leaf/model/settings/usage/prepare，observer记录实际split/history/prefix。初稿误期待无前缀，失败保留，按实际prepare条件复核。原四案不重跑，不把排除分支当验证。

**FACT**：public-images来源/许可/作者已归档；photo-pipeline真实resizeImage，Pillow只独立解码。自然图JPEG2000×899/392880B，小图512×230/32780B；透明PNG原样RGBA0..255，缩放/紧缩选择JPEG丢alpha，不能说全部转码保持透明度。

**UNKNOWN**：真实MCP OAuth缺已授权服务/metadata、账户同意、回调和受保护工具调用；DCR/错state/URL拒绝只关闭受控路径。App6MiB、回显唯一、放大像素仍待C3/W6。
''',
'REPRO.md':r'''# C1-R2重跑

**FACT**：无原临时目录依赖。输入/版本/展开依赖见INPUTS、VERSIONS、COMPLETE清单；npm包和integrity在upstream。原304次gzip与固定W1 npm archive保留在相邻C1，当前1894项已核验。每次新建系统临时目录，复制scripts/bootstrap-r2.py到新目录后执行：

```powershell
python -X utf8 '<新目录>/bootstrap-r2.py' 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/C1' 'F:/workspace/pi-mobile' 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/C1-R2'
```

**FACT**：bootstrap拒绝已有baseline，核对HEAD/跟踪内容hash，漂移即停；每步check/apply，独立home/agent/cwd/tmp，解包双版引擎，固定W1依赖和agent/extensions/probe-faux；不读auth.json。launch.py设置W4_ROOT/W4_CLI/W4_NODE，只使用假凭证。类型依赖从归档离线恢复并把声明路径改为新目录。

**FACT**：Node入口格式为 `python -X utf8 <新目录>/launch.py <全新日志名> <脚本.mjs>`。每脚本仅在新目录运行，不自动运行整批历史脚本。initialize、旧settings-smoke、旧final-checks等仅保留审计，禁止作为最终批量入口。

|入口|实际用途|
|---|---|
|multi-v2.mjs|CLI三同名工具success/error/abort真实帧；重新捕获不替代归档红绿帧|
|proxy-r2-v2.mjs|实际streamProxy/pi-messages大参数及12非法索引|
|protocol-r2-v2.mjs、numeric-r2.mjs|新增适配器请求与数字误分类对照|
|compaction-r2-v2.mjs|仅新阈值/扩展替代/取消，不重跑原四案|
|codemode-classifier-r2.mjs|read→codemode classify三服务族图片链|
|schema-runtime.mjs、schema-paired-r2-v2.mjs、custom-format-r2-v2.mjs、schema-options-r2.mjs|真实validator与compile选项；不运行已停止旧paired全组合|
|identity-r2.mjs、header-hook-r2.mjs、telemetry-r2.mjs、exec-r2.mjs|真实头部/扩展/Models遥测/pi.exec|
|check-types.py（直接python）|正例编译0、SDK负例3条TS2305/1|
|final-checks-r2-v2.py（直接python）|冻结最终源；新6案/旧304=150+30+120+4/空目录非零/host2/analyze零问题/logic63；源前后一致|

**FACT**：history-r2.py需要本次新multi-v2会话，再启动真实CLI副本回读。C3独立夹具见C3-INTERFACE。

**UNKNOWN**：跨机器还需同版Flutter/Dart/Windows native TS环境；package_config/package_graph须同hash，否则先比较依赖，不静默替换。Android与外部真实OAuth不在宿主重跑入口内。
''',
'LESSONS-REVIEW.md':'''# 本轮复盘

**FACT**：已执行“Review this task for reusable lessons. Identify failures, root causes, and rules that should be promoted into AGENTS.md.”

**FACT**：产品失败是同名历史工具按name误删不同toolCallId的新中止卡；去重键优先级不一致，最小一行修复，真实同帧红绿和交错多工具保护已留。

**FACT**：验收流程失败：首次analyze退出0但有info，初稿曾误报通过；首次重放编排漏a-fresh120案。复读原始输出后明确更正；最终入口断言No issues found与实际304总数，修正后重新冻结完整套件。已有AGENTS转引回源/无证据不得PASS规则覆盖，不叠加永久规则。

**FACT**：夹具修正包括图片终稿附重编码注记、图像回传追加user消息、Kimi历史缺签名、误选Clef而非Flash、TypeBox注册另一模块实例。均保留原失败，修夹具后走真实路径，不归因产品。

**FACT**：新增ModuleAnalysisCache不等于已知写入者；无进程写审计就不归因。旧paired全组合未及时结束，按精确自有命令行停止；未推断具体慢用例，最终明确83输入重跑。

**FACT**：不改根规则/记忆等文档；交接仅C1-R2。旧C1/C3被拒清理路径不重试、不改名、不换工具。
'''}
for name,text in docs.items():(OUT/name).write_text(text,encoding='utf8')
(OUT/'C3-INTERFACE.md').write_text(f'''# C1-R2 → C3

**FACT**：C1仍未关闭。本包为局部产品候选。基线：共享pipocket HEAD7182ed947b97aba909dd39858d0ac0455b53262f跟踪内容→W3文本+candidatepi→W4v2→lead stable（禁止再叠dialog-route）→C1v1→leader guard→R2产品/测试；每步check/apply，manifest13/1.5.0。所有输入hash见INPUTS/VERSIONS。

|FACT补丁|完整SHA256|
|---|---|
|C1v1前置|{ph['patches/C1-v1-stable-partial-tool-results.patch']}|
|leader guard|{ph['patches/replay-input-guard.patch']}|
|R2产品delta|{ph['patches/C1-R2-chat-reducer.patch']}|
|R2测试|{ph['patches/C1-R2-tests.patch']}|
|W3 pi.tgz|65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c|
|W4v2|ca4bd7757538cc703e4fe20c6f04582f612a0cd5b47909a8b536b3efecc09282|

**FACT**：C3-R2 status-tests.patch SHA256=ac25f7f9d82c3e93d28419ab2e54363d4e0096fc48d4d20a71f739cfd1e4c522，改async_runs及084测试，与C1无重叠；独立及最终R2组合check/apply有日志。主63文件套件不含C3补丁。**UNKNOWN**：最终组合APK/套件验收归C3。

**FACT**：C1不改EngineService。C3需观测pending关联、每id恰好一次完成、停止重启清空、旧代末帧不能改新代；CLI pending map=0不能替代App观测。最终源码/依赖/资产/APK与设备包名/截图尺寸须对应。

启动本地Node夹具，无新增库：

```powershell
$env:C1_R2_LOG = Join-Path ([IO.Path]::GetTempPath()) ('probe-c1-r2-sse-' + [guid]::NewGuid().ToString('N'))
node 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/C1-R2/c3/faux-server.mjs'
```

**FACT**：只监听127.0.0.1:18765，拒绝复用证据目录；保存完整请求体/SSE，不记认证头。C3对获准设备单独转发该端口，把c3/models.fixture.json经隔离配置入口合入新provider，选择probe-c1-r2/c1-r2，关闭compaction/retry。扩展c3/extension.ts放入独立agent/extensions/probe-c1-r2.ts，子进程环境C1_MULTI_IMAGE指向c3/image.png的设备隔离副本；后台独立引擎也须加载provider/extension。不覆盖用户配置。

|输入|C3验收断言|
|---|---|
|FACT C1_R2 success|三同名不同ID卡、交错三次partial；每id一卡/一图，FINAL-A/B/C替换部分文字，耗时存在、partial/running清理|
|FACT C1_R2 error|B抛错，实时保留最近partial文字/图；A/C终稿各归本卡，不串卡/重复图片|
|FACT C1_R2 abort 后App停止|先截图部分内容再停止；最近partial图文/耗时/中止标记保留，pending清0；随后success成功|
|FACT C1_R2 large|A的blob512000 bytes真实增量SSE；参数完整、界面可操作、终态清理|
|FACT C1_R2 interrupt 后success|故意截断流；prefix与错误可见，pending清0，无持续运行；下一请求成功|
|UNKNOWN 停止重启/旧代末帧/逆序终态|记录EngineService代际/id完成次数；交换捕获末帧仅兼容性夹具，不称自然顺序|
|UNKNOWN 图片专项|App6MiB上限、文字/视觉提示、单条回显、输出/放大像素可见|

**FACT**：夹具真实CLI自检c3-fixture-selftest及c3-fixture-large-interrupt退出0，包含断流后新请求；请求/响应/会话原始记录归档。交接文字不关闭设备UNKNOWN。

**FACT**：history-r2重启回读没有恢复本轮partial文字；修复仅当前实时界面，不承诺上游历史持久化。

**FACT**：本轮仅ADB devices只读，指定手机和平板均在线，未设备输入/安装（ENVIRONMENT/日志）。实体队列C3→C2→C4，正式覆盖恢复归W6-A。切App后仍断言包名/截图尺寸、每次点击前dump、禁系统返回。C3结束删除probe provider/扩展/图片配置并复读空态。旧被拒清理目录不可动。
''',encoding='utf8')
print('docs written')

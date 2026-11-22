from run import *
from collections import Counter
R2=SHARED/'docs/pi-1.5-handoff/C1-R2';rows=json.loads((R2/'COVERAGE-ROWS.json').read_text(encoding='utf8'));by={x['id']:x for x in rows}
for x in rows:
 x['r2Status']=x['status'];x['evidence']=list(dict.fromkeys(p if p.startswith('../') else '../C1-R2/'+p for p in x['evidence']))
 x['actualInput']=x['conditionsHit'] if x['status']!='UNKNOWN' else None
 x['entry']='原R2证据所列实际入口；本轮未改代码，未重复执行' if x['status']!='UNKNOWN' else None
 x['actualResponse']=x['conditionsHit'] if x['status']!='UNKNOWN' else None
 x['actualCalls']={'newR3Calls':0,'priorCounts':'保留原R2各原始记录的计数；没有重新生成期待值'} if x['status']!='UNKNOWN' else None
 x['experimentThisRound']='未重复已验证项；仍按剩余判据推进' if x['status']!='UNKNOWN' else '本轮尚未执行；不因同族项通过关闭'
 x['r3ExecutionKind']='retained R2 evidence' if x['status']!='UNKNOWN' else 'not executed'
 x['scope']='仅本行所列本地断言；不表示真实厂商接受、Android页面或整轮C1通过'
def update(ids,inputs,entry,response,counts,paths,hits=None,remaining=None,owner=None,kind='new real calls'):
 for id in ids:
  x=by[id];x['actualInput']=inputs;x['entry']=entry;x['actualResponse']=response;x['actualCalls']=counts;x['evidence']=list(dict.fromkeys(x['evidence']+paths));x['r3ExecutionKind']=kind
  x['conditionsHit']=x['conditionsHit'].replace('本轮未取得足以关闭本行', '历史R2：未取得足以关闭本行', 1)
  x['conditionsHit']+=' R3: '+(hits or {}).get(id,response);x['experimentThisRound']=(hits or {}).get(id,response)
  x['remainingAssertions']=remaining or [];x['status']='FACT_PARTIAL' if remaining else 'FACT_LOCAL'
  x['closure']='关闭前必须取得：'+'；'.join(remaining) if remaining else 'FACT：本行明确列出的本地输入/入口/响应断言已满足；外部厂商和设备不在此状态内。'
  if owner:x['owner']=owner
update(['coding-agent-005','ai-001','ai-002','ai-003'],{'schema':{'path':'string required','limit':'number','tags':'string array'},'valid':{'path':'p','limit':'12','tags':'one'},'invalid':{'limit':'bad','tags':[]},'otherTypeBoxAndRefInputs':'原R2固定官方83输入及schema-options，不重跑'},'真实createAgentSession→普通扩展工具及MCP stdio工具；原R2真实validateToolArguments/compile','两工具合法参数变12/[one]；非法缺path/number产生pi-schema错误且执行次数不增加。类型擦除不代替编译。',{'modelSends':28,'plainExecutions':1,'mcpToolsCall':1,'invalidExecutions':0},['sessions-r3-v2/summary.json','sessions-r3-v2/validation-valid.json','sessions-r3-v2/validation-invalid.json','sessions-r3-v2/mcp-server.jsonl','scripts/sessions-r3-v2.mjs'],hits={'ai-001':'普通JSON参数实际接入；独立SDK负向导入保留，主入口不再导出Type。','ai-002':'原83输入验证TypeBox专有语义，本轮只新增真实工具入口错误传播/执行门。','ai-003':'未解析ref的逐位置拒绝沿用schema-options真实compile；本轮工具调用门不冒充新的ref样本。'})
update(['coding-agent-016','agent-001','schema-004'],{'TypeBoxKinds':14,'unsupported':'Enum/Tuple/Intersect→unknown','sixPackages':'current/legacy ai,agent,tui','factories':7},'typescript7.0.2 strict compiler；真实extension loader六包映射','Static、TSchema、ReadonlyOptional、Record、Unsafe、prepareArguments/outputSchema、错误类型负向检查与七工具factory类型通过；六包运行identity相等。',{'positiveCompileInvocations':2,'runtimeLoader':1,'sdkMainNegativeCompile':1},['types/expanded-r3.ts','types/host-six-r3.mts','logs/types-expanded-r3-v2.command.json','logs/types-host-six-r3.command.json','filesystem-r3-v2/loader-result.json','types/sdk-negative.ts'])
update(['schema-002'],{'builders':['str','num','int','bool','nul','unknown','lit','oneOf','obj','opt','arr','tuple','map','union','nullable','bytes']},'typescript7.0.2 strict compile','16种builder实际Static推导与错误赋值编译保护通过；不推广到draft完整规范。',{'compiler':1},['types/expanded-r3.ts','logs/types-expanded-r3-v2.command.json'])
update(['ai-006'],{'jsonInputs':2,'chunkBytes':[1,2,7,64]},'候选真实StreamingJsonParser/ToolCallArgumentsStream.append','8案已返回snapshot不变，JsonChange可复核，最终值一致。',{'cases':8},['local-r3/parser.json','scripts/local-r3.mjs'])
update(['ai-010'],{'toolArgs':'real faux fragmented tool JSON'},'createFauxCore→faux provider stream','真实faux provider产生增长的toolcall_delta partial。',{'modelCalls':1},['local-r3/faux.json','scripts/local-r3.mjs'])
update(['coding-agent-060'],{'error':'EIO at fs.appendFileSync','session':'isolated real SessionManager'},'SessionManager.appendMessage→真实fs调用边界一次故障','失败后内存entries/leaf和磁盘均不前进；下一次write和reopen父链一致。',{'injectedFailures':1,'recoveryWrites':1},['local-r3/session-write.json','local-r3/session.jsonl','scripts/local-r3.mjs'])
update(['coding-agent-067'],{'realSessionEntries':2002},'SessionManager.createBranchedSession→真实fs委托计数','完整fork只用1次open/1次close；2002entry分支链核对。',{'fork':1,'open':1,'close':1},['local-r3/fork.json','local-r3/fork.jsonl'])
update(['coding-agent-028'],{'sameSet':'reverse current tool list','newTool':'zh'},'真实扩展pi.setActiveTools→AgentSession请求','反序不改变旧工具顺序、不新增system更新；新工具追加且只新增一次更新。',{'orderScenarios':3,'totalModelSendsInSharedProbe':28},['sessions-r3-v2/order.json','sessions-r3-v2/order-initial.json','sessions-r3-v2/order-reversed.json','sessions-r3-v2/order-appended.json','scripts/sessions-r3-v2.mjs'])
update(['coding-agent-050','coding-agent-051'],{'ranking':'peekaboo app versus name repetition/descriptive noise/long instructions','queries':['peekaboo app','中文','日本語','ไทย','café combining equivalent']},'实际tool_search + codemode searchTools','5query×两入口；目标排名及非ASCII/组合等价命中；各行命中条件分别是排名和tokenization。',{'searchCalls':10,'totalModelSendsSharedProbe':28},['sessions-r3-v2/search.json','sessions-r3-v2/summary.json','scripts/sessions-r3-v2.mjs'])
update(['coding-agent-029'],{'defaultMaxBuffer':'not set','childOutputBytes':258*1024*1024},'真实扩展pi.exec启动自建Node子进程','保留268435456 bytes；truncated=true/killed=true/code1，pid不再存活。Windows证据，不代替SIGKILL。',{'exec':1},['exec-default-r3/result.json','scripts/exec-default-r3.mjs'])
update(['coding-agent-065','coding-agent-127'],{'bytes':'one\\rtwo\\nneedle42\\nlast\\n','RIPGREP_CONFIG_PATH':'--fixed-strings'},'真实createGrepTool.execute + 独立rg --json --no-config','match line2/context lines1/3正确；真实argv含--no-config，不受fixed-strings配置影响。CR显示被净化，不断言保留控制字符。',{'toolCalls':1,'independentRg':1},['filesystem-r3-v2/grep.json','scripts/filesystem-r3-v2.mjs'])
update(['coding-agent-045'],{'paths':'home, home child, adjacent home2'},'真实shortenHomePath','只缩写home本身/子路径，相邻home2不出现~2。',{'pathCalls':3},['filesystem-r3-v2/paths.json','scripts/filesystem-r3-v2.mjs'])
update(['coding-agent-122'],{'module':'@earendil-works/pi-ai/models','member':'clampThinkingLevel'},'真实TypeScript extension loader','零加载错误，clampThinkingLevel为function；六包alias identity另验。',{'loader':1},['filesystem-r3-v2/loader.json','filesystem-r3-v2/loader-result.json'])
update(['coding-agent-100','coding-agent-121'],{'workerLimits':[3,1,2],'holdMilliseconds':[400,65000]},'真实AgentSession→codemode→extension hold','limit3三脚本同时进入；limit1第二/三任务实际等待60秒后timeout；调回2后新任务成功。',{'parallelScripts':3,'admissionFailures':2,'recoveryScript':1},['workers-r3-v2/summary.json','workers-r3-v2/transport.jsonl','scripts/workers-r3-v2.mjs'])
update(['coding-agent-046','coding-agent-123'],{'globalAndProject':'BOM JSON with isolated fake servers','commands':'login/logout -l, bad option, typo, add/remove own probe'},'真实runMcpCommand + ProjectTrustStore','8调用；项目scope要求、typed unknown option、拼写建议、BOM读改写正确；项目字节不变；0次openUrl。',{'cliCalls':8,'openUrl':0},['mcp-cli-r3/summary.json','scripts/mcp-cli-r3.mjs'],hits={'coding-agent-046':'login/logout -l先过项目scope；stdio非OAuth拒绝与无token logout局部路径，非完整OAuth。','coding-agent-123':'BOM global实际add/remove成功、project可读取且逐字节不变；已有R2 App SettingsManager证据分开。'})
update(['coding-agent-044'],{'cwd':'Windows drive-letter case variants'},'实际ProjectTrustStore','trust读取匹配；尚不能由此推出skills/resume/package remove。',{'trustCasePairs':1},['mcp-cli-r3/drive-case.json','scripts/mcp-cli-r3.mjs'],remaining=['真实资源加载的user/project skills去重、跨大小写resume选择和package remove路径未执行。'])
update(['coding-agent-102'],{'schema':'candidate ModelsJsonSchemas/CompatSchemasByApi'},'固定官方generate:references脚本只替换导入到候选实际JS','生成Models Configuration参考逐字节等于固定官方源；models/schema等五产物hash一致。',{'referenceGenerator':1,'schemaGenerator':1},['reference-r3/comparison.json','scripts/generate-references-r3.ts','scripts/generate-schemas-r3.ts'])
update(['coding-agent-115'],{'schema':'实际生成models.schema.json'},'真实schema generator + 字段description检查','指定provider/model字段带说明，产物与固定官方相同。models/modelOverrides容器、input/cost等不均有直接description，不宣称每字段均有编辑器提示。',{'schemaGenerator':1},['reference-r3/descriptions.json','reference-r3/comparison.json'],remaining=['需定义并验证所有目标编辑器提示字段（含容器和$ref跟随）的范围；本轮仅核验列出的非空说明字段与固定官方字节。'])
update(['coding-agent-124'],{'sessions':'只读C1实际seed + 本轮真实单turn','instruction':'KEEP_SENTINEL_739/专项','keepRecentTokens':1},'实际prepareCompaction + AgentSession.compact(instruction)','split multi-turn实际0/1/1，split单turn历史空实际0/0/1；所有summary请求含指令。',json.loads((OUT/'instructions-r3/summary.json').read_text()),['instructions-r3/summary.json','instructions-r3/multi-turn.frozen.json','instructions-r3/single-turn.frozen.json','instructions-r3/multi-turn.result.json','instructions-r3/single-turn.result.json'],remaining=['上次压缩已存在，且此后唯一新增内容恰为当前split turn的专门边界尚未生成；不能由无previousSummary的单turn代替。'])
update(['coding-agent-126'],{'session':'real adapter length tool call→actual not-executed toolResult→actual createBranchedSession leaf','compaction':'extension replacement frozen in evidence'},'实际prepareCompaction + resume AgentSession.prompt','发送1次新请求，不含truncated调用及其toolResult，最终stop；源会话hash不变。分支由真实fork形成，不称abort后的自然末帧。',json.loads((OUT/'recovery-r3-v3/summary.json').read_text()),['recovery-r3-v3/summary.json','recovery-r3-v3/frozen.json','recovery-r3-v3/branch-source.json','recovery-r3-v3/resume.json','scripts/recovery-r3-v3.mjs'])
stream=json.loads((OUT/'stream-state-r3/summary.json').read_text())
update(['ai-015'],{'grammarBytes':[25600,256000,512000],'deltaCharacters':32},'实际OpenAI Responses ModelRuntime.stream grammar/custom input','最终输入一致，partial单调且不漏内部stream字段；10倍输入allocation比小于25，支持本机资源界限，不推出所有平台线性定理。',stream[:3],['stream-state-r3/summary.json','scripts/stream-state-r3.mjs'])
update(['coding-agent-039','ai-014'],{'bedrockBytes':[25000,250000],'redactedContent':[[1,2],[3]],'grammarBytes':[25600,256000,512000]},'实际Bedrock适配器控制SDK send；真实Responses grammar stream','Bedrock加密reasoning合为AQID、参数终稿/partial/internal fields正确；资源计数见summary。',stream,['stream-state-r3/summary.json','scripts/stream-state-r3.mjs'],remaining=['其他provider全部流状态与完整资源界限尚未逐项覆盖；Flutter渲染性能/像素归C3。'])
update(['agent-003'],{'identity':'initial custom user-agent/attribution then Agent.identity replacement/null attribution'},'实际AgentOptions.identity / Agent.identity→Agent loop→Completions adapter','两次wire捕获身份覆盖正确。',{'agentModelSends':2},['adapter-extra-r3/summary.json','scripts/adapter-extra-r3.mjs'])
update(['mcp-001','codemode-001'],{'input':'published MCP/codemode README examples; MCP numeric string9+single tag; codemode obj({code:str()})'},'独立published SDK strict编译→Agent core/faux→McpClient/StdioTransport/CodemodeSandbox','MCP普通JSON包装实际转换；codemode官方原例TS2322，最小泛型参数补丁后编译/执行通过。原包未修改。',{'faux':4,'MCP':2,'readmeRedCompile':1,'readmeGreenCompile':1},['sdk-r3/summary.json','sdk-r3/mcp.jsonl','types/sdk-r3-red.mts','types/sdk-r3-green.mts','logs/types-sdk-r3-red.command.json','logs/types-sdk-r3-green.command.json','patches/C1-R3-upstream-codemode-readme.patch'],hits={'mcp-001':'真实普通JSON MCP wrapper，不使用Type.Unsafe；独立SDK compile+execute。','codemode-001':'原示例严格编译失败已留红；此FACT_LOCAL以本轮README补丁为条件，不宣称上游原例通过。'})
audit=json.loads((OUT/'existing-audit-r3.json').read_text())
group={}
for c in audit['checks']:
 for id in c['ids']:group.setdefault(id,[]).append(c)
for id,checks in group.items():
 update([id],{'source':'original real-call frozen inputs','conditions':[c['assertion'] for c in checks]},'原C1真实适配器/AgentSession；R3脚本回源断言', '; '.join(c['assertion'] for c in checks),[c['actualCallsInOriginal'] for c in checks],['existing-audit-r3.json']+list(dict.fromkeys(p for c in checks for p in c['evidence'])),kind='R3 source audit of real calls; new model sends=0')
for id in ['ai-046','coding-agent-132']:
 by[id]['evidence']+=['adapter-extra-r3/summary.json','scripts/adapter-extra-r3.mjs'];by[id]['actualCalls'].append({'R3Completions':3});by[id]['conditionsHit']+=' R3实际Completions补齐empty/CRLF/whitespace三案，placeholder相等。';by[id]['r3ExecutionKind']='original Responses/Google audited plus 3 new Completions calls'
for id in ['coding-agent-075','ai-027']:
 by[id]['evidence']+=['retry-r3/summary.json','scripts/retry-r3.mjs'];by[id]['actualCalls'].append({'R3Numeric1308Sends':1});by[id]['conditionsHit']+=' R3新增number1308样式同样只发1次。'
by['ai-047']['evidence']+=['retry-r3/summary.json','scripts/retry-r3.mjs'];by['ai-047']['actualCalls'].append({'R3upstream_error':2,'R3HTTP2failed':2});by['ai-047']['conditionsHit']+=' R3新增HTTP400 upstream_error和HTTP/2streamfailed，各实际2发送，区别于旧502触发。'
update(['coding-agent-133'],{'errors':['upstream_error','upstream_stream_read_error','Upstream HTTP/2 stream failed','Codex CLI disconnect','Vertex token network failure','5242880 bytes','864503000','req_011CU503xyz']},'实际AgentSession重试及真实适配器；原日志复核与新增2网关样式','网关/代理/刷新实际重试；数字ID/bytes错误各1次不重试。仅受控刷新失败，不表示外部OAuth授权。',{'R3gateway':[2,2],'originalGateway':2,'originalProxy':2,'originalVertexToken':2,'originalVertexModel':1,'numericNoRetry':[1,1,1]},['retry-r3/summary.json','existing-audit-r3.json','../C1-R2/numeric-r2/','../C1/q-more/q-numeric-id.json'],kind='new gateway calls plus audited original retry records')
for id in ['ai-051','coding-agent-134']:
 by[id]['remainingAssertions']=['已保存OpenAI additional_tools移除/再加载前缀；真实tool_search及Kimi tool messages在remove/redeclare后一次改写与随后稳定锚点尚未执行。'];by[id]['closure']='关闭条件：'+by[id]['remainingAssertions'][0]
for id in ['schema-001','schema-003']:
 by[id]['evidence']+=['types/expanded-r3.ts'];by[id]['remainingAssertions']=['已覆盖固定83样例、编译器16 builder及工具coercion；draft2020-12/7完整conformance与全部嵌套coerce边界尚未执行。'];by[id]['closure']='关闭条件：'+by[id]['remainingAssertions'][0]
# Clarify OAuth responsibility instead of letting account requirements mask locally executable URL validation.
for id in ['coding-agent-020','coding-agent-032','ai-018','mcp-002']:
 x=by[id];x['owner']='C1（受控URL路径）/用户授权服务（外部）/C3-W6（回调页面）';x['remainingAssertions']=['外部缺明确授权服务URL/metadata、账户同意、可达回调以及可调用的受保护工具；不索取API key。','仍缺Radius browser/device URL及Copilot/Kimi/Meta各真实OAuth入口的scheme组合调用；MCP旧受控URL拒绝不能替代这些入口。'];x['closure']='；'.join(x['remainingAssertions'])
by['ai-006']['actualInput']={'jsonInputs':2,'chunkUTF16CodeUnits':[1,2,7,64]}
for id in ['coding-agent-050','coding-agent-051']:by[id]['actualInput']['queries']=['peekaboo app','问题','検索','เอกสาร','cafe\u0301']
scenarioCounts=dict(Counter(json.loads(line)['scenario'] for line in (OUT/'sessions-r3-v2/transport.jsonl').read_text(encoding='utf8').splitlines()))
for ids,prefixes in [(['coding-agent-005','ai-001','ai-002','ai-003'],['validation-']),(['coding-agent-028'],['order-']),(['coding-agent-050','coding-agent-051'],['search-','codemode-search-'])]:
 for id in ids:by[id]['actualCalls']['modelSendsByRelevantScenario']={k:v for k,v in scenarioCounts.items() if any(k.startswith(p) for p in prefixes)}
for x in rows:x['evidence']=[p.replace('filesystem-r3-v2/paths.json','filesystem-r3-v2/shorten.json').replace('mcp-cli-r3/drive-case.json','mcp-cli-r3/drive-trust.json').replace('../C1-R2/engine150 source hash: FINAL-engine150.json','../C1-R2/FINAL-engine150.json') for p in x['evidence']]
assert len(rows)==134 and len(by)==134
for x in rows:
 x['evidence']=list(dict.fromkeys(x['evidence']))
 assert x['status']=='FACT_LOCAL' or x['remainingAssertions']
 assert x['w0Source']['sha256']=='3f8c932cdf45a7a78f8fd15e2372a26e03ad89a50dfcfead911251e8d56205ee'
save('COVERAGE-ROWS.json',rows);counts=dict(Counter(x['status'] for x in rows));save('COVERAGE-SUMMARY.json',{'W0Changes':377,'C1Subset':134,'R2':{'FACT_LOCAL':30,'FACT_PARTIAL':55,'UNKNOWN':49},'R3':counts,'newLocal':[x['id'] for x in rows if x['status']=='FACT_LOCAL' and x['r2Status']!='FACT_LOCAL']})
lines=['# C1-R3 逐行覆盖','',f'**FACT**：W0完整377条；C1子集134行。R3计数 {counts}。FACT_LOCAL仅指表内本地断言，不是完整厂商/设备兼容。来源：COVERAGE-ROWS.json、existing-audit-r3.json。','', '|行 / W0原行|状态|实际输入和入口|实际响应/计数|证据|剩余条件 / 负责方|','|---|---|---|---|---|---|']
for x in rows:
 vals=[x['id']+' / '+str(x['line']),x['status'],str(x['actualInput'])+' → '+str(x['entry']),str(x['actualResponse'])+'; '+str(x['actualCalls']),'; '.join(x['evidence']),'; '.join(x['remainingAssertions'])+' / '+x['owner']+' / '+x['priority']]
 lines.append('| '+' | '.join(v.replace('|','/').replace('\n',' ') for v in vals)+' |')
(OUT/'COVERAGE.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
openrows=[x for x in rows if x['status']!='FACT_LOCAL'];save('OPEN-ITEMS.json',openrows)
lines=['# C1-R3 未关闭项','','**FACT**：本轮推进了具体输入/真实入口/响应断言；C1仍未全部关闭。下列UNKNOWN/FACT_PARTIAL均保留缺失证据，不把转交当关闭。详见COVERAGE-ROWS.json。','','|行|优先级 / 负责方|已得范围|关闭需要的具体证据|','|---|---|---|---|']
for x in openrows:lines.append('| '+' | '.join([x['id'],x['priority']+' / '+x['owner'],x['status']+': '+x['conditionsHit'].replace('|','/'),'; '.join(x['remainingAssertions']).replace('|','/')])+' |')
(OUT/'OPEN-ITEMS.md').write_text('\n'.join(lines)+'\n',encoding='utf8');print(counts)

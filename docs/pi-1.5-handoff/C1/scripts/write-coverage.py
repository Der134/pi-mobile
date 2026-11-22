from run import *
import re
# Each row names what was actually exercised and the remaining condition.
rows=[]
def add(id,req,old,gap,experiment,status,evidence,close):rows.append(dict(id=id,requirement=req,existing=old,missingBefore=gap,experiment=experiment,status=status,evidence=evidence,closure=close))
add('P-A.1','两版90KiB/500KiB，传输写入1/7/4096字节，各5次','W4仅1.5单次90000B；500000B超时','精确KiB、双版、重复次数','80次实际CLI RPC/SSE，其中60次成功矩阵；逐次参数相等、无partialJson','FACT','a/summary.json; STREAM-SUMMARY.json','本地引擎矩阵已闭合；不能据此宣称Flutter更快')
add('P-A.2','断流、参数流期间abort、工具执行期间abort、settled/未决清理','W4缺完整链','三种中断阶段','两版各5次断流、5次工具abort；另各5次参数流abort；102次全部1个settled，客户端pending=0','FACT','a/; a-v2/; a-image/','App EngineService真实pending/旧代隔离需C3；客户端pending不是App证据')
add('P-A.3','工具卡去重、两种末帧顺序、半截文本/图/耗时/中止态','W4只有归并单测','真实帧与部分结果','实际102次帧在真实ChatReducer重放184次；交换实际tool_execution_end与toolResult message_end；新增失败复现和最小修复','FACT','logs/partial-before-a.stderr; logs/partial-before-a-image.stderr; logs/replay-final-a.stdout; logs/replay-final-a-v2.stdout; logs/replay-final-a-image.stdout','纯逻辑已闭合；像素可见性需C3安装本补丁并截图')
add('P-A.4','各5次耗时/峰值内存','W4无内存','可复核测量','每条记录耗时及引擎进程PeakWorkingSet64；另两版各5个新进程500KiB成功测量','FACT','STREAM-SUMMARY.json; a-v2/*.json','原80次是同进程累计峰值；独立进程峰值补证只覆盖500KiB/4096，其他尺寸/分片的独立峰值仍未测')
add('P-E.1','六包宿主加载/命令/对话/并发倒序/取消/超时/重启','W4已充分覆盖；回源原始记录','无需重复整套','核验原始raw文件哈希和结构；本轮离线六包重新得到54条命令','FACT','W4-RAW-RECHECK.json; f-v2/result.json','Android弹层/停止清pending/status/widget仍需C3；不由模块导入证明')
add('P-E.2','独立SDK及六包独立模块导入','W4仅宿主路径','区分宿主Type映射与主SDK移除','Node named Type导入：1.3成功、1.5报未导出；extension-view实际Type.Object成功；六包用jiti+直接SDK映射全部导入，未激活扩展','FACT','f-v2/named-130.json; f-v2/named-150.json; f-v2/sdk-view.json; e-independent/result.json','Static/TSchema类型兼容未编译；固定APK无该d.ts且未带TypeScript，需固定上游工作区类型检查')
add('P-C.1','stdio/HTTP真实MCP与BOM、普通schema强转/拒绝','W4有stdio/BOM/untrusted','HTTP与实际工具调用','内置MCP扩展发起真实stdio与loopback HTTP；HTTP text=123→"123"、delay="2.8"→2；缺text被拒绝且server只收到1次tools/call','FACT','c-v3/; c-http/http-server.jsonl; c-http/http-calls.json','本地协议链已闭合；不代表真实联网服务')
add('P-C.2','direct/deferred/hidden/codemode/toolExposure覆盖、中文搜索','W4未实际工具调用','暴露行为','真实生成工具调用→内置工具搜索/沙箱/MCP；hidden拒绝，override可调，中文deferred/codemode可命中','FACT','c-v3/direct.json; c-v3/override.json; c-v3/deferred-search.json; c-v3/codemode-search.json; c-v3/hidden-reject.json','本地引擎链已闭合')
add('P-C.3','codemode同时3任务、排队、取消、无遗留worker','W4未执行','并发与清理','首两MCP调用相差1ms，第三晚548ms；取消只启动2个，收到两条cancel通知；后续codemode成功，session_shutdown后进程退出0','FACT','c-v3/codemode.server.jsonl; c-v3/three-codemode.json; c-v3/cancel-codemode.json; c-v3/post-cancel.json; logs/c-v3.command.json','本地排队与取消闭合；单独timeout超时分支未执行，需设置timeout_ms并证明队列等待也计时')
add('P-C.4','OAuth auto/dcr/既有client/恶意URL/state/交换','W4仅URL拒绝边界','真实授权状态机的受控传输','实际signInMcpServer+回调监听：auto CIMD、DCR注册、旧client复用、自定义名称DCR、非http(s)拒绝、错state不交换；token交换仍假响应','FACT','oauth/; oauth/boundary.json','真实OAuth端到端UNKNOWN：需已授权真实MCP URL/metadata、同意账号与浏览器、批准回调及token访问受保护工具')
add('P-C/F.5','修改暴露保留url/env/headers/未知键；项目只读；只能SettingsManager落盘','W4与本轮完整套件有mcp_config/settings_merge回归','实际App SettingsManager写文件链','本轮引擎实际加载前后配置字节hash相同；HTTP含headers/未知键/BOM；纯逻辑套件通过','UNKNOWN','c-v3/config-preserved.json; c-http/config-preserved.json; logs/logic-final.stdout','需App SettingsManager真实改一项全局暴露、复读保留字段及项目原始hash；本轮未把启动只读不变冒充写回验证')
add('P-F.1','全局/项目settings/models/mcp普通+BOM、未知字段保持','W4已有settings和MCP启动证据','models BOM/完整跨配置写回矩阵','回源W4记录；本轮HTTP MCP BOM及真实模型目录调用','UNKNOWN','W4-RAW-RECHECK.json; c-http/','补models.json普通/BOM对照和App统一入口读改写；确认各项目配置hash不变')
add('P-F.2','持久不信任不被auto-trust覆盖','W4仅未信任启动','跨重启持久性','两版实际ProjectTrustStore.set(false)，含AGENTS的独立项目两次CLI启动扩展ctx.isProjectTrusted均false','FACT','f/trust-130-result.json; f/trust-150-result.json','已闭合所测持久false路径；不是两版差异声明')
add('P-F.3','离线-e固定版本、启动缺包/显式install分开、无自动更新','W4启动缺包已有，install被错误参数挡住','正确离线显式安装；实际固定包加载','使用真实temporary npm缓存目录，固定六包54条命令；npm_config_offline=true且registry=127.0.0.1:1，显式缺包ENOTCACHED失败；依赖归档逐文件校验','FACT','f-v2/result.json; f/explicit-install-offline-missing.*; fixtures/w1-fixed-npm.verification.json','本地固定加载与显式失败已闭合；空命令表首轮不计通过')
add('P-I.1','PNG/JPEG/WebP、大图/alpha、较小编码有效且mime一致','W4未执行','实际重编码与解码','授权自生成4096x2048三格式；真实Photon/WASM resize到512x256；独立解码核验mime/尺寸，PNG保持RGBA，WebP结果JPEG为RGB','FACT','images/SOURCE.json; i/*.output.*; i/independent-decode.json','合成渐变不是自然大照片；真实照片特征/所有透明度保持未证明，需公开授权照片和对应断言')
add('P-I.2','read图、文字/视觉模型输入、413→压缩恢复','W4未执行','真实请求与图像块','真实createReadTool、文字/视觉模型请求捕获、带图Copilot 413单摘要2/1/0；codemode read→models.classify→image输出成功','FACT','i/read-image.json; i/image-*.json; q-image/; c-classifier-v4/','App6MiB限制/回显仅一条/输出放大可见仍需设备；本地响应不证明真实识图')
add('P-I.3','分类器图片独立SDK与codemode','W4无夹具','实际分类调用','真实models.classify(openai/gpt-6-luna,{state,images,questions})与真实codemode模型桥各请求1次；输入图片被发送，解析0.9概率','FACT','q-tools-v3/classifier-images.json; c-classifier-v4/classifier-transport.json; c-classifier-v4/codemode-classifier-image.json','实际联网分类准确率UNKNOWN；SystemOne各图片协议另列Q-other')
add('Q-cache','OpenCode deepseek-v4.1-flash long cacheRetention','W4未执行','真实目录/适配器请求','实际ModelRuntime.complete；保留真实baseUrl和compat，捕获发送层；1次且无prompt_cache_retention','FACT','q-more/q-cache.json','本地发送构造已闭合；无真实OpenCode网络')
add('Q-strict','Bedrock union-limit prefer降级、require保持、二次失败终止','W4未执行','真实AWS链','固定官方模型/三工具/原始union消息；替换AWS send层，真实bedrock stream.result；两情形均2次','FACT','strict/success.json; strict/twice.json; upstream/bedrock-strict-tool-fallback.test.ts','本地AWS发送层已闭合')
add('Q-1308','AgentSession429 code1308不重试；503对照','W4未执行','session级重试策略','zai/glm-4.7实际prompt：1308一次终态error；503两次终态stop','FACT','q-more/q-1308.json; q-more/q-503.json','本地真实适配器已闭合')
add('Q-overflow/Q-C/Q-S','LiteLLM400压缩恢复，冻结真实引擎生成会话及准备结果','W4无固定材料','合法会话、投影、摘要实际计数','实际prompt生成隔离会话；preflight实际_omitRecoveryAttempt后prepareCompaction；单摘要2/1/0，分裂2/1/1；发送层与真实stream入口栈分别计数相同','FACT','COMPACTION-COUNTS.json; q-litellm-v2/','本地受控真实引擎链闭合；会话为引擎生成，未代表用户历史复杂度')
add('Q-413/Q-C/Q-S','Copilot413压缩恢复，实际api/auth路径','W4无固定材料','Copilot目录条目和授权解析','github-copilot/gemini-3.8-flash真实openai-completions；AuthStorage非过期假OAuth→githubCopilotOAuth.toAuth→适配器；单2/1/0、分裂2/1/1','FACT','COMPACTION-COUNTS.json; q-oauth-v2/','不包含登录/真实刷新/厂商网络；实际假OAuth解析路径已覆盖')
add('Q-C/S.排除项','低于阈值、无额外retry/threshold/扩展替换取消','W4无计数','前提和实际轨迹','四案记录前后estimate、阈值、完整usage/设置/响应、只读observer；每案仅1次overflow压缩，retry事件0，源会话hash保持','FACT','COMPACTION-COUNTS.json; q-litellm-v2/*.frozen.json; q-oauth-v2/*.stream-entries.jsonl','替换/取消的额外正向分支未单独实验；本计数样本中二者不存在')
add('Q-tools.1','GPT5.4/5.5跨模型工具历史顶层声明；三协议空白输出','W4未执行','真实三协议发送','OpenAI/OpenCode5.4/5.5及Copilot/Google共18次；顶层声明断言；OpenAI占位文本，Google将三种空白规范化为空输出，与其空输出一致','FACT','q-tools-v3/summary.json; q-tools-v3/*blank*.json','本地请求构造已闭合；不由受控成功响应证明真实厂商接受')
add('Q-tools.2','Gemini const→enum，字面default/examples/enum与__proto__保持','W4未执行','原schema边界','真实Google请求断言单值enum、保留字面数据、保留__proto__属性','FACT','q-tools-v3/google-const.json','本地发送构造已闭合')
add('Q-tools.3','删除工具后两次加载保持公共请求前缀','W4未执行','真正追加加载；重复同一body不充分','固定官方captureToolHistory四阶段，实际目录gpt-5.6-sol保留AdditionalTools兼容；4次真实complete逐段prefix相等','FACT','q-prefix/result.json; upstream/transcript-tool-changes.test.ts','本地请求构造已闭合；q-tools-v2重复相同上下文证据不单独关闭此项')
add('Q-error.1','网关/代理断流重试、数字误匹配、Business额度','W4未执行','真实协议与OAuth状态','实际Responses response.failed网关和断流各2次成功；400 req_011CU503xyz一次失败；假OAuth Business429一次失败并含管理员提示','FACT','q-errors/; q-more/q-numeric-id.json','5242880 bytes数值样本未另跑；本地传输不能证明厂商网络')
add('Q-error.2','Vertex OAuth token-refresh transient重试','W4未执行','Google认证发送层计数','真实google-auth-library/Gaxios令牌请求层首次抛原错误、第二次假token；真实Google模型发送1次成功','FACT','q-vertex/result.json; scripts/q-vertex.mjs','计数token=2、model=1；实际OAuth外部授权未覆盖')
add('Q-other','其余W0逐行请求项','W4未准备','不能用目录/包加载替代','附109行原要求和每行状态/证据/关闭条件；未执行项不判通过','UNKNOWN','COVERAGE-ROWS.json; COVERAGE-ROWS.md','逐行执行指定适配器真实complete/stream/classify；固定合法响应/精确发送次数，再回填各行；本轮不宣称全部兼容')
add('Android','真实Android App协议/界面运行','W4历史候选局部证据','稳定基线+C1最终补丁设备链','专用AVD emulator-5594创建并尝试ARM64 node；依赖libz.so.1在native bridge下无法解析，未运行目标App；已关闭专用AVD','UNKNOWN','logs/emu-node-version-libs.stderr; logs/emu-guest-linker-env.stderr; android-screen-metadata.json; logs/own-emulator-stop.command.json','C3独立构建含稳定基线+C1的候选；启动断言包名/截图尺寸，逐次dump后点按，覆盖部分结果/终态/待请求清理；正式安装归W6-A')
save('COVERAGE.json',rows)
lines=['# C1-v1 要求 → 证据 → 缺失 → 实验','', '**FACT**：按W0-F §6/§6a与W4原始日志对账；FACT只覆盖证据列的具体边界。未做全的复合项保持UNKNOWN。来源原文见W0-REQUIREMENTS.json，完整哈希见INPUTS.json。','', '| 要求 | 已有证据 / 原缺口 | 本轮实验与结果 | 当前分类 | 证据 | 仍需关闭的条件 |','|---|---|---|---|---|---|']
for r in rows:lines.append('| '+r['id']+' '+r['requirement']+' | '+r['existing']+'；'+r['missingBefore']+' | '+r['experiment']+' | '+r['status']+' | '+r['evidence']+' | '+r['closure']+' |')
(OUT/'COVERAGE.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
# Trace every W0 matrix row independently; grouped evidence never implies untested siblings pass.
byid={r['id']:r for r in rows}
mapping={
 'coding-agent-075':'Q-1308','ai-027':'Q-1308','coding-agent-076':'Q-overflow/Q-C/Q-S','ai-028':'Q-overflow/Q-C/Q-S','coding-agent-087':'Q-cache','ai-021':'Q-cache','coding-agent-089':'Q-strict','ai-023':'Q-strict','coding-agent-130':'Q-413/Q-C/Q-S','ai-052':'Q-413/Q-C/Q-S','coding-agent-088':'Q-tools.1','ai-022':'Q-tools.1','coding-agent-077':'Q-tools.2','ai-029':'Q-tools.2','coding-agent-132':'Q-tools.1','ai-046':'Q-tools.1','coding-agent-134':'Q-tools.3','ai-051':'Q-tools.3','coding-agent-113':'Q-error.1','ai-040':'Q-error.1','ai-047':'Q-error.1','ai-049':'Q-error.1','ai-048':'Q-error.2','ai-050':'Q-error.1','coding-agent-133':'Q-error.1',
}
original=json.loads((OUT/'W0-REQUIREMENTS.json').read_text())
for r in original:
 group=mapping.get(r['id']);r['coverageGroup']=group
 if group:
  g=byid[group];r.update(status='FACT_PARTIAL',evidence=g['evidence'],closure=g['closure']+'；仅关闭对应实验子项，原行其他边界仍须逐项验证。')
 else:r.update(status='UNKNOWN',evidence='No exact C1 request experiment mapped to this W0 matrix row; consult group table for narrower existing evidence.',closure='按本行原文固定对应模型/provider/api/compat、实际消费者入口、输入和响应序列；调用真实complete/stream.result/classify或配置/扩展链，记录发送次数、终态及原文要求的逐项断言。无消费者须用固定搜索范围举证，不得由兄弟项通过推定。')
save('COVERAGE-ROWS.json',original)
lines=['# W0-F原矩阵逐行追踪（C1-v1）','', '**FACT**：109行从原稿提取；FACT_PARTIAL表示已取得对应窄范围执行证据，不能视为整行通过。UNKNOWN保留精确原文及关闭要求。P-A等通用规格的完整分项见COVERAGE.md。','', '| 原行 / 来源行 | 原要求 | 分类 / 证据 | 关闭条件 |','|---|---|---|---|']
for r in original:lines.append('| '+r['id']+' / '+str(r['line'])+' | '+r['requirement'].replace('|','&#124;')+' | '+r['status']+' / '+r['evidence']+' | '+r['closure']+' |')
(OUT/'COVERAGE-ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
save('SDK-BOUNDARY.json',{'runtimeNamedType130':'success','runtimeNamedType150':'not exported','extensionViewTypeObject':'success','staticTypeCheck':'UNKNOWN: not executed','apkDeclarationExists':(ROOT/'engine150/pi-apk/dist/core/extensions/pi-ai-extension-view.d.ts').exists(),'typescriptCompilerBundled':False,'note':'f-v2/sdk-view.json contains a proposed declaration-source string, not a verified existing file. Do not use it as Static type-compatibility evidence.'})
print('coverage groups',len(rows),'W0 rows',len(original))

from run import *
rows=json.loads((OUT/'COVERAGE.json').read_text())
for r in rows:
 for key in ['evidence','experiment','closure']:r[key]=r[key].replace('q-litellm-v2/','q-final-litellm/').replace('q-oauth-v2/','q-final-copilot/')
 if r['id']=='P-A.1':r['experiment']='两版精确92160/512000B、1/7/4096字节写入、各5次；独立进程完整矩阵60次全部参数相等。累计162次CLI RPC实验含中断/abort/补测。';r['evidence']='a-fresh/summary.json; STREAM-SUMMARY.json'
 if r['id']=='P-A.2':r['experiment']=r['experiment'].replace('102次','162次')
 if r['id']=='P-A.3':r['experiment']=r['experiment'].replace('102次帧','162次帧').replace('184次','304次');r['evidence']+='; logs/replay-final-a-fresh.stdout'
 if r['id']=='P-A.4':r['experiment']='两版所有90KiB/500KiB×1/7/4096组合各5个新进程，共60个；逐次记录耗时和该新进程PeakWorkingSet64。';r['closure']='要求的独立进程矩阵已闭合；统计包含CLI启动/模型初始化，不能声称Flutter性能收益。';r['evidence']='a-fresh/summary.json; STREAM-SUMMARY.json'
 if r['id']=='P-C.3':r['experiment']+='；另150ms三任务超时，第三个等待worker超时未启动；后续任务成功。';r['closure']='本地排队/取消/超时路径已闭合；嵌套MCP end事件单独计数，外层codemode准确3个。';r['evidence']+='; c-timeout-v2/timeout-queue-evidence.json; c-timeout-v2/post-timeout.json'
 if r['id']=='P-F.1':r['experiment']+='；本轮普通/BOM models实际选择c1-config成功，全局/项目六个文件hash均不变。';r['missingBefore']='模型BOM与实际统一写回链';r['evidence']+='; f-config/plain.json; f-config/bom.json';r['closure']='引擎普通/BOM读取已覆盖；App统一SettingsManager真实读改写尚未执行，需改全局一项并保留未知键及项目hash；项目models仅为只读哨兵，不声称被引擎支持。'
save('COVERAGE.json',rows)
lines=['# C1-v1 要求 → 证据 → 缺失 → 实验','','**FACT**：按W0-F §6/§6a与W4原始日志对账。FACT限定于证据中具体实验，UNKNOWN的关闭条件不可由兄弟项推定。原文及完整哈希见W0-REQUIREMENTS.json、INPUTS.json。','','| 要求 | 已有证据 / 原缺口 | 本轮实验与结果 | 当前分类 | 证据 | 关闭条件 / 范围 |','|---|---|---|---|---|---|']
for r in rows:lines.append('| '+r['id']+' '+r['requirement']+' | '+r['existing']+'；'+r['missingBefore']+' | '+r['experiment']+' | '+r['status']+' | '+r['evidence']+' | '+r['closure']+' |')
(OUT/'COVERAGE.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
# Keep the row index synchronized with canonical evidence locations.
p=OUT/'COVERAGE-ROWS.json';s=p.read_text();s=s.replace('q-litellm-v2/','q-final-litellm/').replace('q-oauth-v2/','q-final-copilot/');p.write_text(s,encoding='utf-8');p=OUT/'COVERAGE-ROWS.md';s=p.read_text();s=s.replace('q-litellm-v2/','q-final-litellm/').replace('q-oauth-v2/','q-final-copilot/');p.write_text(s,encoding='utf-8')
heads={name:(OUT/'logs'/('end-before-delivery-'+name+'-head.stdout')).read_text().strip() for name in ['root','pipocket']}
base=json.loads((OUT/'VERSIONS.json').read_text());patch=base['patchSha256'];tracked=json.loads((OUT/'shared-tracked-end-verification.json').read_text());assert all(x['match'] for x in tracked)
q=json.loads((OUT/'COMPACTION-COUNTS.json').read_text());qlines='\n'.join('| '+x['case']+' | '+str(x['preparation']['split'])+' / '+str(x['preparation']['historyMessages'])+' / '+str(x['preparation']['prefixMessages'])+' | '+str(x['countsFromTransport']['generation'])+'/'+str(x['countsFromTransport']['history'])+'/'+str(x['countsFromTransport']['prefix'])+' | '+x['sourceSha256']+' |' for x in q)
report=f'''# C1-v1 协议与压缩补证 / 最小修复

**FACT**：交付包含真实引擎压缩链、流式中断矩阵、MCP/离线配置/SDK补证，以及一个已复现的App聊天归并修复。原始失败、成功日志和重跑脚本随包保留。索引：[覆盖表](COVERAGE.md)、[W0逐行表](COVERAGE-ROWS.md)、[实际压缩计数](COMPACTION-COUNTS.json)、[重跑说明](REPRO.md)。

**UNKNOWN**：完整W0-F矩阵尚未全部关闭，Android最终App、统一配置写回与真实外部OAuth仍缺证据，其他Q行见逐行表。**本报告不宣称全部兼容、C1全部要求关闭或正式发布通过**；每个开放项的证据条件见COVERAGE.md/OPEN-ITEMS.md。新增UNKNOWN标签没有替代实验：本轮已执行并修复的内容如下。

**FACT — 固定基线**：共享pipocket跟踪App → W3文本补丁与候选pi.tgz → W4 v2 → lead stable。W4 v2 SHA256为 `ca4bd7757538cc703e4fe20c6f04582f612a0cd5b47909a8b536b3efecc09282`。各步均先check再apply，manifest复读为13/1.5.0；资产SHA256为 `{base['pi150Sha256']}`。`stable`仅沿用局部证据名称。startup候选、dialog-route.patch及完整files快照均未叠加。命令/目录/退出码见logs/*command.json和commands.jsonl；最初行尾check失败也保留。

**FACT — 双仓与输入**：开工与结束的根HEAD `{heads['root']}`，pipocket HEAD `{heads['pipocket']}`。输入登记677项完整SHA256，W4-followup/SHA256.json逐项130/130匹配。pipocket的{len(tracked)}个被复制跟踪文件结束时逐字节未变，见shared-tracked-end-verification.json；共享工作树有既有未跟踪材料，不称干净。根工作树状态前后原文已留存。

**FACT — 文档变化边界**：开工后TODO.md与lead/W4-fix-dispatch-2026-11-05.md的hash变化，已复读当前内容并保留两组完整hash和当前快照，见input-drift.json。没有进程审计，写入者未知；未覆盖它们。最初没有保存这两份文件的逐字节全文，不能还原精确起始文本差异。

**FACT — 压缩请求**：会话由固定1.5.0真实createAgentSession.prompt产生，源JSONL只读复制并保留原hash。没有读取用户会话。每案冻结模型/API/compat/上下文窗口、leaf、压缩与重试设置、usage、只读观察扩展及完整响应序列。先执行真实失败投影 `_omitRecoveryAttempt`，再调用同版prepareCompaction；主实验确认准备结果与预登记的split和两种摘要非空条件相同。

| 案例 | split / 历史条数 / 前缀条数 | 实际生成/历史摘要/前缀摘要 | 源会话SHA256 |
|---|---|---|---|
{qlines}

**FACT**：以上计数同时来自实际发送记录和真实stream入口调用栈，二者相同；4个主实验合计14次发送。另有每供应商2次生成种子会话、每案1次失败投影预探针，共8次准备发送；两个最终脚本总计22次，均保留。实际压缩前后估算低于阈值，每案仅一次overflow压缩，额外retry为0、threshold为0、扩展替换/取消为0。预探针不混入主实验2/1/0或2/1/1。源会话hash保持不变。证据：q-final-litellm、q-final-copilot、COMPACTION-COUNTS.json。

**FACT**：Copilot保留真实目录github-copilot/gemini-3.8-flash和openai-completions，使用非过期假OAuth通过实际toAuth路径；请求发送层被拦截，没有真实登录或收费请求。LiteLLM是明确标名的本地协议夹具，未冒充真实联网供应商。生成会话只有受控两轮文字，其历史复杂度不能代表用户长期数据。

**FACT — 流式矩阵**：实际CLI RPC累计162次；独立进程完整成功矩阵60次=两版×90KiB/500KiB×1/7/4096字节写入×5次。每项参数结构等于输入、无partialJson泄漏、恰有1次settled、探针客户端pending=0；另有两版各5次断流、各5次工具执行abort、各5次参数流期间abort及部分图片用例。60个新进程逐次留耗时/峰值内存，见STREAM-SUMMARY.json。1/7/4096是服务端传输write边界，操作系统可能合并，不声称引擎每次回调必然收到该大小。

**FACT — 实际缺陷与修复**：稳定基线忽略tool_execution_update，真实探针的工具部分文字与图片在abort后丢失。修复在唯一产品文件app/lib/chat_reducer.dart处理覆盖式部分结果，终态成功替换部分内容，错误/中止保留已收到内容并合并终态错误，防止重复图片并清理部分状态。未改EngineService。失败证据logs/partial-before-a.stderr与partial-before-a-image.stderr；首次修复忽略已标中止但仍在飞的更新，其失败也保存，再以在飞执行id判断修正。

**FACT**：同一批真实帧在实际ChatReducer重放304次，涵盖实际顺序及交换捕获到的tool_execution_end与toolResult message_end顺序。交换是App兼容性夹具，不能称上游自然发出了两种顺序。断言卡片唯一、部分文字/图字节、结束状态、耗时与中止标记。最终静态检查No issues found、完整逻辑套件62/62且退出0；该62项在本轮最终源码上实跑，耗时357.769秒。外部原始帧重放另外执行，不混算62。见logs/analyze-final.*、logic-final.*、replay-final-*。

**FACT — 其他真实调用**：Q-cache请求1次；Bedrock严格工具降级/二次失败各2次；1308为1次、503对照2次；网关及代理断流各2次；Business额度1次且含管理员提示；Vertex令牌请求2次、模型请求1次。三协议18次工具空白输出、Gemini const字面边界、4次追加工具后的公共前缀、独立SDK及codemode分类器图片均有真实调用与完整受控响应。对应路径见COVERAGE.md，不能用这些子项推定其余Q行通过。

**FACT — MCP与配置**：stdio与loopback HTTP真实连接/工具调用，四种暴露和覆盖、中文搜索、三任务排队/取消/150ms超时与后续恢复已运行。普通/BOM配置均能选择实际自定义模型，六个全局/项目配置哨兵hash保持。持久不信任在两版各两次启动保持false。六个固定版本离线-e实际加载54条命令，显式缺包install以正确npm离线环境ENOTCACHED失败。启动读取hash不变不能证明App写回，因此统一SettingsManager写入仍开放。

**FACT — 隔离与设备**：全部实现/测试在本轮系统临时根进行。W1固定npm只读复制后归档，13579个文件逐一hash验证，交付无需依赖W1旧临时目录。用户auth.json未读/未复制，桌面.pi未修改；脚本只创建假凭证。物理手机和平板在devices输出中在线，本轮无输入/安装操作。专用AVD使用emulator-5594，ARM64 node在native bridge下无法找到已存在的libz.so.1，未运行目标App；日志保留，未认定为App或上游引擎缺陷。专用AVD已关机，最终清理以CLEANUP.json为准。

**FACT — 补丁**：唯一可集成补丁为patches/C1-v1-stable-partial-tool-results.patch，SHA256 `{patch}`。适用上文稳定基线，涉及2个文件：1个产品归并文件、1个使用原始帧的重放测试。独立目录check→apply退出0，应用后字节hash与受测版本一致，见patch-application.json。files/仅含这两个C1最终文件；不包含startup候选。未提交git，未构建正式APK。

**INFERENCE — 风险与维护**：当前证据支持集成候选的纯逻辑修复；依据是真实帧失败→同帧成功及完整逻辑检查。Android渲染/进程交错可推翻设备适用性，因此需C3按C3-INTERFACE.md补最终App证据。上游包和六个扩展无需生产修改；维护时保留固定版本和输入hash，在升版后重跑同一原始轨迹与压缩计数，不复制旧通过结论。

**FACT — 复盘**：真实恢复投影与预期投影不同、-e使用独立temporary npm缓存、MCP嵌套end与外层end不能合计、TypeScript类型不能用typeof判断，这些均在本轮暴露并补正。现有AGENTS的回源、真实调用、没有证据不得PASS、最小改动规则已覆盖；本轮未修改根规则。独立导入首轮result.json因脚本输出目录命名错误被后续版本覆盖；首轮stdout及原脚本保留，原JSON未恢复，不伪造原始记录。该失败及防复发办法见HISTORY-NOTES.md。
'''
(OUT/'REPORT.md').write_text(report,encoding='utf-8')
openrows=[r for r in rows if r['status']=='UNKNOWN' or any(k in r['closure'] for k in ['仍需','未执行','未编译','未覆盖','未另跑'])]
(OUT/'OPEN-ITEMS.md').write_text('# C1-v1 开放项与关闭条件\n\n**UNKNOWN**：以下条件未由本轮证据全部满足，不能作正式通过。详细原文逐行见COVERAGE-ROWS.md。\n\n'+''.join('- **UNKNOWN '+r['id']+'**：'+r['closure']+' 证据入口：'+r['evidence']+'。\n' for r in openrows),encoding='utf-8')
print('report written',len(report),'open groups',len(openrows))

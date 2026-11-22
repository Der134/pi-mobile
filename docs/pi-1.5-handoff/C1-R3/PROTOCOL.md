# C1-R3 真实链路与夹具来源

**FACT**：所有执行都绑定W3候选1.5.0资产及固定W1依赖，假凭证、独立home/agent/cwd/tmp、faux扩展加载见bootstrap日志。模块从真实候选dist导入，模型发送层受控；没有自写分类器返回值来证明上游行为。每次请求体/响应/事件在各目录，脚本入口见scripts/，命令/cwd/exit见logs/*command.json。

|证据目录|FACT 实际入口与计数|边界|
|---|---|---|
|local-r3|8解析输入切片；faux1调用/10delta；EIO1次后恢复1次；fork2002条/1open|故障只在真实fs边界注入，不改引擎实现|
|sessions-r3-v2|AgentSession28次model发送；普通工具1次、MCP tools/call1次；非法参数0执行；5查询×2搜索入口|同一实验按参数转换、工具顺序、排名、非ASCII四条件分行归因|
|workers-r3-v2|limit3并行3；limit1两个实际60s等待失败；下一任务恢复|Windows本地worker，不是Android进程验收|
|exec-default-r3|实际pi.exec输出258MiB计划流，保留268435456字节，杀子进程且非零|只断言Windows默认上限，POSIX SIGKILL仍开放|
|filesystem-r3-v2|真实grep1次+独立rg1次；path3例；extension loader1次|CR展示会净化，行号oracle来自独立rg|
|mcp-cli-r3|真实CLI8次，openUrl0，项目前后字节相同|不是外部OAuth，不是宿主SettingsManager替身|
|retry-r3|两种400 gateway各2次，数字1308仅1次|原数字ID/5242880 bytes/864503000及Vertex/代理记录单列|
|stream-state-r3|grammar3大小各1send；Bedrock2大小各1send，partial/终稿/加密reasoning/GC分配记录|Bedrock SDK send受控；不代表wire头或所有provider资源上界|
|adapter-extra-r3|Completions空白3次；真实Agent identity2次|Responses/Google旧调用经回源核验，不重做|
|sdk-r3|真实faux4次，MCP2次，包含codemode嵌套|独立published SDK，主入口和扩展映射分开|
|instructions-r3|multi-turn0/1/1，单turn0/0/1；每次保存实际prepareCompaction|前一summary存在且此后仅split turn的特殊边界仍开放|
|recovery-r3-v3|实际seed1send、resume1send、prepare1次|真实SessionManager fork到toolResult leaf，明确不是自然abort末帧|

**FACT**：压缩源为隔离真实引擎产生的会话，没有用户会话。instructions源只读来自C1/q-v3/seed-c1-litellm.jsonl；每案冻结模型、leaf、usage、compaction设置、扩展清单、prepare结果和完整本地响应。recovery源由本轮真实adapter生成，并用实际createBranchedSession选择leaf；源hash前后相等。它们不模拟用户真实历史的内容分布。

**FACT**：失败夹具保留：sessions-r3的noTools=all抑制自建工具；filesystem-r3错误期待显示CR；workers-r3缺codemode暴露；recovery-r3持续length响应造成反复续请求，已只停止本任务确切PID；recovery-v2的abort追加assistant终态不满足目标恢复前提。最终v2/v3分别修正夹具后重新执行，未把这些错误归因产品。大失败日志以无损gzip归档，原始长度/完整SHA和解压校验见COMPRESSED-RAW.json；不得自动运行失败脚本。

**FACT**：原304次重放继续保存在C1/R2；本轮只跑受影响6帧样例与空目录拒绝。捕获末帧交换只属于兼容性夹具；实时partial修复不承诺历史恢复。所有计数从实际记录而来，不能用表内期待值生成上游响应事实。

# C3接口交接：powerline与App配置写入

**FACT**：本轮真实文件交错为App委托机制先读placement=below，独立pi1.5.0进程执行固定powerline的`/powerline placement above`并落盘above，随后真实ConfigStore+mergeSettingsPatch提交App的旧快照，placement回到below。`main-task/raw/settings-race/race-result.json`记录前、中、后三份文件，原始RPC帧及重放脚本一并归档。该实验调用App的真实委托机制，不是SettingsManager实例或设备页面；它证明可发生丢更新，不测发生率。

**FACT**：ConfigStore只提供每文件进程内队列与原子rename；powerline是另一个进程的写者。C3在本轮回信确认未加入跨进程配置协调接口，也没有在其当前取消/进程任务中安排这项改动；不能把该回信扩成“所有可能入口均不存在”。源码依据consumer-audit/SOURCE-EXCERPTS.json的ConfigStore与SettingsManager，实际接口需求已发送C3。

**INFERENCE（待C3/C4共同实现的最小边界）**：RPC模式下powerline设置变更需要交给App既有SettingsManager提交并等待成功/失败回执，使这两个写者成为同一提交入口；终端模式维持其原路径。通道只覆盖本任务powerline设置修改，不携带auth/models/mcp或用户凭证，不引入移动JSON编辑器。若选择共同跨进程锁替代，也必须两边采用同一协议；单边队列不足。此处是接口需求，没有在本轮伪造新协议实现。

**UNKNOWN**：当前缺双方实际采用的通道及回执、项目只读边界和坏JSON拒绝的端到端证据。关闭条件是同一真实交错红例转绿、全局与隔离假项目未知键保留、解析失败不覆盖、cwd不漂移，并在获准独立设备入口中保存/复读。真实项目只读配置不得作为夹具写入；纯SettingsManager宿主测试不能替代跨进程和页面这两项证据。

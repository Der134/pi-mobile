# DS3 direct closeout script candidate

**FACT**：本候选要求同一最终debug APK提供隐藏本地`/probe-state <nonce>`；它由App实际EngineService查询get_state/get_tree，仅把白名单身份写到私有`files/ds6-current-state.json`。正式消息之前核新nonce、当前faux模型、当前单session及活动leaf；不得以发送后绑定代替发送前确认。

先在独立debug App中选定本轮专用新建空会话。每个全新case使用新空会话和新gate/evidence目录；同一case的resume继续同一session。不要在已有用户会话试验。配置相对路径按本候选根解释，建议DS6全部填绝对路径。`fakeProvider/fakeModel`须来自已准备的本地faux配置，不猜真实模型。

**FACT**：脚本不枚举全部session；只读实际App响应确认的路径。探针是本地命令，不是模型请求；审计区分localProbe、modelSend和原始总tap。恢复若出现意外草稿，阻断并保留，不会清除。

**UNKNOWN**：真实手机/平板A/B、页面截图、生命周期和185.17秒归因仍须root用同一冻结APK验证。候选仅有本机实际入口/fake transport证据；完整结果见上级REPORT.md。

执行例：`python -B -m ds3r1.cli case-a --config <absolute-config> --tag <unique-tag>`，模块搜索路径设为本候选tools目录。截图暂停后真正看图，再以相同身份`--resume --approve-visual <sha>`继续。case-b显式指定direct或bottom；每个新case先建新空会话。

**FACT**：上游DS3-R2曾在PowerShell 5.1签名策略拒绝后换pwsh 7运行。本轮不据此称策略已解决、不重试该wrapper；CLI跨进程和AST范围分列。严禁改ExecutionPolicy或换壳绕过拒绝。

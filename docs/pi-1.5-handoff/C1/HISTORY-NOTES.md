# C1-v1 原始失败和证据限制

- **FACT**：W4 patch以core.autocrlf=false检查失败；根据原文件CRLF改用true后先check再apply成功。C1补丁保留真实行尾，最初两份不可应用补丁在history/patches保留；唯一验收版本见patches/C1-v1-stable-partial-tool-results.patch。
- **FACT**：q/q-v2使用的预投影与自动overflow恢复投影不符，原单摘要预期实际落入split；保存原失败，最终使用真实_omitRecoveryAttempt+prepareCompaction，未重写分类器。q-final-*冻结精确响应序列，其他历史版本不作为最终序列冻结证据。
- **FACT**：f首次离线-e得到空命令表，不能判包已加载。实际temporary npm缓存路径初始化后f-v2才取得54条命令。explicit-install使用npm_config_offline而非错误的install --offline。
- **FACT**：MCP初稿tools:[]排除了所有工具；后续noTools:true保留扩展。初稿漏发session_shutdown导致进程不退出，按本轮PID和完整命令行核对后清理；最终c-v3正常退出。timeout首稿把嵌套MCP结束算作外层codemode结束，5误认3；按toolName过滤后复验3个外层超时及后续恢复。
- **FACT**：独立SDK导入初稿alias漏子路径/agent-core，补全直接SDK映射后六包导入成功。e-independent-v3仍写e-independent/result.json，覆盖了最初结构化结果；初次stdout保留3成功/3失败，原JSON未恢复。不得把当前JSON当作初次失败原文。今后同名输出目录已存在即应拒绝，或每次分配唯一目录。
- **FACT**：f-v2/sdk-view.json的declarationSource只是脚本写入的路径字符串，固定APK实际无该d.ts。Static/TSchema类型未编译，见SDK-BOUNDARY.json；typeof Static不是类型兼容证据。
- **FACT**：codemode工具返回的是转换后的图片块，不能把它当原始工具result.content使用；最初探针因此失败。按固定codemode文档修正后，c-classifier-v4真实read→classify→image成功。未改引擎。
- **FACT**：原80次流式探针记录同一进程累计峰值；a-fresh新增完整60个独立进程矩阵。原服务端回压等待留下监听器警告，a-v2/a-fresh已清理drain/close中未触发的监听器。它是探针实现问题，不归因于引擎。
- **FACT**：chat_reducer首次修复只接受runningTool=true，停止标记提前置false时仍丢部分结果；失败日志保留。最终按尚在飞的执行id接收更新，真实帧断言与完整逻辑套件通过。

**INFERENCE**：现有AGENTS关于真实调用、回源、没有证据不得PASS和最小改动已覆盖这些失败；本轮未产生必须修改根AGENTS的新规则。复盘仅写本交接目录。

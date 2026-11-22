# C1-R3 类型与独立SDK

**FACT**：固定TypeScript7.0.2/native win32 x64、TypeBox1.3.27、@types/node22.19.19及Pi六包1.5.0。严格样例编译使用strict=true、NodeNext；skipLibCheck=true，所以没有声称对第三方声明自身做完整检查。源码/依赖全哈希在FINAL-DEPENDENCIES.json，npm tarball原件与SRI在upstream-types-r3及相邻R2/upstream。

**FACT**：expanded-r3.ts编译14个TypeBox输入形状、16个schema builder、readonly/optional、Record/Unsafe、prepareArguments/outputSchema、type guard和应失败赋值；host-six-r3.mts编译六个当前/旧名称模块消费者及七个工具factory。真实extension loader另证这些映射及models子路径（filesystem-r3-v2），并非named Type运行时导入替代编译。

**FACT**：独立SDK使用published pi-ai主入口；sdk-negative应退出1/TS2305。MCP README普通JSON AgentTool wrapper实际调用McpClient/StdioTransport。官方codemode README原AgentTool未传参数类型，精简正确ESM脚手架后仍TS2322；参数schema提取并传入AgentTool<typeof codemodeParameters>后编译0。原红/绿源、命令和日志全部保留。真实faux Agent4调用、MCP2次调用，包含codemode嵌套MCP；见sdk-r3与types/sdk-r3-{red,green}.mts。

**FACT**：C1-R3-upstream-codemode-readme.patch仅改固定commit f9a26365568127461c47a07a37dcb42c140a3ac5的packages/codemode/README.md；不改engine压缩包。维护方式：后续升上游时先对同一README编译样例复测，若上游已修则去掉此文档补丁；不扩大API实现。

**FACT**：原R2 bootstrap把@types/node归档错误假设为package/顶层，但实际为node v22.19/，首次TS2688保留。独立修复只剥除实际第一层，保留内部目录。新目录完整重建与类型/SDK复跑见REPRO-VALIDATION.json；R2旧脚本未修改。

**FACT**：首次目录保留错误解包留下的额外嵌套目录，FINAL-types-node_modules.json如实记录全部文件；它不是有效模块解析路径。新目录使用正常归档布局，实际被解析的@types/node/index.d.ts两处SHA均为9f55299850d4f0921e79b6bf344b47c420ce0f507b9dcf593e532b09ea7eeea1。@types/node实际版本为22.19.19，不按归档顶层目录名猜测补丁版本。

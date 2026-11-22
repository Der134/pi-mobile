# DS5 接入更新（DS4-after-lead16-R2 补证轮）

**结论（FACT）**：R2 **不新增产品运行字节**。接收的 R1 run2 两份补丁与 82 成员 bundle archive 哈希不变：
- patches/product-source-schema-documents.patch 4fc5d6dcf952d4d0f7a098ce0c6113d00d7be138319a31585eaa53e99292d58c
- patches/product-runtime-modules-schema-documents.patch 631391a701051cf95a5147ad9703fdefbcc68827698f58a02af65b7c5898e3fc
- bundles/schema-documents-bundle-runtime.zip ddbd6a225e4132d478063864795819375137982d55d8a7449a7a23d453aacf87（2,197,399 B / 82 成员）

**新增可用证据（供 DS5 条件接入与复核）**：
1. 真实 SDK 入口：createAgentSession({customTools}) 红→绿与 AgentTool override 绿，见 checks/SDK-CUSTOMTOOLS.json、SDK-CUSTOMTOOLS-RED.json、SDK-AGENTTOOL-OVERRIDE.json。
2. 具区分力 registry 更新与旧缓存红例：checks/MODULE-REGISTRY-DISCRIMINATION.json。
3. 原九反例机制映射（expected/编号不变）：checks/ORIGINAL-NINE-MECHANISM.json、checks/NINE-PACKAGE-LEVEL.json。
4. 类型分层与六文件可复跑：checks/TSC-SUMMARY.json、tests/typecheck/（完整 tsc 未通过，只有严格 ai 样例与同环境 delta 通过）。
5. 构建预检与成员实核：build/（官方入口+companion+safe runner）、checks/PREFLIGHT.json、BASELINE-BUILD.json、PATCHED-BUILD.json、BUNDLE-IDENTITY-R1.json。R2 独立重建与接收 R1 archive 的 82 个成员哈希全部一致。

**DS5 仍需做的事（不变）**：
1. 用接收的 82 成员整体替换 pi-apk/dist/bundle（先删旧目录再放新文件，禁止混用旧 chunks）；保持 43 个 pi-schema 输入与 4 个本地修改模块不变。
2. 将 2 个运行模块（或产品补丁重放）同步到运行树；运行树源码用官方源码补丁。
3. 由 DS5 统一分配 assetVersion > 16 并更新 engine_manifest/冻结清单；不得沿用 16。
4. 重打 App 后跑完整 App 门；设备矩阵归 DS6。
5. 完整 coding-agent tsc、可分发 typed SDK 声明、case 1/2 metaschema 机制、动态 MCP 文档输入保持 UNKNOWN，不得由本轮外推为通过。

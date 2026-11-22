# C1-R5 复核和续跑入口

**FACT**：本轮未改产品，不重新拼装或构建已有 C1 候选；当前 R4 REPRO 路径已由 leader 修到工作区，预期 SHA 在 PATCHES.json，禁止再次 apply。原482、续做185、R3 736项已逐项核验，C3-R3 final-ui 的7文件匹配；25资产相对C1为23字节匹配、2既有CRLF差异，两代C3的25资产全部相同。来源：MANIFEST-CHECK.json、PRIOR-C3-SEVEN-ASSET-VERIFY.json、C3-R4-LATEST-BINDING.json。

1. 交付只读复核：在工作区根执行以下命令，核验 root SHA清单、ZIP每个成员SHA/CRC、134编号及owner与输入一致、15增量完整。它不修改报告、运行模型、HTTP、GC或设备。

```powershell
python -X utf8 F:/workspace/pi-mobile/docs/pi-1.5-handoff/C1-R5/verify_delivery.py
```

2. ai-016：先读 ai016/AI016-CONTRACT.md，四真实路径和已有释放样本在原位置；只读核验可用 ai016/verify_ai016.py。不要把其原HTTP脚本从交付目录直接执行，也不要进入历史临时根。确有新反例时，在新系统临时根按当前 ../C1-R4/REPRO.md 重建原固定输入，沿原适配/根布局运行对应入口，先保留红例再最小修复。
3. schema-001：schema001/KNOWN-DIFFERENCES.json 保留9项真实 expected/actual；SCHEMA001-SCOPE.md 给消费者及支持范围建议。现有9例不再机械重复。接受范围或指定上游修复之前，该行仍部分；完整规范符合必须真实 expected==actual，不能用预期失败退出0代替。
4. schema-007：先读 benchmark-platform/BENCHMARK.md 和 RESULT.json，精确版本/锁、机器、次数、命令、各阶段结果、资源和原失败均在该子包。若需后续同条件复跑，使用其官方入口步骤及全新系统临时根；不把基准开发依赖写进App，不以单轮比较宣称全局复杂度。Windows夹具失败与Linux原样复跑分开。
5. 033/038：按 benchmark-platform/PLATFORM-TASKS.md 在真实 ARM32/macOS执行，run-external.py每入口60秒外层，真实Node/平台和固定模块hash先验。不在Windows、ARM64或注入身份下凑输出。回交PID/PPID/PGID、warning/download、sentinel和后代状态及原日志。
6. OAuth：按 oauth/OAUTH-CASES.md 的四行及五供应商子入口分别执行。真实服务/账户同意/工具及计费范围未具备就停在所缺项；不复跑30受控URL，不读出或复制凭证，不用MCP结果替代供应商接受。设备部分只交C3/W6。
7. C3/C4：按 CONSUMER-HANDOFF.md 原owner续接；44路径明细在 consumers/FIELD-44.json/md。最新C3修复优先，C1不重叠改EngineService；设备仍C3→C2→C4。实际消费者/最终源/资产/APK/截图/写回复读必须可对应。

**FACT**：沿用的旧 C1 候选 analyze 为 No issues found，逻辑63/63；本轮新增App analyze/逻辑/runtime/构建0，复用边界在 REUSED-APP-CHECKS.json。这不覆盖 C3-R4新取消或C2-R5资产，后者由对应owner在最终冻结组合实测。

**UNKNOWN**：一期和C1最终验收仍依赖OPEN-ITEMS.json列出的真实平台、账户、设备、消费者及支持范围条件；交接步骤可执行不等于对应外部用例已经通过。归档复核后仅清理本轮已核验自有临时根，原审批拒绝目录不重试。

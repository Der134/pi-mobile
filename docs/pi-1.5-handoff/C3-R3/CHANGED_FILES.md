# C3-R3 交付文件

**FACT** 产品基线是上轮 candidate-source.zip；patches/C1-R2-chat-reducer.patch 增加 C1-R2 产品一行修复，patches/C1-R2-tests.patch 增加对应真实帧测试和 SettingsManager 宿主测试。补丁原始哈希与七个最终文件见 input-hashes.json、seven-files.json。

**FACT** candidate-source.zip 是本轮主组合源快照；source-before.json、source-after.json 和 after-retry-drift.json 对照源码冻结。pipocket-C3-R3-debug.apk 对应主组合；apk-binding.json、mirror-comparison.json 和各设备 installed-apk.json 记录对应关系。

**FACT** patches/startup-candidate.patch 与 patches/startup-retry-experimental.patch 仅供独立实验，未打入主 APK。startup-r3-experiment.py、startup-r3-checks.jsonl 和日志记录了其在新组合上的受控宿主检查。

**FACT** c1-device-fixture/ 是从 C1-R2/c3 派生的本轮隔离测试夹具：同一假 provider 注册在扩展中，图片路径只增加 debug 私有目录回退；未修改 C1-R2 原件。phone-c1-*/ 各独立保存尝试、界面、包哈希、失败和清理证据。模拟器和平板不能由手机结果替代。

**FACT** replay_combined.py 要求指定不存在的新输出目录，使用新系统临时目录，不覆盖本轮证据；它需同版 Flutter/Dart、离线缓存与原 C1 回放归档。prepare_r3*.py 和其他历史脚本是本轮执行记录，禁止直接重跑覆盖本目录文件。

**FACT** 以上旧段落描述修复前历史组合；当前最终主组合为 final-ui/candidate-source.zip、final-ui/pipocket-C3-R3-final-debug.apk。输入区产品与测试差异分别为 final-ui/composer-overflow-product.patch 和 composer-overflow-test.patch；最终检查及对应脚本均在 final-ui/。

**FACT** trace-only.patch、pipocket-C3-R3-trace-debug.apk 是单独的诊断版本，phone-c1-trace-* 为其对应设备证据；不能混同最终主 APK。

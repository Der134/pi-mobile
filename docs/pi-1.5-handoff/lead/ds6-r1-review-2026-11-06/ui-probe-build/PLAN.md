# 独立 UI 采集探针构建

**ASSUMPTION 假设**：只需要新的独立调试身份来定位 UI 采集，不需要修改 App 运行代码。若采集仍缺节点，由父会话继续定位；本构建不把采集可达或业务兼容写为通过。

1. [x] 固定输入 ZIP 哈希/完整性/路径，解包到唯一 D 根。验证：7deca59b…，622 成员，无越界或符号链接。
2. [x] 只改构建身份并沿用已核 DS5 asset17。验证：源 App lib 全量前后哈希一致；pi 与 manifest 逐字节相同。
3. [x] 独立复制缓存与设置进程环境。验证：Gradle/Pub/Android-user/LOCALAPPDATA 均落本任务 D 根，原共享缓存不作为写目录。
4. [x] 执行离线 pub get、静态检查与前台 build。验证：exit 0、No issues found、Built build。初版环境将 ANDROID_SDK_HOME 与 ANDROID_USER_HOME 同设而失败；堆栈定位后只保留后者，实际构建通过，原错保留。
5. [x] 验证实际新产物及耐久副本。验证：ZIP、包名、签名、arm64、五项资产与 kernel 对应本轮构建；D 源树保留交父会话。

**FACT 事实｜范围**：不执行任何设备命令，不读正式签名配置，不提交或发布；独立调试包不是 DS6 最终同包验收候选。

# DS2-R6 生命周期：直接修订交接

**FACT｜已修复可独立复现的期限错配**：`EngineService._observeStartEffect` 原先只等待前台服务确认 1 秒；固定源码的 Android `FgsCompletion.begin` 给原生确认安排的是 2 秒期限。自动恢复时，确认在 1.5 秒成功的受控平台调用会在原代码上触发 `RpcException: 保活不可用：清理未完成：等待超时`，错误终止自动恢复；新增测试使用真实 EngineService 入口且红例退出 1（`red.stdout.log`、`red.json`）。

**FACT｜修订与验证**：产品变更仅把前台服务确认等待改为 3 秒，给原生的 2 秒确认和回传留时间；标记操作仍为 1 秒，副作用队列、代际判据和无法确认停止时的拒绝逻辑均未改。原测试判据不变，修后同一测试退出 0（`green.stdout.log`、`green.json`）；分析 `No issues found`；生命周期与前台恢复两文件测试结果见 `lifecycle.stdout.log` 和 `lifecycle.json`。

**FACT｜固定输入与交付**：`PREPARE.json` 记录 FINAL16 来源 SHA256 `7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659`，并记录 DS2 R6 六个产品补丁逐个 check、apply 与后像哈希；`product.patch` 和 `test.patch` 分别基于 R6 产品后像与 FINAL16 既有测试，check、apply 后与隔离副本逐字节一致，完整哈希见 `PATCHES.json`。未修改共享 App 或已封存输入。

**INFERENCE｜推断范围**：此修订消除了 1–2 秒内正常收到的确认被 Dart 提前当作超时的确定问题；若 Android 线程实际无法在期限内运行、平台结果迟迟未返回、引擎进程或用户界面另有问题，此修订不能解决这些情况。

**UNKNOWN｜设备因果与完整关闭条件**：尚缺同一最终 APK 的 Android 启动请求、服务确认、引擎帧及停止过程的对应时间证据；不能认定 R6 卡死由此造成，也不能认定设备通过。D1/D2 原始证据持久化、D3 原夹具、D5/D6 测量、所有手机和平板与最终集成验收仍需真实运行验证。平台通道超过 3 秒仍会按既有保护行为报未知，迟到调用不得越过串行队列；不要将停止失败直接伪装成成功。

**FACT｜验证边界**：宿主时序测试通过可控的平台延迟模拟确认，并非 Android 实际计时；未操作设备、未连接外网或模型、未读取用户凭据、未提交或发布。完整项目逻辑门与最终 APK 的设备验证不由本分支代称通过。

**FACT｜专用调试包**：R6 组合再 check/apply 会话目录链接补丁，前后像匹配且本修订后像不变（`INTEGRATION.json`）；离线构建成功（`BUILD.json`），合并后 `dart analyze` 零问题。`pipocket-ds2r6-lifecycle-integration-debug.apk` 的 SHA256 为 `25f6b7bd047765c1693a44f8766127e29e7109f57a5b83f497a4f61dfc8ed2bc`，独立包名 `com.pipocket.pipoc.codexlifecycle.debug`，构建使用本任务新生成的调试签名；APK、ZIP、五项引擎资产和两个原生库核验见 `APK-VERIFY.json`，包内引擎资产版本仍为 16。首轮 Flutter 构建因 Android Studio `.home` 缺失失败，原文在 `attempt1-build.stderr.log`；改用本任务独立 LOCALAPPDATA 后重试成功。该包供设备调试，不是正式版或覆盖升级包。

**FACT｜组合测试**：APK 对应产品源码的 SHA256 见 `SOURCE-HASHES.json`。在同一产品组合树另外 check/apply 会话链接测试补丁，独立运行三个真实 Flutter 用例，3/3 通过（`INTEGRATION-TEST.json`、`integration-test.stdout.log`）；测试补丁未改产品源码。

**UNKNOWN｜临时根清理**：本任务唯一 D 盘根保留，以便设备验证期间必要时用同一独立 debug 签名重建；完成相关验证并归档必要证据后按项目规则清理。此保留不涉及其他 worker 的目录。

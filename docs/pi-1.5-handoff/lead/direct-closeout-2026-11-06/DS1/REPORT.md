# DS1-R2 独立复审与直接修复

**FACT｜结论**：R2 已修原版本/完整性分类反例，但仍有实际隔离残留退路与初始化迁移写者。本轮直接修复这些路径，取消所有安装前裸写，补上 App auth 共同锁及正确 stale 策略；另修两个未 bundle 引擎模块的初创竞态。没有修改封存 DS1-R2、共享 App、用户配置或设备；没有模型/授权/计费请求。

**FACT｜边界**：本目录产品补丁、后像、命令和原始输出可供 root 合并；这不是最终 APK/Android 通过。实际 APK CLI 走 bundle chunks，本轮两个 dist/core 模块的红绿不能替代 bundle/CLI；root 与 bundle_runtime_closeout 正负责实际入口对齐和最终资产。Android 本地库准备和 lens 与配置保存的解耦由 root 在组合候选处理，本轮 Windows 假 native 边界不证明 Android 链接依赖齐备。

## 输入与改动

**FACT**：DS1-R2 SHA256.json 自身 `5897d58ee84762af367fea28bd0e30099d6bc9d7c0c0e19e3db9f41cf9657e95`，82 成员逐项双读匹配；C3 source `9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c` 解包、R2 cumulative 产品/测试 check→apply、20 后像匹配，离线依赖准备成功。见 INPUTS.json。

1. **FACT**：`EngineSetup.hasRuntimeAssets` 原来未计实际 `forceResetBundle` 创建的 `asset-quarantine-*`。真实旧 pi 持锁、资产被实际隔离后，R2 判无资产、App 裸写 appProbe，旧 pi 提交后丢字段。`red-quarantine-proof.json` 保留锁存在、进程仍活、文件变化及丢字段；修后拒绝写，`final-green-quarantine-proof.json` 字节未变。现在分类计隔离及共同锁，但分类本身不再授权裸写。
2. **FACT**：旧 `_ensurePiHome` 在实际 `extractPi` 的已装分支直接迁移 settings。真实 pi 持锁时迁移改字节，随后 pi 提交恢复旧默认对。`red-migration-proof.json` 为红；现在 settings 种子和旧默认迁移由 `SettingsManager.ensureInitialSettings` 在共同锁内判断提交；公开 `extractPi` 先安装运行资产再初始化 home，避免迁移反向准备资产的递归。绿例保留 pi 字段并删除旧默认对。
3. **FACT**：依 root 决策彻底删除 `_preInstallSettingsWrite`。新增 `EngineSetup.prepareSettingsRuntime` / `EngineStartupIo.prepareSettingsRuntime` 只准备 APK 已有 pi/npm 依赖，不初始化 home；首次保存随后仍走同一个 Node proper-lockfile helper。准备失败明确失败、原字节不动；不启动常驻引擎、不触网。`final-green-first-save-proof.json` 实际安装归档、保存成功、引擎仍 stopped、未写 models-store；坏 manifest 用例拒绝写。
4. **FACT**：App auth save/delete 原先未参加真实 `FileAuthStorageBackend` 锁，两个真实 holder 红例分别丢保存条目、恢复已删条目。已给两写入口传共同事务。真实异步 auth 锁 stale=30s，其默认心跳可能到 15s；原 settings helper 的 10s 会在 11.2s 误回收仍活的 auth holder。固定 auth.json 目标采用 30s stale，settings 仍 10s，等待预算仍 5s。`auth-red/green-*` 三例原判据红→绿，不输出任何凭证内容；只使用自产假文档。
5. **FACT**：未 bundle 引擎 `FileSettingsStorage.withLock` 在缺文件时先 fn(undefined)，写前才拿锁。真实 pi 回调停 3s，App helper 创建字段后又被 pi 覆盖，`engine-create-red-proof.json` 丢 App 字段。模块现在 mkdir→先锁→exists/read/fn/write，绿例锁内保持缺文件、两字段都在。
6. **FACT**：未 bundle 引擎 `FileAuthStorageBackend.withLock/withLockAsync` 原在自己拿锁前 ensureFileExists。App helper 持有缺失目标锁时，真实 backend sync/async 都先建 `{}`；两调用现移到各自拿锁后、读 current 前。`auth-init-red-independent-*`→`green-independent-*`：sync 正确 ELOCKED 且不写，async 等锁后合并并保留 App 字段。没有假 fs 或修改原判据。

## 验证

| 检查 | 实际结果 | 证据 |
|---|---|---|
| 新 settings 隔离/迁移红 | **FACT** exit 1，2 反例成立 | red.json、red-*.json、red.stdout |
| 最终 settings 实际入口 | **FACT** 5/5，exit 0，69.53s | final-green.json / stdout；首存及原两例 proof |
| App auth save/delete/async stale | **FACT** 3 红→3 绿；green exit 0，63.15s | auth-red.json / auth-green.json 与各 proof |
| 原 R1 合同 | **FACT** 6/6，exit 0，44.98s | REGRESSIONS.json、r1-contract.stdout |
| R2 分类/恢复入口 | **FACT** 6/6，exit 0，66.10s | REGRESSIONS.json、r2-exceptions.stdout |
| leader 旧复审输入 | **FACT** 类型预期更新后 exit 0，8.98s；持锁/字节/丢字段断言未改 | TEST-ADAPTATIONS.json、LEADER-CLASSIFICATION-PROOF.json |
| 引擎 settings 首次创建模块 | **FACT** red exit 1→green exit 0，13.15s | engine-create-red/green.json 与 proof |
| 引擎 auth 首次创建模块 | **FACT** 2 红→2 绿；green exit 0，18.02s | auth-init-*-independent.json 与 proof |
| 最终静态分析 | **FACT** exit 0，`No issues found!` | FINAL-CHECKS.json、final-analyze.stdout |
| data_safety 组件回归 | **FACT** 19/19，exit 0 | FINAL-CHECKS.json、data-safety.stdout |

**FACT**：没有重复完整 logic / 99 runtime / 15 harness；最终组合由 root 统一重跑。第一份 settings 红仅两个原反例；后来三项种子/首次保存用例是新增绿覆盖，不假称五项都有先前红。两例原红源码由本任务编辑记录还原并保留 `leader_settings_closeout_red_test.dart`，出处见 RED-TEST-SOURCE.json。

**FACT**：原 R1 fixture 增加显式 `prepareSettingsRuntime` 边界，随后仍执行真实 helper；实际资产准备另由新首存用例验证。R2 fresh 的新约定是有效归档先准备 helper、坏 manifest 拒绝写，旧“无锁也保存成功”已由 root 明确改变。原四类 holder/字段/恢复断言保持；leader 旧文件保存在原交付不动，新副本只更新过时异常类型并去冗余 import。

**FACT**：首次 engine 测试曾在私有 engine 复制尚未完成时被误启动，仅报测试文件不存在；原输出存 HARNESS-FIRST-*，不计产品红。复制完成后才得到有实际 proof 的红。早期 auth-init 用例依赖先前已准备的自产支持目录，后来改为每例独立初始化；最终只采用 independent 两组结果，早期输出存 INITIAL-FIXTURE-*。

## 合入顺序

1. 对 C3 上 R2 后像先 check→apply `product-settings-closeout-on-ds1-r2.patch`，再 `product-auth-common-lock.patch`。共 5 个 App 产品文件；前后像分别见 SETTINGS-PATCH-VERIFICATION.json、AUTH-PATCH-VERIFICATION.json。`files/` 为 settings 阶段后像，`auth-files/` 为随后两文件后像，`final-app-files/` 是最终五文件。
2. root 的 DS2 组合要逐块保留 lens ensure/reset、恢复入口、错误栈；`EngineStartupIo` 同时保留 DS2 ensureLens 与新 prepareSettingsRuntime。禁止用本目录完整文件覆盖另一线代码。
3. 测试补丁分别为 `tests-settings-closeout.patch`、`tests-auth-common-lock.patch`、`tests-existing-contract-adaptation.patch`、`tests-engine-first-create.patch`；均已 check/apply+字节复核。新测试及夹具需要显式设置本目录各 run 脚本列出的环境，不能把 skip 或 wrapper 退出码当测试退出码，实际 child exit 记在各 JSON。
4. 引擎两个模块补丁为 `engine-settings-first-create.patch` 和 `engine-auth-first-create.patch`。各有精确前后 SHA 和 module 后像；已经同步 root/bundle_runtime_closeout。必须再对齐真正 bundle 方法并验证实际 CLI，之后才能进入新的资产，不冒认这一步已完成。

## 剩余范围

**UNKNOWN**：实际 bundle/CLI、最终资产、Android helper 本地库与生命周期、手机/平板首次保存/错误可见性/锁预算/杀后回收证据不在本子任务内，由 root 继续执行，不能拿 Windows 结果代替。

**FACT**：MCP 两方无共同锁的来源已交 root：App `_updateMcp` 与 pi `dist/extensions/mcp/config.js` 的 `editMcpServers`；root 负责实际模块/bundle/App 一起修。模型 `ModelRegistry` 是只读 facade，`ModelConfig.load` 读 models.json；没有据此宣称任意外部写者不存在。engine_args/models 的跨进程范围由 root 基于真实写者继续判断，非本补丁关闭。

**FACT**：auth 和 models 路由仍是既有分步保存，保留 `CredentialPartialFailure`，不宣称跨文件原子；data_safety 部分失败/重试回归已过。未新增库、配置开关或供应商。

**FACT**：本轮只在自己的新 TEMP 和本目录写文件。共享仓/原 R2 收尾复核见 FINAL-DELIVERY-CHECK.json；临时目录清理状态见 CLEANUP.json。旧拒删根没有触碰，不因本报告授权任何重试。

**FACT｜复盘**：现有 AGENTS 的实际入口、共同配置入口、先 check 再 apply、无证据不通过足以覆盖本轮，不新增永久规则。可复用教训是共同锁必须覆盖文件不存在时的初始化、异步持有者的 stale 必须一致、模块测试不能替实际 bundle 入口。

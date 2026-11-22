# C3 交接：部分完成，不具备集成验收条件

**FACT**：共享 App HEAD 为 `7182ed947b97aba909dd39858d0ac0455b53262f`，开始与结束时跟踪文件状态为空；根 HEAD 为 `69ec483749f2139a548b6e2de4df968ca04e81b9`，根仓库已有多项工作，原始状态分别保存在 `root-status.txt`、`app-status.txt`。未修改共享 App 或桌面 .pi，未读取或复制用户 auth.json。依据：各状态文件及执行范围。

**FACT**：`input-verification.json` 逐条验证 lead 清单 130 项，均匹配；`inputs.json` 和 `tracked-input-hashes.json` 记录直接输入和共享仓库 574 个跟踪文件完整 SHA256。W4 v2 为 `ca4bd7757538cc703e4fe20c6f04582f612a0cd5b47909a8b536b3efecc09282`。W3 候选 pi.tgz 为 `65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c`。隔离副本顺序为 W3 文本、复制 pi.tgz、W4 v2、stable，各 check/apply 均 0；manifest 13/1.5.0，见 `baseline.log`。startup 候选随后单独应用用于验证，不是稳定修复结论。没有叠加 dialog-route。

**FACT**：`status-tests.patch` 相对上述 stable 基线可应用（`patch-check.log`），涉及 `app/lib/async_runs.dart` 与 `app/test/logic/async_runs_084_test.dart`。有状态文件但空或损坏时，旧的结束日志和退出码不再把它显示成成功；没有状态文件时保留旧逻辑。测试以归档的真实 failed 日志、terminal 为基础，损坏和空 status 是合成输入；paused/partial/rejected/未知也仅是合成状态检查，不代表上游实跑这些终态。`async-expanded.log` 退出 0。`files/` 为该补丁结果，不包含 startup 修改。

**FACT**：在 Windows Node v24.21.0、固定 pi 1.5.0 和 pi-subagents 0.84.0、隔离 agent/home/cwd/tmp、本地 faux 下，前台子任务输出 `W4-CHILD-OK`、exitCode 0；后台完成及按 ID 停止分别显示 complete 和 stopped，运行器随后均记录 exitCode 0。`runs/` 保留原始协议及 run 目录，`runs/final-runs/` 保存稍后复读的终止文件。`rerun.ps1` 使用本目录归档的 fixed-npm.tgz、W3 资产和 faux 配置；`replay.log` 记录重跑后台 complete、退出 0。`environment.json` 记录该宿主环境；它不是 Android 环境。faux 为本地零计费，不代表真实联网模型。

**FACT**：W4 原始 Android 日志记录 node 堆接近 611.7 MiB 时抛出 JavaScript heap out of memory，另一次在 Termux 私有 tmp mkdir 报 EACCES（输入原始文件哈希见 inputs.json）；stable 已为 RPC 和 CLI 注入私有 cache TMPDIR。当前宿主 runtime 测试 33 项通过，包括私有临时目录写读与旧代际隔离（runtime.log）。早期阶段 W4-followup 的 Android 写读仅有转录；后续手机原始复测已补在本文“物理设备补测”及 phone-debug-env.json。无足够设备测量区分物理内存、默认堆上限和六包加载成本；没有全设备 1400 MiB 策略。

**FACT**：`analyze-postfix.log` 为修改后 `dart analyze` 零问题、退出 0。原完整套件保留退出记录 61/62、退出 1（logic.log）；asset_bundle 测试在 259 秒左右仍前进，但源码末段会创建并读取名为 auth.json 的测试文件，当时将“禁止读取用户凭证”误解为禁止该文件名，因而主动中断（asset-stop.txt、asset-test.log），并非记录为产品缺陷。其余 61 文件通过；该套件进行期间本补丁仍在修改，不能代替最终版本的完整套件。离线依赖解析及 Flutter 测试改变隔离副本锁文件，最终运行时锁版本存 `pubspec-tested.lock`；与共享锁不同，运行结果受此限制。

**FACT**：模拟器单独创建，debug APK 哈希 `6d24e5bc3c71dd6b93cb2c61bc16e5cd487b4a72fcec44a5437d110acf58a22d`，资产完成安装；点击启动后系统权限窗口成为前台，项目的前台包名断言失败，界面操作停止。该早期阶段模拟器已关闭、尚未操作两台在线物理设备；此句是历史状态，后续物理补测见本文末节。该 APK 含 startup 候选但不含本次状态补丁。依据 emulator 日志、截图及界面树。

## 尚未关闭及关闭条件

- **UNKNOWN**：含最终状态补丁的 Android 候选前后台委派、实际子进程身份/cwd/PATH/PI_SUBAGENTS_TEMP_ROOT、缺 node、不可写目录、取消、父进程退出与重启、快照恢复仍待验证。旧正式 App 的前后台真实请求、未含状态补丁的候选手机后台及私有 TMPDIR 写读已有末节证据。需构建最终候选，用真实包和本地 faux 逐项运行并归档退出及 status/log/terminal；手机、平板分别验收。早期模拟器权限窗口不能当作手机当前阻塞。
- **UNKNOWN**：startup 候选是否能恢复超过 8/10 秒的启动、60 秒是否足够、失败后重试以及是否覆盖正在变化的聊天。需要控制响应延迟、失败、停止重启和过期代际，实际观测命令与聊天后再决定最小修复；本轮未把候选视为通过。
- **UNKNOWN**：paused/partial/rejected 的真实终态、0.77 真实运行兼容、缺日志/terminal 的各实际终态。需要真实生成固定版本对应 run 并保存完整样本，核对状态；合成断言只验证应用解析。
- **UNKNOWN**：内存处理方案及 Android 受控后台失败是否关闭。需要对同设备测无包与固定包加载的进程内存、堆限制、可用内存和失败时退出记录；在实际引擎调用链验证私有目录及子进程，再据测量确定最小处理。
- **UNKNOWN**：最终完整逻辑套件。需要在固定依赖及最终代码上完整重跑并记录退出码，同时重跑 analyze 和相关运行测试。测试只在自建系统临时目录读写 auth-canary（asset_bundle_test.dart:49、280–286），不涉及用户凭证，无需另行授权，不应改名、跳过或删减保护语义断言。
- **UNKNOWN**：C2/C4 的明确环境接口尚未提供；接收后只通过 EngineService 和 SettingsManager 整合并验证。

## 命令与记录

**FACT**：仓库根 cwd `F:/workspace/pi-mobile`：git HEAD/status、Get-FileHash、逐项清单核验，见 `inputs.json` 等；isolated repo cwd `<系统临时>/repo`：`git apply --check` 后 `git apply`；app cwd `<系统临时>/repo/app`：`flutter pub get --offline` 退出 0、`dart analyze` 退出 0、`powershell -File ../tools/run-logic-tests.ps1` 退出 1、`dart run test/logic/async_runs_084_test.dart` 退出 0、`flutter test test/runtime/engine_lifecycle_test.dart test/runtime/engine_temp_test.dart --reporter expanded` 退出 0。`rerun.ps1` 写明本机委派完整环境初始化及运行命令，执行记录 `replay.log` 退出 0。资产测试另行运行并因上述理由停止，退出 -1。

**FACT（复盘）**：首次使用 Windows tar 解包含中文路径的仓库归档失败，改用 Python tarfile 后成功；补丁首次经文本输出转换行尾导致检查失败，改为保存 git 原始字节后检查通过。现有规则已经覆盖字节校验与如实记录，无新永久规则建议。

**UNKNOWN**：系统临时目录清理未完成。自动审批拒绝删除本轮目录，返回原因仅为 blocked by policy；目录位置和存在状态见 cleanup.log。归档材料已保存在 C3，待允许的清理方式可用后按该路径核验并清除。

## 2026-11-05 物理设备补测

**FACT**：用户授权物理设备与真实模型后，手机实际版本 1.4.3/252。初始模型是 opencode-go/deepseek-v4.1-flash、low；该模型档位菜单没有 off。列表中的 deepseek/deepseek-flash 显示名称为 DeepSeek V4.1 Flash，选择后显示 off；以此作为父模型发送两条真实请求。前台 delegate 输出 C3PROBEOK、mission completed（phone-result-expanded.xml）；后台 run 026c422d-df15-4bc1-9c68-b5f7d1344da2 在团队详情实际显示 C3BACKGROUNDOK、已完成（phone-bg-detail.png），界面显示后台合计 <$0.01。父模型显示 off；子代理实际模型及思考档位未独立核验，不能由父模型状态推定。模型曾先试不存在的 general 角色并失败，后使用 delegate 成功。测试结束恢复 opencode-go/deepseek-v4.1-flash、low（phone-original-restored.xml）。键盘因输入探针触发切换，已切回讯飞并复读当前系统输入法（phone-ime-restore.txt）；起始输入法身份依据首次键盘截图的外观判断，非起始系统设置读取。

**FACT**：手机独立 debug 包安装前不存在，版本源为 lead startup 候选 APK SHA256 6d24e5bc3c71dd6b93cb2c61bc16e5cd487b4a72fcec44a5437d110acf58a22d，不含本次状态补丁；未覆盖正式 App。载入 W3 1.5.0 资产及固定 npm 的 pi-subagents 0.84.0，faux provider 使用假凭证与离线本地响应。首次脚本因 engine_args.json 错放 pihome 而出现 No more faux responses queued；依据源码修正到 files/engine_args.json，停止并重启调试应用后重试。三个真实后台运行 complete、输出 W4-CHILD-OK、runner exitCode 0，逐运行 status/terminal/output/events 在 physical-2026-11-05/runs，完整私有测试 run 目录打包为 phone-debug-runs.tar。该脚本由于 before_agent_start 重置 faux 队列发生多次委派；这是夹具行为，不能作为产品需重复执行的依据。每个真实 complete 状态单独在本次修复解析器下去掉 log/terminal 后保持已完成，phone-status-test.log exit 0。

**FACT**：手机 debug 引擎 Node v26.4.0 的 os.tmpdir 和 TMPDIR 指向应用私有 cache，实际写读 content=ok，engine 日志记录冷启动 02:03:44、探针 02:03:52。重启后 02:05:12 到 02:05:13 再次得到探针状态。该配置仅一包加载，不能证明 60 秒对六包冷加载足够；没有采集 Android 子进程完整 PATH、可用内存和堆限制。调用 shell 授予通知权限被设备拒绝，启动仍在目标应用前台运行。以上源文件见 phone-debug-env.json、phone-debug-engine-final.log 和 phone-debug-permission.log。

**FACT**：测试结束调试包卸载退出 0、传输文件逐个删除退出 0，包列表和 npm 路径复查为空，正式应用重回前台，屏幕 1440×3168（phone-debug-cleanup.log、phone-restored-final.png）。实测请求生成了用户可见测试会话及后台历史，未删除已有或测试会话。平板 1.4.4/253 在线，独立调试包安装返回 INSTALL_FAILED_USER_RESTRICTED: Install canceled by user；没有绕过或覆盖安装，候选平板运行 UNKNOWN（tablet-debug-install.log）。

**UNKNOWN**：本次未证明 0.84 实际 cancelled、paused、partial、rejected、父进程退出恢复、缺 node 和不可写路径；未证明真实模型在 1.5.0 候选内完成委派；未测平板候选、完整 1.5.0 慢启动/超时/过期代际、内存边界或完整逻辑套件。关闭条件仍见上节。物理设备观测不改变候选仅供局部集成的结论。

> **FACT（leader 更正，2026-11-05）**：本轮只修正合成凭证测试的授权解释及早期/后期证据时点；中断、安装拒绝、清理拒绝等原始记录均保留。修订前报告与清单见 ../lead/C3-review/before/；独立复核和续做要求见 ../lead/C3-review/REVIEW.md。

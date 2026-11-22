# C3-R2 阶段性交付：未完成，不能用于正式升级验收

## 固定输入与候选

**FACT**：根仓 HEAD `69ec483749f2139a548b6e2de4df968ca04e81b9`，App HEAD `7182ed947b97aba909dd39858d0ac0455b53262f`；App 跟踪工作区无差异，根仓和 App 均有既存未跟踪内容，完整原始状态见 `root-status.stdout`、`app-status.stdout`。未触碰其他 worker 的目录、用户凭证、桌面 .pi 或正式 App。

**FACT**：修订版 C3 清单 293/293 和 W4-followup 清单 130/130 哈希匹配（对应 `*-input-check.json`）。C3 直接输入 28 项有 27 项匹配；唯一变化为根 `TODO.md`，C3 旧值 `901214d4002ed5a77a107c8fd4327a8beda527a6bd59ba5d63ebea0d0da39ab2`，本轮建基线时 `87a1133ff90344ab9d96b5ce67726be7b7b6d3c74f32e1d3ddd6a0735dc66eb7`，后续核对时 `af3135e7b8aeae77cf712e051d2063d288a5281a48839cd12f1749821b31f0bd`，收尾时 `54dfafe8c567ddf8a641bac2eeacdd4fe9c7d26ddaedc01d06f7974cfd3b8501`。来源：`input-hashes.json`、`prior-input-check.json` 及收尾 Get-FileHash。本轮没有覆盖该文件；其变化的写入者未确定，收尾后仍可能继续变化。

**FACT**：按共享跟踪基线 → W3 文本 → W3 pi.tgz → W4 v2 → stable-fixes → C3 status-tests 的顺序重建；四个补丁均先 check 后 apply，各退出 0，见 `commands.jsonl`。资产复读 13/1.5.0；`pi.tgz` SHA256 `65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c`，W4 v2 SHA256 `ca4bd7757538cc703e4fe20c6f04582f612a0cd5b47909a8b536b3efecc09282`。startup 候选没有合入本轮主测试版本；另一份独立副本 check/apply 均 0、静态分析退出 0（`startup-experiment.log`、`startup-analyze.log`），不能据此认定实际启动修复通过。没有重复叠加 dialog-route。默认 sandbox 临时目录创建子目录失败 WinError 5，随后使用系统用户 Temp；失败原路径是 `C:\Users\12648\AppData\Local\Packages\sandbox.{dc98248a-469e-4e17-87d4-c50b901cec3e}\AC\Temp\pipocket-C3-R2-ancnic4h`。源码及锁的起止清单见 `candidate-files-before.json`、`candidate-files.json`：唯一新增文件为 Flutter 崩溃日志，原有候选文件哈希未变。

**FACT**：锁文件两个历史版本仅行尾不同；实际解析差异为零，本轮使用共享 LF 锁。依赖准备及工具链限制见 `DEPENDENCIES.md`。

## 已执行检查

| 检查 | 结果与界限 |
|---|---|
| **FACT** analyze | 固定基线 `dart analyze`：No issues found，退出 0；`analyze-final.log`。 |
| **FACT** 完整逻辑 | `tools/run-logic-tests.ps1` 运行结束，61/62、退出 1；`asset_bundle_test.dart` 在 kill-between-swaps 子进程应退出 17 的断言失败。其余文件包括 `async_runs_084_test.dart` 通过；见 `logic-final.log`。未进入该完整测试的后续 canary 断言。 |
| **FACT** 失败复现 | 独立 `exit17.dart` 和父进程 `Process.run` 最小复现：Dart 子进程实际退出 `-1073741816`（`0xC0000008`），无 stderr；Python `SystemExit(17)` 的控制检查返回 17。原测试失败文本未输出子进程实际码，故不能断言这是唯一根因；保留 `exit17*.log`、`kill-seam*.log`。首次单独 seam 因未创建目标目录而失败；重试在自建目录内执行。 |
| **FACT** 合成 canary | 另行用真实资产和 `EngineAssetTransaction` 在本轮自建临时目录测试首次安装、强制重置、重装，合成 `auth-canary`、session 和 settings 三次复读均未变，退出 0；`canary-probe.log`。这是补充测试，不能补写完整套件通过。 |
| **FACT** runtime | 初次 SDK 复制缺版本文件报错，补齐后缺 Gradle wrapper 下载失败；最后两个真实 Flutter 测试文件在加载时连接 127.0.0.1 listener 失败，结果未进入断言（`runtime.log`、`runtime-retry.log`、`runtime-final.log`）。**UNKNOWN**：最终 runtime 行为，需要可用回环环境完整重跑。 |

**INFERENCE**：Dart 单独 exit 异常与资产子进程断言失败相吻合，提示本次测试环境的进程退出行为是优先排查方向；能否由其他运行环境恢复正常，或产品仍有独立问题，需在正常环境重跑原始完整资产测试才能判定。

## 受控 faux 运行链：仅 Windows

**FACT**：源固定 1.5.0 / pi-subagents 0.84.0，Node v24.21.0，独立 home、agent、cwd、tmp；父、子均用本地假 `w4faux/w4-model`，未使用真实凭证或计费模型。`probe-faux.ts` 不再在 `before_agent_start` 重置响应队列，每个用例独立进程初始化一次。`faux-foreground`、`faux-complete` 和 `faux-stop` 分别保留真实 JSONL 摘要、tool、status、output、terminal 及时间；各用例实际观察 subagent start/end 均为 1/1，父进程退出 0。前台 run `0207b3e0-9a44-480d-a31e-1299df6caa38` 输出包含 `W4-CHILD-OK`。后台 run `fa5847c4-3e3d-4852-b3f3-a4cdbaa2ffd0` state=complete，output 含标记，terminal=observed、runner exit 0；`faux-complete/complete-summary.json`。

**FACT**：停止用例 run `9ce15829-cfad-4406-8ac6-0080dfe8d500` 在 running 时发送一次按 ID 停止，status=stopped；terminal 总状态为 `unknown`、原因 `writer-close-unverified`，其中记录 runner closeObserved 和 exitCode=0。此记录不能作为所有子进程均已终止的证明。实际 parent PID、runner PID、开始结束时间、run ID 在各摘要/status；没有采集全量环境变量或用户凭证。子模型思考档位没有独立元数据，不能由父配置推定。

**FACT**：`EngineService` 在候选源码 `files/app/lib/engine_service.dart:916` 从 `supportPath/engine_args.json` 读取参数；不是 pihome 推断路径。0.84 固定源码 `upstream/subagent-runner.js:3121–3143` 在中断请求处理时转为 paused；`:4645–4651` 根据实际结果证据等条件决定 partial。**UNKNOWN**：本轮未产生真实 paused、partial、rejected；不凭合成枚举声称实跑。还需按该固定版本实际入口生成并保留完整 run；rejected 的具体可达范围尚需继续核对。0.77 未找到本轮可用的真实历史样本，必须取得归档真实 run 或隔离运行后再判断。

## Android、启动与内存

**FACT**：ADB `D:/Android/sdk/platform-tools/adb.exe` 版本 37.0.1；两次 `devices -l` 均因无法连接/启动 daemon 退出 1，见 `adb-version.log`、`adb-devices.log`。没有重置网络、杀共享服务或触碰设备。独立 debug 镜像前台构建及重试均因隔离 Gradle 缓存缺少 9.3.1、`services.gradle.org` DNS 不可用失败；日志有 Gradle exit 1，Flutter 工具本身返回 `-1073741816`。没有 APK，不沿用旧包冒充新包。仅检查项目指定 keystore 存在，没有读取或使用发布签名。

| 目标 | 本轮状态 / 关闭条件 |
|---|---|
| **UNKNOWN** 手机 `3B1647011PA00000` | daemon 不可达，无法核对在线、安装、界面、配置或历史测试记录；恢复 ADB 后在新 debug APK 中按要求逐项验收。 |
| **UNKNOWN** 平板 `02888C1205441540` | 同上；历史安装被拒不能推断原因。恢复后先看系统安装确认及策略界面，按正常流程处理。 |
| **UNKNOWN** 模拟器 | 本轮未运行；不可替代手机或平板。 |
| **UNKNOWN** 生命周期 | Android 前后台完成、取消、正常/异常父退出、快照恢复、缺 node、不可写路径、各子进程退出和无残留均未验证。需候选 APK、隔离注入和逐 run 状态/截图/退出记录。 |
| **UNKNOWN** 慢启动 | startup 候选在单独副本 check/apply 和静态分析通过；六包冷启动、迟到/超时、重试、代际与用户编辑/切会话未复现。需在实际调用链先复现再最小修复并重测，60 秒不当作结论。 |
| **UNKNOWN** 内存 | 未测同设备无扩展/单包/六包内存、堆上限、系统可用内存或故障归因；不得直接套用 1400 MiB。 |
| **UNKNOWN** 外部接口 | 尚无可核实的 C2/C4 环境接口；若有依赖，需明确字段、路径、调用方后再合并。 |
| **UNKNOWN** 真实模型 | 未找到本轮可核实的候选真实模型计费授权，未发真实请求；历史正式 App 1.4.3 结果保留在 C3，不代替 1.5.0。 |

## 清理与收尾

**UNKNOWN**：正式 App 中历史测试会话及后台记录尚未复读或清理。已知后台测试 ID `026c422d-df15-4bc1-9c68-b5f7d1344da2` 和探针文本 `C3PROBEOK`、`C3BACKGROUNDOK` 来自 C3 原始报告；不能据此删除混合会话，必须恢复 ADB 后核对精确 ID、内容和独立安全删除入口，再删除纯测试记录并复读。输入法、模型和正式 App 其他配置本轮未改，但历史恢复状态仍须设备复核。

**FACT**：C3 原临时目录清理自动审批曾以 `blocked by policy` 拒绝；本轮没有触碰或尝试换方式清理该目录。新目录清理结果单列于 `cleanup-r2.log`，以该文件为准。

**INFERENCE**：本轮复盘发现的依赖缓存写权限、进程退出与回环故障应分别保留最小复现，避免误认产品缺陷；现有项目证据、隔离和禁止伪造 PASS 规则足够，无需新增永久规则。任何一项新证据如果推翻上述环境归因，应重新判断产品缺陷。

# C3 本机续做记录：未通过最终验收

本记录是 C3-R2 的新增续做，保留 C3、C3-R2 原报告和失败日志。**C3 仍未完成**：新 APK 已构建和安装核对，手机已通过一次受控后台委派及父完成通知回合，但其他手机生命周期、平板、六包启动和内存验收均未闭环。

## 固定输入与版本

**FACT** 本次 Windows 机器的根仓 HEAD 为 69ec483749f2139a548b6e2de4df968ca04e81b9，App HEAD 为 7182ed947b97aba909dd39858d0ac0455b53262f；App 跟踪工作区无差异，根仓已有改动，详见 root/app 的 head、status 原始文件。并发变更未覆盖。

**FACT** C3 清单 293/293、W4-followup 清单 130/130 匹配；上轮 C3-R2 直接输入 22 项中 20 项匹配，变化的两项分别为 TODO.md 和 lead/C3-review/REVIEW.md。逐项期望与实测完整哈希在 c3-input-check.json、w4-input-check.json、c3r2-input-check.json；不推定这两项变更的写入者。

**FACT** 从共享 App 的跟踪 HEAD 导出到新系统临时目录，顺序叠加 W3 文本和 pi.tgz、W4 v2、lead stable-fixes、C3 status-tests，再按较新 C1 接口加 C1 stable patch 和 lead replay guard。每个补丁的 check/apply 均为 0，原始命令在 commands.jsonl。dialog-route 未重复应用；startup candidate 不在主组合或 APK。资产清单 13 / Pi 1.5.0；pi.tgz SHA256 65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c；W4 v2 SHA256 ca4bd7757538cc703e4fe20c6f04582f612a0cd5b47909a8b536b3efecc09282。

**FACT** 基线锁 SHA256 fb0a8de86872842e480f04e45b98e69b4a5a3e2b7fa94c49fbf89434bcf59a54；C3 测试锁 SHA256 450f6994334decba6e52328eafff7553b2fdc2f73f0988b449e4d4c666286083。统一行尾后内容相同，未发现解析差异。本轮离线、强制锁执行 pub get，验证行尾等价并恢复共享锁的原字节；包配置和图哈希另存。工具链版本与可执行文件完整哈希见 toolchains.json。

## 固定主组合的检查

| 检查 | FACT / 原始证据 |
|---|---|
| 静态分析 | dart analyze，退出 0，analyze.stdout。 |
| 完整逻辑 | tools/run-logic-tests.ps1，62/62，退出 0，耗时 605.714 秒；logic.stdout、checks.jsonl。含真实资产替换中断及合成 auth-canary 断言，没有改名、删断言或跳过。 |
| Flutter runtime | engine_lifecycle_test.dart 和 engine_temp_test.dart，33 项，退出 0，runtime.stdout。 |
| 源码冻结 | candidate-before.json 与 candidate-after.json 比较无差异，source-drift.json 为 []。 |
| 可复现 | candidate-source.zip 为固定源码快照，591 条目；每条在压缩前对照 candidate-before.json，ZIP 完整性通过。replay_checks.py 需指定不存在的新输出目录，离线依赖缓存需可用。脚本保留新临时路径，不自动清理。 |

**FACT** 旧 C3-R2 的 61/62、exit 1 与原 runtime 启动失败仍是历史事实；本次在当前 Windows 环境重跑成功，不覆盖旧日志，也不能单凭新结果证明旧失败的全部成因。

## APK 与设备

**FACT** 构建镜像中 275 个对照源码文件与测试主组合字节一致（mirror-verification.json）；离线锁一致。Flutter 包装器的两个构建失败保留在 flutter-build-*.stdout/stderr；随后按项目 W4 的 Gradle 调试构建方式成功，gradle-build.json 退出 0。最终包为 pipocket-C3-local-debug.apk，包名 com.pipocket.pipoc.debug，SHA256 b74844f5d4a2ba1de71a0a8b32f329a592e087703f8e562d7af09101fc450dc2，内嵌资产 13/1.5.0 且哈希对应；详见 apk-binding.json。本 APK 含状态补丁与上述 C1 组合，不含启动实验补丁。独立装入的 0.84.0 扩展归档 SHA256 44fdbe6273625af9f9a1abb1d112784686ba9fe1cf4aa0c14c2b09683ebf5dc5。

| 设备 | FACT | 未验证 / 关闭条件 |
|---|---|---|
| 手机 3B1647011PA00000 | ADB 37.0.1 在线；安装的 debug 包拉回后哈希与上述 APK 一致。先前一次进入聊天页显示 w4faux/w4-model off，但输入法候选未提交，未发送；下一次输入处理已修正，启动后聊天页 90 秒内仍显示模型“…”，保护性停止，未发送。截图、UI dump、安装哈希和每次记录在 phone-case*。 | UNKNOWN：双响应夹具一次后台子任务完成但父对话队列耗尽；随后三响应夹具取得一次后台完整通知回合通过。取消、恢复、完整子进程树等未验收。前次模型未就绪的引擎日志缺失，根因未知。不得把首次看到模型或历史正式 App 的真实模型当成候选成功。 |
| 平板 02888C1205441540 | ADB 在线；本轮安装被系统拒绝，未安装 debug 包；输入法状态在 device-preflight-final.json 和 tablet-case-confirmed/ime-after.txt。 | UNKNOWN：本轮候选未安装成功，手机结果不能替代。USB 提示、正常继续安装点击及仍然被拒的证据见下；必须先使安装成功并独立验收。 |
| 模拟器 | 识别到另一 worker 的 emulator-5580。 | UNKNOWN：本轮未使用；不得用其替代两台物理设备。 |

**FACT** 手机先前三次尝试及诊断重试均保留失败记录；本轮 debug 包在最后只读检查不存在，手机输入法前后均为 com.iflytek.inputmethod/.FlyIME。系统通知权限由用户在提示时处理。测试过程未动正式包的模型或思考配置。首个尝试的脚本错误地吞掉异常而返回 0，必须以 phone-case/failure.txt 和清理证据判断失败，不能解释为通过。

**UNKNOWN** 原 C3 正式 App 测试会话和后台记录的本轮清点、安全删除及复读尚未完成；原 ID 和探针见上轮报告。无权限证据表明可做新的付费真实模型调用，故本次未调用真实模型。手机/平板的正式 App 会话、既有后台记录及其历史配置恢复情况不据本次 debug 包清理推断。

## 受控启动实验：尚未纳入 APK

**FACT** 同一主组合另建基线与 startup-candidate 副本；上游 startup patch 独立 check/apply 0。受控 11.2 秒迟到响应，基线失败、startup candidate 通过，startup-test-baseline.stdout 与 startup-test-candidate.stdout。另有实际超过 60 秒的旧候选测试：过期帧未被接受，手动刷新可成功，但不会自动重试，startup-timeout.log。缩短计时器的重试测试修复前失败，startup-auto-before.log。

**FACT** 本次在独立实验副本的 EngineService 增加命令刷新超时状态、两秒后重试、代际与请求序号保护，以及停止/退出时取消等待重试。补丁 startup-retry-experimental.patch 是相对**应用 lead/W4-followup/startup-candidate.patch 后**的 EngineService，另存 startup-retry-engine_service.dart；check/apply 后字节对比通过。它没有进入主组合 APK。

**FACT** 实验首轮全量 analyze 因两份试验测试文件的未使用导入和类型告警退出 2，原日志 experiment-analyze.log 保留；修正测试夹具告警后 experiment-final-analyze.log 退出 0。实验最终运行时 37 项、退出 0（experiment-final-runtime.log）：包括实际 63 秒后的自动重试和过期帧、手动更新优先、停止取消重试，以及既有生命周期/临时目录测试。针对同一实验版本的完整 62 项逻辑套件未重跑。

**UNKNOWN** 真实固定六包 Android 冷启动、App UI 重建/当前输入保护、切会话时旧结果隔离、重试过程中设备错误与无限加载界面，均未完成实测；实验代码不是经过验收的产品修复。尤其聊天页的状态刷新可能涉及现有消息，须以界面输入、消息与会话切换测试验证后再决定是否改 UI。

## 运行链和内存的剩余验收

**FACT** 上一轮 C3-R2 在 Windows faux 中修过重复委派并保留一次一 run 的前台、后台完成及停止证据；本次手机取得一个后台委派及父完成通知通过；前一双响应夹具父回合失败证据也保留，不能推广到其他 Android 场景。本轮设备夹具、受控 provider、版本和哈希存于 device-fixtures/ 与 device-fixture-hashes.json。引擎参数路径依据 EngineService 的 supportPath/engine_args.json。

**UNKNOWN** Android 前后台完成、运行中取消、父进程正常停止重启、异常退出恢复、界面快照恢复、缺 node、不可写目录、空/损坏/无状态文件和所有可观测子进程退出均未闭环。各场景需独立输入、固定源码依据、父子 run ID、开始/结束、真实状态、UI、runner 和子进程退出证据；不得用 runner exit 0 代替子任务成功。0.84 的 paused/partial/rejected、真实 0.77 样本仍按上轮限制处理，不用合成记录冒充。

**UNKNOWN** 同设备无扩展、仅 subagents、六包启动耗时及进程/堆/可用内存未测；EACCES、堆耗尽和系统杀进程未逐项区分，不可将模拟器 1400 MiB 推广到其他设备。

## 清理

**FACT** 本轮 debug APK 已从手机卸载并复读，手机输入法未改变；平板本次安装未成功，最后复读 debug 包不存在。新建临时目录已在源码、APK、实验补丁归档并核验后尝试清理，但 Windows WinError 32：Kotlin daemon 日志正在被进程使用，清理仅部分完成，残余目录保留；cleanup-owned.json 给出绝对路径、完整哈希和错误。未杀共享进程，也未声称完全清理。

**FACT** 原 C3 的被自动审批以 blocked by policy 拒绝清理的旧目录及 C3-R2 对应旧拒绝目录均保留，未尝试换工具或手段绕过。剩余由本轮自己创建的文件须确认不再被占用后、按已核验的精确绝对路径处理；旧拒绝目录须由适当权限流程解决。

**INFERENCE** 当前可交付主组合的可复现本机检查、绑定 APK 和独立启动实验；尚无证据接受整项 C3。现有隔离、版本锁定、保留失败与证据对应规则足够，不新增永久规则。

## 后续手机 faux 运行：子任务成功，父请求失败

**FACT** 诊断复测确认讯飞输入法将探针 probe 转为“飘柔倍”，严格原文检查导致此前未发送。受控 faux 的脚本响应不依赖输入文本，修正后的 phone_probe_ime_fixed.py 仅接受 probe 或实际观察到的转换结果，并将实际发送内容记录为 phone-case-ime-fixed/committed-prompt.txt。

**FACT** 本次 debug APK 的后台 run ID 为 3837e69b-ec97-44c0-b316-a2dd96c5474b；观察到一个 run，status=complete，output-0.log 包含 W4-CHILD-OK；团队 UI 显示子任务成功。runner 实例 e14716be-976b-4803-91d6-8f809b19c1e4 的 close 已观察，exit 0；status、实际 run.tar、UI、进程信息均在 phone-case-ime-fixed/。父引擎 PID 6445，子进程/runner PID 7722，UID 10537，Node v26.4.0；两者 provider 配置均为隔离 faux。父页面显示 w4faux/w4-model、思考关；子模型实际思考档位未独立证实。

**FACT** 同一截图的父对话显示“请求失败”及“No more faux responses queued”，因此即使子任务成功和 runner exit 0，也不能判整条父子对话成功；此失败需修复或定位 faux 响应调度后重跑。未证明重复委派已彻底消除。调试包卸载后复读不存在，输入法未变；记录的两个 PID 在卸载后 ps 中均未出现，但此观察不等于完整后代进程树证明，见 post-cleanup-processes.json。两次新增设备测试各自的系统临时目录均经 APK 哈希校验后清理，见各 case 的 cleanup-temp.json。

**UNKNOWN** 父请求耗尽队列的具体触发链、真正成功的前台委派、取消及异常恢复、子模型思考设置和所有后代退出仍需进一步证据。

**FACT** 对前一轮 Windows faux-complete 原始 transcript 的事件回读显示：tool 返回后父模型输出 parent done 并结束；后台完成通知随后启动新的 agent 回合，而原双响应队列已经耗尽，产生 No more faux responses queued。提取证据见 faux-event-sequence.log，对应原始材料未改。此序列说明旧 run 的子任务完成不代表父完成通知回合成功。本轮另建 device-fixtures-followup，在原两条响应后为该完成通知准备第三条响应；与原双响应证据分开保存。

**FACT** 三响应夹具第一次手机复测在发动请求前因等待“停止引擎”超时而退出。保存的 engine-2026-11-05.log 记录引擎启动与扩展 UI 消息；等待页面 XML 实际显示“检测到项目扩展”以及“是我放的，继续”确认，见 phone-case-followup/wait-labels.json。该次没有发送或产生 run，无法判断新三响应夹具是否通过。测试目录是本轮自行放置的受控扩展，后续脚本已按实际 UI、重新 dump 后处理此确认，旧失败和输出均保留。该次 debug 包已卸载，专属传输临时目录已核验清理。

## 手机三响应夹具复测结果

**FACT** 检测并正常确认本轮自行放置的测试扩展后，手机上单独运行一次后台委派，run ID ce593187-8048-4a72-8fee-288f4b8e74b9。固定 faux provider 进程记录为父 PID 16357、子/runner PID 17267，UID 10546、Node v26.4.0；观察到一个 run，status=complete，子任务输出 W4-CHILD-OK，runner close observed、exit 0，团队页面显示成功，父页面包含 background acknowledged 且未显示请求失败。独立校验见 phone-case-trust-fixed/result-verification.json；截图、状态、terminal、run.tar、源输入与完整操作记录保留在该目录。父页面 w4faux/w4-model 思考关，子模型的思考档位仍需独立元数据，不能以父档位推定。

**FACT** 卸载后 debug 包不存在，记录的父、子 PID 均未在 ps 输出中出现；此为有限时点观察，不等同于所有后代生命周期都已证实。输入法复读不变；本次单独临时目录核验 APK 哈希后已删除。前一次父响应队列耗尽仍是失败证据，不被本次覆盖。

**UNKNOWN** 这是一次手机后台完成用例，未覆盖前台、取消、停止/重启、异常退出/恢复、快照、缺 node、不可写、损坏状态、全部后代退出与平板。六包冷启动和内存测量亦未完成，C3 不关闭。

## 平板安装尝试：未通过

**FACT** ADB 当前设备 02888C1205441540、物理尺寸 2136×3200。本轮独立候选包安装三次均返回 INSTALL_FAILED_USER_RESTRICTED，原始 adb 输出保存在 tablet-case*/install.txt；该错误不证明用户主动取消。第二次在倒计时期间捕获到系统安全中心 AdbInstallActivity：标题“USB安装提示”，PiPocket，“正在通过USB安装此应用，是否继续？”，按钮“继续安装”和带倒计时的“拒绝”，见 tablet-install-observation/installer.json、installer.png、installer.xml。采集后界面已消失，未点击。

**FACT** 第三次针对该已观察提示预先等待；进入系统界面后重新 dump、验证提示和 PiPocket、保存 before-confirm.xml/png，并点击“继续安装”，tablet-install-confirmed/confirm.json 和 confirmation.log。点击后 ADB 仍返回受限错误，debug 包未安装，原前台恢复；没有修改安全设置或勾选“拒绝后下次安装不再提示”。三次各自系统临时传输目录均经范围及哈希校验清理。

**UNKNOWN** 当前证据不能区分按钮点击生效与倒计时竞争、系统或设备策略拒绝等原因。若后续需要用户辅助，应在发起一次新的安装后立即在平板 USB 安装提示上手动点“继续安装”，并同步采集提示与安装结果；若仍被拒，检查设备当前允许安装的设置及管理状态，不绕过管理或关闭全局保护。未安装之前，平板运行、截图、生命周期、内存均未验收。

**FACT** 本轮初始化时还误建过空的 docs/pi-1.5-handoff/C3-R3 目录；本次交付实际写在 C3-R2/local-continuation。该目录未用作交付，也未删除或写入其他内容；如其他工作者随后使用，不能推定其当前仍为空。

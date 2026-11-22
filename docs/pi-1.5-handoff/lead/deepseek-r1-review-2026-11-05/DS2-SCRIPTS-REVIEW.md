# DS2-R1 设备脚本独立审查

**FACT 事实**：本轮只读原DS2-R1交付，未操作设备、未运行真实删除/kill、未发模型或网络请求。脚本副本在新的系统TEMP；所有Python使用-B。动态证据见本目录ds2-r1-script-proofs.py、DS2-R1-SCRIPT-PROOFS.json、DS2-R1-FRESH-INIT.stderr。

**INFERENCE 推断｜决定建议**：当前DS2-R1/ds6仍不能交DS6原样执行。新的通用preflight/CLI guard比旧版完整，但公开App工作流另写了一套路径/阶段/证据逻辑，未被21个负例覆盖，仍同时存在无法执行与误判通过。产品恢复部分由另一审查单独判定；本文件不否定已核的Linux安装证据。

## 1. P1：正常prepare→capture的run-id必然不衔接

**FACT**：ds6_common.py:389–400的make_run每次生成新UUID和nonce。ds6_app_runner.py:301在每个stage入口重新调用它；prepare:94–110把首次runId写入app-bundle.json，而capture:153–154要求与第二次新runId相等。因此按APP-WORKFLOW.md正常分别执行prepare/capture会在采集前被拒。

**FACT**：独立调用原make_run两次并把第一轮bundle传给原capture，得到InputRejected“app bundle belongs to another run”，零device调用。见DS2-R1-SCRIPT-PROOFS.json.normal_stage_identity_mismatch。应保留一个任务/系列身份、为各stage另建采集身份或验证同一准备身份，不能要求互斥的两个随机UUID相等。

## 2. P1：App父进程门恒真，非卡片/不存在截图也能PASS

**FACT**：app_runner.py:235–249计算engineIsChildOfAppProcess，但verdict实际使用all(checks["engineIsChildOfAppProcess"] or True for _ in [0])，该项恒为真。截图只检查列表长度，没有验证文件/摘要；工具卡只检查名字子串是否出现在任意XML文本，没有真实卡节点或本轮调用关联。

**FACT**：以原21例中正控事件构造器为明确合成输入，给原verify传入parentCmdline=/system/bin/sh NOT_THE_APP、单个普通text节点列出工具名字、screenshots=[NONEXISTENT.png]，得到engineIsChildOfAppProcess=false但verdict=PASS，实际PNG不存在。见proof的wrong_parent_and_no_real_cards_or_screenshot_pass。此为校验器反例，不是伪造设备通过。

## 3. P1：App清理绕开新的workspace ownership validator

**FACT**：ds6_workspace.py实现了App私有workspace/owner nonce/readlink验证，但app_runner.py没有调用它；另行使用公开/sdcard/Download/ds6-app-r1/<run>/workspace。validate_user_workspace:40–51只比较字符串，cleanup:262–279直接rm -rf；不复读ownership标记、真实路径或包/设备归属。extensionPath也由bundle直接送rm -f，未限制为本轮创建的固定扩展或核内容身份。

**FACT**：独立拦截transport传入合法外观bundle但没有任何ownership证据，原cleanup仍生成rm -rf并PASS；调用列表完全没有owner/readlink读取，真实破坏性命令执行0。见proof.public_workspace_cleanup_without_ownership。不得以私有CLI路径guard的负例通过替公开App路径背书。

**FACT**：prepare:83–89未保证extensions目录存在，固定ds6-r1-faux.ts不检查已有同名内容就覆盖；cleanup只删文件再比较文件名列表，不能恢复同名旧内容。应在写前拒绝已有同名或精确备份并恢复，且创建/写入/删除需exit及字节复读。

## 4. P1：fixture与verifier数据形状不一致

**FACT**：matrix-faux.ts的tool_result日志不含kind/commentInserted；这两项仅写在独立disposition事件。ds6_events.py:219–232却从tool_result里的lens_diagnostic_mark组读取kind与commentInserted。tests/test_no_device_negatives.py的正控构造器人为加了真实fixture没有的字段，因而测试绿不能证明真实事件可通过。

**FACT**：将原正控向量只投影为真实tool_result实际输出的字段、保留全部独立disposition，原verify_matrix失败，mark:deferKeptBytes和mark:suppressWroteComment均false。见proof.real_fixture_mark_shape_rejected。需从真实事件schema统一关联，不改原判据或给测试专属字段。

**FACT**：ds6_events.py:190附近的blockingNotHidden仅判断观察数非负；未要求初始blocking真实存在且各阶段保持。缺blockingCount字段时只写notes UNKNOWN而matrix仍可PASS。fresh判据同样不能仅以C没有identity事件证明真实语言服务确认后抑制仍有效。

## 5. P1：fresh fixture未定义stage，实际初始化失败

**FACT**：fixture/fresh-faux.ts在40、76、79、83、96、105、109、120使用stage，但文件没有声明stage，也没有读取DS6_FRESH_STAGE。

**FACT**：在自有TEMP复制不变fixture、真实样本文件，提供明确合成的pi-ai最小API shim并设置DS6_FRESH_STAGE=defer，使用本机Node调用真实default函数，exit1、ReferenceError: stage is not defined。没有provider/tool/device调用，见DS2-R1-FRESH-INIT.stderr和proof.fresh_fixture_initialization_failure。

**FACT**：CLI fresh循环还对A/B/C复用同一个run对象（ds6_cli_probe.py:main_impl的cli-fresh分支），而verify_fresh要求distinctRunIds。App工作流prepare固定部署matrix-faux.ts，没有fresh stage的部署/切换入口；APP-WORKFLOW §3“可复用”不是可运行步骤。

## 6. P1/P2：实际App工作流尚未闭环

**FACT**：prepare把run-id/nonce/sample放在<run>/workspace（app_runner.py:67–77），但steps:104及APP-WORKFLOW §1指导选<run>根。fixture从process.cwd读取run-id/nonce及sample，未设置DS6_PROJECT_ROOT时选择根就找不到这些文件，可能在模块顶层process.exit(3)。必须明确选择实际workspace且只在受控App实例加载fixture。

**FACT**：capture:179–182把adb pull的stdout当XML。标准pull返回传输摘要，下载文件才是XML；本实现既未指定本轮本机目标又未读文件，13工具卡检查不会读到真实dump。该处还忽略dump失败，没有新的文件/nonce门。

**FACT**：capture循环截图保存后自动继续，没有实际目视暂停/回执；单次只解PNG尺寸但没有与本轮预期方向/目标尺寸核对。preflight的截图也没有保存供目视。它不满足截图后先看图再继续的项目纪律。

**FACT**：main:294初始化verdict=None后prepare/capture返回字典未提供verdict，314的setdefault不会覆盖已有None，所以正常prepare/capture即使没抛错仍按315退出3。原21例没有覆盖app_runner.main。

**FACT**：设备canary_snapshot只计sessions/lens-state路径数和路径列表摘要、extensions文件数；内容变化但路径数相同不会被发现。它不能证明用户canary逐字节不变。这里不否认Linux产品测试中的实际字节canary，应修设备判据范围。

## 7. 可继承的改进与具体返工门

**FACT**：common.load_expect现在验证摘要/包名/种类/本机APK；preflight确实读取设备base.apk并比对；专用私有CLI workspace增加nonce/readlink，PID helper增加starttime/UID/命令标记；这些改进有价值，不能因App入口未闭环而抹掉。dist/bundle/cli.js已由root核为实际production路径，本审查不将它报错。

返工要求：先修真实App完整main的prepare→capture→verify→cleanup生命周期与同一系列身份；同一validator/ownership验证覆盖公开工作区或采用可达且安全的替代；绑定实际App进程、运行事件与真实卡/PNG；统一fixture事件schema和fresh A/B/C部署身份；新增上述反例及使用真实fixture形状的完整入口正控，再交DS6。不得只让纯函数负例数从21增加而不调用App主入口。

**FACT**：本轮proof新TEMP为C:/Users/12648/AppData/Local/Temp/pipocket-ds2r1-script-review-l2dvg50h，保留供root核后按自有根处理；没有触碰旧拒删根。审查副本/Node shim只用于上述负例，不能作为产品或设备能力证据。

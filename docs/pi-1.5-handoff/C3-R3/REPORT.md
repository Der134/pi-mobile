# C3-R3 当前结论：未关闭

**FACT** 下述“最终候选”取代本文件保留的历史组合：它在 C3 状态、C1 v1、leader guard、C1-R2 两个补丁基础上，增加输入区统计行溢出修复和对应测试。它不含 startup 实验补丁。历史记录和旧 APK 结果均保留，不可代替最终候选的验证。

**FACT** 最终源码归档 final-ui/candidate-source.zip 的 SHA256 为 0f03aff21856ff0e3154c540b09247fc76256433fe823fb08c6434ef37d9bbab；599 文件、归档校验通过。锁文件 SHA256 为 fb0a8de86872842e480f04e45b98e69b4a5a3e2b7fa94c49fbf89434bcf59a54。主调试 APK final-ui/pipocket-C3-R3-final-debug.apk SHA256 为 11994062340c6544494f90a2317e202e3c72b2ce0937a5561f17ad0838e294bb，资产 pi.tgz SHA256 为 65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c，assetVersion 13，Pi 1.5.0；构建源码镜像 282 文件核对、Gradle 构建、ZIP 检查通过，详见 final-ui/apk-binding.json。

**FACT** 最终冻结组合重新运行六个 C1-R2 多工具归档帧、304 次旧回放、空重放拒绝、analyze、完整逻辑 63/63、相关 runtime 36 项，预期结果均满足，退出码见 final-ui/final-result.json 与原始 stdout。测试前后源码差异为空。新输入区修复先由独立 widget 测试复现溢出，修复后静态分析与测试通过，详见 ui-before.stdout、ui-refined-test.stdout、ui-refined-analyze.stdout 和 final-ui 补丁。

**FACT** 手机上的最终主 APK 实际安装包哈希与 11994062340c6544494f90a2317e202e3c72b2ce0937a5561f17ad0838e294bb 一致。一次 faux success 用例显示 A/B/C 三张工具卡、FINAL-A/B/C、各自图片与耗时；原始截图、分次 UI dump 和服务端日志在 final-ui/phone-c1-final-success/。截图和 UI dump 顺序采集，非同一时刻。截图 response-0.png 所见输入区无先前的溢出条，不推断所有屏幕宽度均已设备验收。

**FACT** 原始 RPC 跟踪使用单独诊断 APK，SHA256 29be1b8013653a48bcd0c301e2aaecc4a1d2e77f6daca7e6089fb1ce1f5037b4，包含 trace-only.patch 和编译定义 C3_R3_TRACE=true；与主 APK 不是同一二进制。它使用同资产、锁和产品源码，夹具仅将执行延迟改为受控 1200/1600/2000 ms。其 analyze 和 runtime 自检分别通过，详见 trace-apk-binding.json 和 trace-commands.jsonl。

**FACT** 诊断 success 和 error 各一次：真实 EngineService 各有 r1–r14 每个请求发送一次、完成一次，观察终点 pending 为空；A/B/C 各一个 start、三个 update、一个 end。error 的 B 卡显示失败、partial-B-3 与原图，A/C 分别显示成功终稿和图像。帧、UI、图片哈希、用例及时间均在 phone-c1-trace-success/、phone-c1-trace-error/；App 原图与终稿缩放图哈希不同，不应误判为同一字节图片。

**FACT** 诊断 abort 用例发送一次 abort RPC，r1–r15 各发送和完成一次、观察终点 pending 为空；三个工具 ID 各一个 start、三个 update、一个 error end。取消前界面 C 卡显示 partial-C-3 和图片；取消后界面显示已中止，但四次复查未采集到三张工具卡。随后由于引擎导航目标不可见，脚本安全停止并以 exit 1 记录；未执行所计划的停止、重启和新请求。见 phone-c1-trace-abort/engine-rpc-trace.jsonl、engine-trace-summary.json、before-abort.xml、abort-review-*.xml、failure.txt。**FACT（leader 2026-11-05 补证）**：最终归并器直接重放本次诊断 abort 原始帧时，最后助手 message_end 将三张工具卡变成零张；成功与 error 帧各保留三张。当前 chat_page._stop 和 SessionManager.abortRun 均未调用已有的 markRunningToolsAborted，补入该调用的反事实重放保留三张。依据：相邻 lead/C3-R3-review/device-trace-replay-summary.json、cancel-assertion-commands.json、source-excerpts.json。**INFERENCE**：取消意图未及时进入归并器是当前主要修复方向，尚不能证明是唯一原因。**UNKNOWN**：实际页面修复、取消未发送/失败/超时和恢复路径仍需最终候选运行证据；原宿主六案中的手动中止标记不能替代 App 接线测试。

**FACT** 每次该轮诊断设备用例结束后复核并卸载专属 debug 包、移除该用例 reverse 和自行创建的传输目录；取消用例前后输入法均为用户选择的 Gboard。未读取真实用户凭证。旧 C3 临时目录曾被自动审批以 blocked by policy 拒绝，保持原状，不绕过。

**UNKNOWN** 手机 C3 前后台委派、生命周期、异常恢复、缺 node、不可写、损坏状态、子进程终止等仍待最终主 APK 完整实测；慢启动六包、输入编辑与切会话、三种扩展内存对比未完成。手机上的 C1 large、interrupt、取消后卡片和停止重启亦未关闭。平板本轮仅 ADB 在线，无该 APK 安装和用例证据；模拟器未测，不能由手机替代。正式 App 的精确旧测试记录仍需安全识别与处理；W6-A 负责正式升级恢复。

**INFERENCE** 用户切换为 Gboard 后，直接按键组合能准确输入探针；设备的 ADB clipboard 命令不可用，因此本轮未修改系统剪贴板。

---

# C3-R3 阶段记录：C3 未关闭

**FACT** 本轮继续 C3-R2 本机归档，在独立系统临时副本合并 C1-R2；保留 C3、C3-R2 的历史报告和失败。完整套件与设备运行证据尚未闭环，不能把 C3 标记完成。

## 输入与组合

**FACT** C1-R2/SHA256.json 2955 项及 lead/C1-R2-review/SHA256.json 34 项逐项核验均匹配，见 c1r2-manifest-check.json、lead-c1r2-manifest-check.json。用户指定的产品补丁 SHA256 60da8e418618a90ae08aa9e1fecef46acaf1d6e512b695519c8d199cdd01c6aa、测试补丁 SHA256 b9742a5c877875e51ad5f2c192e54e25654556ff2238f920323d83c0a096e7f7 均核对；所有直接输入和完整哈希在 input-hashes.json，原 C1 的 162 个 RPC 压缩帧输入逐项核对见 old-replay-inputs.json。

**FACT** 根仓 HEAD 69ec483749f2139a548b6e2de4df968ca04e81b9；App HEAD 7182ed947b97aba909dd39858d0ac0455b53262f。App 跟踪文件无变更；根仓有既存变更，原状态与计数见 root/app-status.stdout、repositories.json；未覆盖其他 worker 改动。

**FACT** 校验并解开上轮 candidate-source.zip 后先核对 C3 状态补丁、C1 v1、leader guard 已存在。最初对 v1 全包逆向检查 exit 1：guard 改动了该补丁添加的 c1_stream_replay.dart。随后在只含测试文件的独立证明副本逆向检查并撤销 guard，再对 v1 对应文件逆向 check，退出 0；v1 其余文件逆向 check 和主副本 guard 逆向 check 均 0。没有在主副本撤销或重复叠加。C1-R2 产品与测试两补丁分别 check/apply 0，七个文件与原交付字节一致；见 commands.jsonl、seven-files.json。首次脚本因保护 auth 文件路径而提前退出的日志在 prepare-initial/ 与 prepare_r3.py；C1 设置测试目录下的 auth.json 经 SETTINGS-MANAGER.md 说明为仅含假字段的测试夹具，实际用户凭证未读取。

**FACT** 当时的组合不含 startup 候选。锁文件、包图、资产和 C2 接口限制见 DEPENDENCIES.md；源归档 candidate-source.zip 与 source-before.json、source-after.json、after-retry-drift.json 对应。

## 历史组合（加入输入区修复之前）的宿主检查

| 检查 | FACT |
|---|---|
| 六案 | C1-R2 真实多工具归档帧 success/error/abort，各实际顺序与逆序兼容性回放，6/6、退出 0；multi-six.stdout。 |
| 旧回放 | 150 + 30 + 120 + 4 = 304，四组均退出 0；replay-*.stdout。空目录回放按预期退出 255。 |
| analyze | dart analyze 零问题、退出 0；analyze.stdout。 |
| 完整逻辑 | 63/63、退出 0；logic.stdout 与 final-checks.jsonl。 |
| runtime | 首次组合为 33 项通过、SettingsManager 测试加载失败，exit 1；runtime.stdout。原因是该测试要求 C1_R2_SUPPORT 和 C1_R2_EVIDENCE，首次未设置。补齐独立临时支持目录与合成测试证据目录后，三个同样入口合计 35 项通过、退出 0；runtime-retry.stdout、runtime-retry.json。首次失败及 final-result.json 不覆盖，综合结果见 final-result-v2.json。 |
| 冻结 | 测试前后及 runtime 重跑后源码无哈希差异。 |

**FACT** 启动候选在含 C1-R2 的另一独立副本依次应用 startup-candidate 与 startup-retry 补丁；静态分析退出 0，38 项运行时测试退出 0，包含实际 63 秒后重试及过期帧检查，见 startup-r3-checks.jsonl、startup-r3-runtime.stdout。该副本不是主 APK，未重复完整逻辑，也未完成真实六包冷启动、聊天编辑、切会话与 Android 测试。

## 历史组合的 Android 与 APK

**FACT** 新调试 APK SHA256 cb4b7e9ae8115ce80e7d670cd136f3098d5fca0e3bdf51be6794e180a1a0302b，包名 com.pipocket.pipoc.debug，内嵌 pi.tgz SHA256 65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c、assetVersion 13、Pi 1.5.0。构建镜像 281 文件与冻结源逐字节匹配，Gradle exit 0 且 BUILD SUCCESSFUL，ZIP 校验通过；手机实际安装包拉回 SHA 与 APK 相同，见 apk-binding.json、build-commands.jsonl、mirror-comparison.json 和各设备 installed-apk.json。

**FACT** 手机 3B1647011PA00000 与平板 02888C1205441540 在本轮 ADB 列表在线。手机首次 C1 测试因设置页滚动导航定位错误而未发送；第二次点击前目标前台变为系统桌面，安全门停止；第三次通过 SettingsManager 界面将自动压缩与重试关闭并选中 faux provider，但输入法改变探针字符，停止而未发送；第四次临时使用 Gboard，自动输入仍不精确，停止而未发送，且输入法复读恢复原值。各次截图、命令、包哈希、失败和恢复证据分别保存在 phone-c1-*；debug 包与 ADB reverse 均已清理。后续手动探针独立另记，不覆盖这些失败。

**UNKNOWN** C1 图文部分、原始 EngineService RPC 帧、每 ID pending/完成次数、旧代末帧、停止重启与像素截图的最终关联，必须在绑定该 APK 的真实 App 用例中采集。C1 本地模型服务端 SSE 与宿主六案不能代替 App 的实际 RPC 观察。

**UNKNOWN** 手机 C3 全部前台/后台、取消、正常及异常退出恢复、界面重建、缺 node、不可写、空/损坏状态与全部后代退出；平板本轮尚无已安装 APK 和实际测试；模拟器另列未执行。每项须在隔离 debug 包中以输入、上游预期、run ID、截图、状态、进程与退出证据关闭。上轮旧 APK 的手机后台结果仅是历史证据。

**UNKNOWN** 真实固定六包冷启动、慢响应/超时期间编辑与会话切换、同设备三种扩展配置下的进程内存、堆限制和系统可用内存未完成；不得根据上轮单包或宿主实验推定。0.84 的 paused/partial/rejected 可达终态及 0.77 真实历史运行样本仍需回源并实测。

**UNKNOWN** 原正式 App 中 C3 测试会话及后台记录尚未按精确 ID 检查和清理；必须先复核内容与独立删除入口，混合记录保留，不能清空历史。正式升级与恢复属于 W6-A。

## 清理与限制

**FACT** 本轮专属手机测试临时传输目录按具体路径和 APK 哈希校验后删除；临时 debug 包、端口转发和输入法恢复结果逐案例复读。旧 C3 和 C3-R2 临时目录曾遭自动审批拒绝，未换工具、改名或分拆绕过。主候选新系统临时目录的清理结果以最终 cleanup.json 为准。

**INFERENCE** 首次完整 runtime 的失败直接由测试入口缺少环境变量触发；补全变量后的重跑支持该解释，但不能将首次结果改写为通过。既有版本绑定、失败保留和设备交接规则足够，无需新增永久规则。

## 手机 C1 success：实际运行的有限证据

**FACT** 组合按键生成精确输入 C1_R2 success 后发送到本机 127.0.0.1 假服务；同一用例的服务端记录共两次模型请求，分别为首轮与工具结果后续轮，返回的工具结果 ID 分别为 c1-r2-1-A、c1-r2-1-B、c1-r2-1-C，文字为 FINAL-A/B/C。手机页面有 C1 final success，UI dump 中可见 C 工具卡、FINAL-C、图片和 2.3 秒耗时；证据在 phone-c1-manual/server-observations.json、observations.json、response-0.xml 与 response-0.png。请求使用 C1 派生夹具 c1-device-fixture/，主测试逻辑不变，provider 通过测试扩展注册；自动压缩与重试经应用设置页关闭并复读，settings-state.json。

**FACT** 此手机安装 APK 拉回 SHA256 cb4b7e9ae8115ce80e7d670cd136f3098d5fca0e3bdf51be6794e180a1a0302b，与构建包一致。user 已手动切换为 Gboard，本次开始和结束复读均为 Gboard；未修改系统剪贴板。测试后 debug 包、该次 ADB reverse 和独立设备传输目录已清理，见 phone-c1-manual/package-after.txt、reverse-after.txt、cleanup-temp.json。

**FACT** response-0.png 像素中可见图像和调试布局提示 OVERFLOWED BY 6.3 PIXELS；截图与同名 XML 依次采集，并非同一时刻。**INFERENCE** 提示位于输入区下方统计行附近；精确触发组件须在受控复现与布局栈定位后修复，不凭外观推定根因。

**UNKNOWN** 当前屏幕只可见 C 卡；A/B 两卡的像素及各自图片、partial 的图文去重和卡归属未采集。服务端看到三个工具 ID/终稿不能替代 App 三卡和原始 RPC/pending 观察。error、abort、large、interrupt、停止重启和旧代末帧均未以该 APK 验收；不宣称 C1 设备全通过。

## 本轮独立临时目录清理

**FACT** 校验两份候选源归档、主 APK、诊断 APK 及诊断补丁的 SHA256，并检查 ZIP 完整性后，仅删除本轮创建的两个已解析系统临时根目录；结果和路径见 cleanup-owned-roots.json，退出 0。历史自动审批拒绝的旧目录未访问或清理。所有重跑依赖归档和交付补丁，C3 未关闭。

# C3-R4 阶段报告（设备矩阵进行中）

**FACT**：输入采用 C3-R3/final-ui，不重复应用 C1-R2；收到的 C3-R3 清单 2,159 项、最终源归档 599 项、七个 C1 文件以及两个旧 APK 与资产均经本轮核对，见 `input-check/`。开工双仓 HEAD 与 status 在 `root-head-start.txt`、`app-head-start.txt`、`root-status-start.txt`、`app-status-start.txt`；已有工作区变更保留。

**FACT**：隔离临时根为 `C:\Users\12648\AppData\Local\Temp\pipocket-C3-R4-9uu7unwq`；子进程、127.0.0.1 回环、Dart、Flutter 与 ADB 预检见 `preflight.json`。无付费模型调用。依赖使用固定锁离线恢复，依赖图与包配置哈希和 C3-R3 一致，见 `final-checks/package_graph.json.sha256`、`package_config.json.sha256`。

**FACT**：原始设备 abort 帧重放退出 255，修前实际三张卡在最后 assistant `message_end` 被清空，见 `device-replay-before.stdout`、`device-replay-before.stderr`、`initial-commands.json`。原 trace 的 abort 发送、失败终稿、`agent_settled.aborted=true` 依次在第 75、88、91 行；ID 为 `c1-r2-1-A/B/C`。修前的实际会话入口测试同样失败，见 `wiring-red.log`。

**FACT**：最终补丁从实际停止入口在同步守卫通过后记录当时运行工具，失败终稿到来时保留工具卡；明确未写入或拒绝时撤销本次意图，超时不声称已中止；引擎确认后只对仍运行的目标应用中止状态。已经以错误结束的工具保留其错误状态，因为没有逐工具取消归因字段。重复终态按 ID 匹配，不再落入同名卡。证据：`final/product.patch`、`final/tests.patch`、`final/patch-verification.json`、`final-wiring-cwd-fix.log`。

**FACT**：最终源码 `final/candidate-source.zip` 含 600 项，SHA256 `d0080c440087f945bf3687206f2f11f8a69ef9a4442da068cea18dfc6b17159e`；产品及测试补丁从原 final-ui 独立 check/apply 并逐字节对照成功，见 `final/frozen.json`、`final/patch-verification.json`。保留输入区修复，startup 实验未纳入。25 项资产与前代 C3 最终源码逐字节一致；23 项与 C1 清单相同，engine_manifest.json 和 settings.json 仅 CRLF/LF 差异，见 `final/asset-prior-comparison.json`。

**FACT**：最终组合六案、旧回放 150+30+120+4、空输入退出 255、静态检查 0、完整逻辑 63/63、runtime 70 项通过，源码前后无漂移；见 `final-checks/final-result.json` 与相应日志。接线测试 11 项还覆盖无任务/切换拒绝、未写入、拒绝、超时、旧代、重复终态、完成卡与下一轮；`round-boundary-cwd-fix.log` 为修复后旧轮次测试 50/50。

**FACT**：构建首次失败和直接重试因本机 Android Studio `.home` 缺失；隔离 LOCALAPPDATA 后明确指定现有 PUB_CACHE，离线锁定依赖成功，Flutter `Built build`，镜像 283 项匹配。主 debug APK SHA256 `eec9bcfbe5175984016d3f56e28306b2e2fac609e6a1ca25d0bfcd00fdd0a771`，APK ZIP 正常、pi.tgz `65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c`，13/1.5.0；见 `final/apk-binding.json`、`final/flutter-build-isolated.stdout`。手机从设备拉回的 base.apk 与主包同哈希，见 `final/phone-abort-recovery-simple/installed-apk.json`。

**FACT**：手机主包本地 `C1R2 abort` 实际输入后发送，页面记录 A/B/C 三张卡分别保留 partial-A/B/C-3、图像语义及 15.5s；B 卡截图可见文字与图像，原图为 `C3-R3/c1-device-fixture-slow/image.png`。见 `final/phone-abort-recovery-simple/abort-review-*.xml/.png`。键盘遮挡时，尝试应用内菜单和取消对话框后“引擎”仍不可见，脚本停止，正常停止与恢复未执行；不是引擎停止失败。该轮 debug 包、probe、reverse 已清理复读，输入法前后一致。两次早期输入不精确、未发送及其清理分别保留于 `final/phone-abort-recovery/` 和 `final/phone-abort-recovery-retry/`。

**FACT**：设备本地夹具只把请求触发词 `C1_R2` 改成 `C1R2`，其余服务与工具行为不变；源码和哈希见 `final/device-fixture/binding.json`。本轮手机、平板可操作授权已收到，设备按 C3→C2→C4 串行使用。

**UNKNOWN**：后续手机矩阵、停止/恢复与平板结果尚在执行；必须以 `final/phone-matrix/` 和后续平板证据更新，不能依据中间报告升级状态。进程信号、writer close、后代退出、subagents 前后台、损坏状态、慢启动与资源对比均需逐项实测；没有真实模型计费授权，真实模型仍未知。

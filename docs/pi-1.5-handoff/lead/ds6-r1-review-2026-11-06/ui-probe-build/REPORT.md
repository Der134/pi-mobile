# 新独立 UI 采集探针（2026-11-06）

**FACT 事实｜交付**：本轮从冻结源码实际构建了新的 arm64 debug APK；没有设备操作、正式签名、提交或发布。本包仅用于阶段 A 的 UI 可达性定位，不是最终组合验收包。依据：RESULT.json、logs/build-fixed-env.stdout.txt、logs/badging.stdout.txt、logs/signature.stdout.txt。

| 身份 | 完整值 |
|---|---|
| APK | pipocket-ui-probe-debug.apk，192,887,497 B |
| APK SHA256 | 7b89de2e8fff109cdc491720e6dce78932844371d331f3483e89de198ee2b0e9 |
| 包名 | com.pipocket.pipoc.leadinspect973396fcfbcb.debug |
| 版本 | 1.4.4-debug / 253，arm64-v8a |
| debug 证书 SHA256 | 597d880d722a22c8aaffd99e117f86fa62f0bd7c844040b4004bc922c1b81599 |
| 实际 kernel SHA256 | cdf46ad33cf606545f47fe096289e6a075e842ca17e6a402fe3b4fe61389ffa3 |
| 固定源码 ZIP SHA256 | 7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659 |
| D 源树（保留交父会话） | D:/PiAndroidTemp/workspaces/lead-ui-probe-973396fcfbcb/source/app |

**FACT 事实｜验证**：离线 pub get 退出 0（3.883 s），dart analyze 退出 0且 No issues found（24.528 s），最终前台 build 退出 0且 Built build（175.939 s）。74 个 App lib 成员与冻结 ZIP 逐文件相同；五项引擎/lens资产、APK kernel 与本轮构建源/输出逐字节一致。依据：SOURCE-LIB-BINDING.json、RESULT.json、各命令原始日志。

**FACT 事实｜环境修复**：原构建将 ANDROID_SDK_HOME 与 ANDROID_USER_HOME 同设成 android-user，首次构建及规定的一次直接重试均失败。真实 stacktrace 明确提示二者对应不同的偏好目录位置；只从当前新子进程环境移除已弃用的 ANDROID_SDK_HOME、保留独立 ANDROID_USER_HOME 后构建通过。没有修改全局环境。依据：logs/gradle-stacktrace.stderr.txt、continue_probe.py、resume_fixed_build.py。

**FACT 事实｜写入范围**：Gradle/Pub缓存从既有缓存复制至本轮 D 根后使用；GRADLE_USER_HOME、PUB_CACHE、ANDROID_USER_HOME、LOCALAPPDATA 均指向本轮 D 根。没有将 F:/Gradle 或 C: Pub cache 设置为本轮写入缓存；未改共享 App、SDK配置或正式签名材料。FlutterSDK本身的内部缓存写入未做文件级前后审计，不能扩大声称整个SDK零字节写入。依据：RESULT.json.environment、构建脚本。

**INFERENCE 推断｜首次启动**：全新包没有 engine_active 标记，EngineService.autoResumeIfNeeded 在无标记时直接返回，不会因 Shell 初始调用自动恢复引擎。需要父会话安装后先停止、布置独立 owner/nonce，再从真实入口启动核实；该推断不能替代设备运行观察。依据：D源树 main.dart:108、engine_service.dart:492–510。

**UNKNOWN 未知**：设备实装、截图和 UI 节点、真实业务、最终同包兼容全部尚未由本构建步骤验证；由父会话使用该精确 APK 继续实际采集。本任务没有清理 D 树，按父会话要求保留待诊断结束后统一核归属、归档和清理。

**INFERENCE 推断｜复用教训**：隔离 Android 偏好目录时只使用 ANDROID_USER_HOME；同字面路径同时设置旧 SDK_HOME 并不等于同一实际目录。原错误及修正都有真实堆栈和成功构建，不建议为此更改全局策略或共享工具链。

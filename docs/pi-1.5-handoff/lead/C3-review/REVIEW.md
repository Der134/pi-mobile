# C3 阶段性交付复核（2026-11-05）

**INFERENCE｜接收阶段性材料，C3 不关闭。** 已有手机实际运行与局部状态补丁证据，但未覆盖最终代码的设备运行、完整套件、取消/恢复和慢启动。补齐下列缺口后才能改变此判断；不据此批准 W6-A 正式覆盖安装。

## 本轮独立核对

- **FACT**：修订前 C3/SHA256.json 的 293 项文件长度与 SHA256 全部匹配，逐项结果见 input-check.json；原报告和清单逐字节保存在 before/。
- **FACT**：从 W4-followup/files 取稳定状态解析器和对应测试，在系统临时目录执行 C3/status-tests.patch 的 check/apply 均退出 0；结果与 C3/files 两文件归一化行尾后一致。见 patch-and-test-check.json。没有据此声称完整 W3/W4 基线已重新构建。
- **FACT**：独立执行 async_runs_084_test.dart 和 C3 的 phone-status-test.dart 均退出 0，见 async-test.log、phone-status-test.log；采用 W4 真实失败夹具、lead 真实完成/停止夹具及 C3 手机真实完成样本。合成损坏/空状态和其他枚举仅证明解析行为。
- **FACT**：C3/physical-2026-11-05/runs 的三个 run 逐项核对均为 state=complete，output-0.log 含 W4-CHILD-OK，process-terminal.json 的 runner exitCode=0。phone-debug-env.json 记录 Android Node v26.4.0、私有 cache TMPDIR 与 content=ok。它们支持该受控场景，不能证明取消/恢复。
- **FACT**：已目视 phone-bg-detail.png，旧正式 App 的后台详情显示 C3BACKGROUNDOK 与已完成；phone-result-expanded.xml 含 C3PROBEOK，phone-original-restored.xml 含原模型标识与 low。费用是界面显示值，未核对账单；子代理实际模型/思考配置未由这些材料独立证明。
- **FACT**：tablet-debug-install.log 记录安装退出 1 及 INSTALL_FAILED_USER_RESTRICTED；错误文字不能单独证明是用户手动取消、设备策略还是确认窗口未完成。
- **FACT**：phone-debug-cleanup.log 记录调试包卸载和传输文件删除退出 0；正式 App 的测试会话及后台历史仍由 C3 报告为遗留，本轮未连接设备复读。C3 cleanup.log 记录系统临时目录删除被自动审批拒绝。

## 已直接修正

**FACT**：资产测试在 pipocket/app/test/logic/asset_bundle_test.dart:49 创建系统临时目录，在 :280–286 自行写入并读取 auth-canary。禁止读取用户凭证不等于禁止这份合成测试。已更正 C3 报告及原 C3 提示词，不需用户再次授权才能运行该测试；保留原中断记录，未伪造补跑成功。

**FACT**：将报告早期“未操作物理设备”标为历史，收窄 Android 待验项，并明确早期写读证据已被后面的手机补测补充。原始日志、状态补丁和源码均未改；报告修订后刷新 C3/SHA256.json。

## 续做缺口与判据

| 缺口 | 状态与关闭条件 |
|---|---|
| 最终代码与依赖 | **UNKNOWN**：冻结明确锁文件，最终补丁后重跑 analyze、完整 logic、相关 runtime，记录实际全部退出码；锁文件差异已由后续[C3-R2复核](../C3-R2-review/REVIEW.md)确认仅为CRLF/LF；仍不采用运行期间修改源码的旧结果。 |
| Android 最终补丁 | **UNKNOWN**：已测 APK 不含 status-tests.patch。重建并标记最终 APK、资产、扩展哈希，在候选包内回归前后台与状态显示。 |
| 生命周期 | **UNKNOWN**：候选 Android 实际取消、父引擎退出/重启、快照恢复、缺 node/不可写目录及相应子进程终止行为；分别记录预期和实际结果，不把桌面 stopped 当 Android cancelled。 |
| 慢启动与内存 | **UNKNOWN**：六包冷启动、超时/重试、旧代际迟到响应与用户正在输入的聊天，以及设备内存/堆边界；一包的数秒启动不替代此验收。 |
| 终态与旧版本 | **UNKNOWN**：真实 paused/partial/rejected 和 0.77 兼容证据；若版本无可达触发路径，须以源码给出范围与保留条件，不制造样本冒充实跑。 |
| 平板安装 | **UNKNOWN**：需现场安装界面与设备限制证据；按正常确认流程处理，不推断必须关闭安全设置。 |
| 真实模型与清理 | **UNKNOWN**：1.5.0 候选真实模型链及子代理实际配置、正式 App 本次测试记录清理复读。受限临时目录不得换工具绕过审批拒绝。 |

**INFERENCE（分工建议）**：继续 C3 用 ChatGPT gpt-6.1-terra、xhigh；生命周期竞态和多层版本对应需要持续推理。DeepSeek v4.1 flash 1017 可承担只读证据核对，开启深度思考（若界面提供），不作为本轮复杂修复的首选。该建议依据任务性质，没有做模型能力比较实测。

**FACT（复盘）**：本轮发现的可复用问题是将保护用户凭证误解为禁止合成测试文件名，以及旧阶段结论未标历史。已修派发与报告；现有 AGENTS 的证据分类、最小改动与时点纪律已覆盖，不新增永久规则。本轮自己的临时目录清理见 cleanup.json，未触碰 C3 被拒绝删除的目录。

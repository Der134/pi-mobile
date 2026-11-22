# DS2-R6 直接修复：现场记录

**FACT 事实**：此记录为进行中材料，不是最终验收。工作在独立 D 盘目录与独立模拟器 `emulator-5610` 中进行；未覆盖共享 App 或封存的 DS2-R6 交付。模拟器归属和启动记录在 `D:/PiAndroidTemp/workspaces/lead-ds2-device-da71847042d94ba1/OWNERSHIP.json`。

**FACT 事实**：组合 debug APK 为 `lifecycle/pipocket-ds2r6-lifecycle-integration-debug.apk`，SHA256 `25f6b7bd047765c1693a44f8766127e29e7109f57a5b83f497a4f61dfc8ed2bc`；包含 R6 产品补丁、前台服务等待期限修订、会话目录链接校验修订及 R6 v4 lens 资产。静态分析、宿主红绿和设备包资产校验见 `lifecycle/`、`integration/`；这不是最终正式包。

**FACT 事实**：此包在自有模拟器通过 App 安装了引擎资产并加载固定 lens。原始矩阵夹具固定哈希 `ff9b68785e6dcc1f3543f9702d824a1dca6b0047b916c861c82cd450b47de725`；`matrix-raw/` 的 1215 B 原始快照包含该轮可信 session_start，后续未产生 model_selected 和 tool_result。移除该夹具后同包同工作区仍出现 get_state 超时：`control-state-failed.png`、`control2-state.png`。更早的 `/cd` 页面结果实际为超时，不可仅依据标题中的工作区路径判定进入成功；随后新引擎和夹具各自记录了目标 cwd。

**FACT 事实**：独立 heartbeat 扩展已通过固定 pi 1.5.0 宿主测试，设备上 PID 7701 的心跳停在 13:45:51.859，lens 记录 13:45:52.103 开始启动 TypeScript 相关服务。进程身份及 wchan 见 `processes-1793972776111358400.json`、`heartbeat-diagnostic/wchan-1793972859308808000.json`。定点核验后对其 PID 7740 子进程发送 KILL，记录 `heartbeat-diagnostic/child-intervention.json`；随后同一 heartbeat 文件恢复追加，`recovered-state.json` 记录同一引擎 PID 的状态查询成功。完整局限见 `heartbeat-diagnostic/INTERVENTION-REVIEW.md`。

**FACT 事实**：`heartbeat-diagnostic/v2-device-1793974002085353800.jsonl` 记录另一轮真实 Node `process.execPath` 指向该 debug 包的 `libnode.so`，父进程为该包；Node 将受管根 `/data/user/0/...` 的 realpath 解析为 `/data/data/...`。受管工具短路仍为诊断候选，安全与设备验证未完成。

**INFERENCE 推断**：干预与恢复的时序支持该子进程或相关资源参与停滞；未有精确 native 堆栈、信号送达时刻和无干预对照，因此具体系统调用及是否适用于真实 ARM 设备仍不能确定。

**FACT 事实**：独立 Node spawn 探针两次未启动，均报 `libz.so.1` 未找到；第一次采集脚本错误返回成功，第二次正确标 FAILED，分别保留在自有 D 根 `standalone-spawn-observation/` 与 `standalone-spawn-observation-v2/`。不得把空事件当作通过。

**FACT 事实**：EngineService 旧停止路径可在主进程退出但输出仍未结束时返回 stopped；早期模拟器观察到主进程停止后子进程继续存在。`integration/held-pipe-product.patch` 尚不能合入：它与两个原有旧代晚帧测试冲突，也不覆盖已关闭输出管道的子进程。真实资产安装检查未检测 npm 入口损坏，且真实页面入口在受控宿主运行时仍可安装；相关候选与测试在 `fsync/`，均未进入设备包。

**FACT 事实｜操作偏差**：一次宿主 `pi --help` 未设置独立 HOME，输出显示加载了用户全局扩展；是否间接读取认证、访问网络或写配置未知，见 `heartbeat-diagnostic/INCIDENT.md`。另一次本地 `/probe-state` 输入回读失败后错误点击发送；`recovered-state.json` 的 nonce 和 `input-deviation.png` 显示预期本地命令完成，发送依赖门已合并进 `send-local-command.py`。

**UNKNOWN 未知**：工具矩阵、mark、原夹具自动续跑、内存边界、真实设备/平板、完整组合与回滚均未验收。还需安全修复 Node 子进程阻塞、安装与所有资产使用者互斥、后台任务与停止语义，并在最终相同字节的包上重跑原判据。当前 heartbeat 测试扩展和调试包仍驻留自有模拟器；清理前必须先固定本轮完整证据并核对各自归属。

**FACT 事实｜清理限制**：`integration/CLEANUP.json` 记录一次清理脚本被 PowerShell 执行策略拒绝；其目标目录保留，不应更换方式重试以绕过拒绝。

## 后续模拟器采集

**FACT 事实**：另一个独立诊断包 `lens-v6-build/pipocket-lens-v6-diagnostic-debug.apk` 的 SHA256 为 `0a78a8e03b67a6b221c8c0548a0d53cf09b3e14be849f6c86b61dfe3ec3814e7`；包名为 `com.pipocket.pipoc.codexlensv6.debug`。它包含 v6 候选 lens 资产，未包含资产互斥或连接状态候选修复，资产与包校验见 `lens-v6-build/APK-VERIFY.json`。此包仅用于诊断，未获生产接收。

**FACT 事实**：原始矩阵扩展与独立 heartbeat 扩展同时加载；一轮事件停在序号 30，受控核验后只终止了属于该调试包的子进程 PID 10374，操作前的父子身份及命令见 `lens-v6-child-intervention.json`。随后事件推进，完整快照 `lens-v6-raw/1793975640442613900-66b1a3c8772f42398661b8ca707157f3.jsonl` SHA256 `67412ac5de39e0669e5cb6316e061b8f0a0dfa5a2f19a265a19201dce7f51bcd`，包含真实 TypeScript 诊断、defer、suppress、恢复和 `fixture_final`。恢复哈希 `d68fa6883a3d683bd59304d82c787270756f04fc1a1c3637bed0eadec553e7d6` 与目标一致，设备上 `sample.ts` 和 `sample.initial.ts` 均复读为同一哈希。

**UNKNOWN 未知**：上述结果经过子进程干预，且同时加载 heartbeat 扩展；不证明原始夹具无人干预完成，也不证明最终包、实体平板、13 个工具全部通过。`lsp_navigation` 首次返回 `no_server`；应保留该失败并另行获取成功证据。卡住子进程的具体调用仍需安全采集；完整组合、资源边界和覆盖安装恢复仍待验证。

**FACT 事实｜进程启动诊断续做**：原调试包仅有的设备样本已复核；停止时首轮检查短暂发现仍有进程，随后只读复核对应 UID 已无进程，分别见 `lens-v6-raw/STOP-OWNED-DEBUG-r2.json` 和 `lens-v6-raw/VERIFY-OWNED-DEBUG-STOPPED.json`。同签名覆盖安装 `spawn-diagnostic-build/pipocket-spawn-diagnostic-debug.apk`（SHA256 `f423b9f1b0640a165f71bcac6a3660dcf3e359696b09d07121cd00574911ad6a`），传入私有跟踪文件并逐字节验证；设备安装后 base.apk 哈希一致，见 `spawn-diagnostic-build/DEVICE-DEPLOY.json`、`DEVICE-INSTALL.json`。既有事件先按哈希归档，再为新一轮生成独立 run/nonce，见 `lens-v6-raw/SPAWN-RUN-PREPARE.json`。

**FACT 事实**：新一轮进程 PID 10872 的跟踪记录已加载；`lens-v6-raw/spawn-1793976253304295300-1ae8dfc0170f43b59ae227b7df0a9128.jsonl` 最后一项为 `spawn` 调用进入但未见返回；后续 `spawn-1793976376962047100-628a146ba23b4b1488cc7904bdce496a.jsonl` 字节不变。该轮事件在 5 条处停滞；自有进程采样 `spawn-processes-1793976303211500800.json` 显示父进程 `pipe_read`、直接子进程 `futex_wait_queue`。跟踪输出将二进制记录为 `<other>`，不能断定它的名称；跟踪栈仅保留路径后缀，且不与归档原始源码行列直接对应，具体命令和源码位置仍须定位。此轮诊断程序会改变运行字节，不能当最终包验收。

**FACT 事实｜锁候选阻断**：`recovery-review/LOCK-PROOF-WINDOWS.json` 记录 Windows 真实恢复并发和进程级异常释放取得局部结果，但单独终止持锁 isolate 后，主进程仍存活时锁无法在预算内释放；该跨 isolate 候选不得合入。Android 锁、其他资产使用者和后台任务仍未验证。

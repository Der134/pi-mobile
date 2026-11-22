# C3-R3：验证执行环境后完成最终候选

**INFERENCE（建议）**：ChatGPT gpt-6.1-terra，xhigh。关键前置是可执行Dart子进程/回环、访问构建依赖及ADB的会话，不再靠更换模型判断环境恢复。DeepSeek v4.1 flash 1017可做只读证据对账，深度思考开启（若提供）；不是模型实测排名。

以下整段可复制：

```text
你是 PiPocket C3-R3 worker，继续完成 C3，不重复把已有材料写成完成结论。根目录 F:/workspace/pi-mobile。交付到 docs/pi-1.5-handoff/C3-R3/，保留 C3 原始记录。按以下步骤连续推进；遇到可修问题直接修，设备暂不可用时继续完成不依赖设备的工作。

以下是收到C3-R2后的优先补充；与后文历史准备方式冲突时按此执行。

A. 先读取docs/pi-1.5-handoff/C3-R2/REPORT.md、DEPENDENCIES.md、SHA256.json和lead/C3-R2-review/REVIEW.md、full-checks.json。原报告61/62是其实际历史结果，不能覆盖成新环境通过。leader重建的是W3→W4 v2→stable→C3 status-tests，不含startup或C1；同样不得将该组合的检查当最终集成组合验收。

B. 在复制SDK、重建基线或长时间构建之前，先运行固定Dart的lead/C3-R2-review/environment_probe.dart。它真实校验Dart子进程exit17及本机WebSocket；两项通过后再运行相关测试。原C3-R2环境返回0xC0000008，但leader当前环境原最小复现返回17；原环境根因未确定。检查ADB实际列表及Gradle官方下载入口。只使用当前明确允许的执行工具，不通过提示词假定权限已改变、不绕过拒绝，不改全局网络设置或杀共享ADB。环境未变且仍失败时，不再以复制SDK、反复重建基线和重复失败报告冒充推进；继续独立可完成工作，明确哪个执行条件必须改变。

C. C3与共享pubspec.lock经独立检查仅CRLF/LF不同，版本语义完全一致。不要再以“哈希不同”判断依赖版本漂移；固定原LF锁并记录实际package_config来源。leader检查复用了现有依赖映射，未验证新机器完整依赖安装；你的实际构建需确认离线/联网依赖完整且不静默改版本。不要为了通过测试弱化资产子进程退出17或canary断言；只有真实复现的产品缺陷才改产品。

D. 复用C3-R2修正后的probe-faux.ts、faux-case.mjs及三个真实run，已有Windows一次委派完成/停止不需再做同一整轮。stop的status=stopped但terminal=unknown/writer-close-unverified，runner exit0不能证明所有子进程/写入方结束。后续以Android真实进程记录和最终terminal复读关闭这点；取不到证据仍写UNKNOWN，不能把状态枚举改名来取得通过。

E. 当前集成输入还包含C1的patches/C1-v1-stable-partial-tool-results.patch（e8bacb4737f27c4c831cf5f5a8361dda6a90ccf95fc0f38cb0f29c2c49c8cfe1）及lead/C1-review/replay-input-guard.patch；读C1/C3-INTERFACE.md和lead/C1-review/REVIEW.md，比较后逐步check/apply，不全量覆盖。原始304次重放与最终App部分文字/图片可见性、EngineService真实pending/旧代清理分开验证。源码变化后针对最终组合重跑必要检查并构建新APK，不沿用旧6d24...APK。

F. C2已有lead/C2-R3-review/offline-lsp的固定官方包和真实宿主LSP证据，但AndroidCLI/LSP安装路径与环境接口还未验收。读取其README和版本清单；只对齐确切路径/变量/所有权需求，不声称C2Android接口已完成，也不因待C2就停止subagents/启动/内存的独立工作。

G. C3-R2/cleanup-r2.log的删除被自动审批拒绝，原因是需要审批但sandbox approval禁用；该目录及原C3旧目录均保留，不换工具、改名或分拆命令绕过。新任务自己的目录独立按规则归档清理。修订后的归档脚本不得覆盖C3-R2旧日志；输出必须用新目录。

0. 读规则并固定输入。
读取根 AGENTS.md、PROJECT.md、TODO.md、MEMORY.md 架构约定，以及 docs/pi-1.5-handoff/lead/C3-review/REVIEW.md、C3/REPORT.md、C3/SHA256.json、lead/W4-followup/REVIEW.md、原 lead/W4-prompts-2026-11-05/C3.md、W3/W3-ENGINE.md 和 W4/README.md。本续做要求修正原提示词含混处，用户现行授权优先。逐条核对输入完整 SHA256；记录双仓 HEAD/status。历史 App HEAD=7182ed947b97aba909dd39858d0ac0455b53262f，实时核对漂移。
验证：输入清单每项匹配或逐项说明差异，不能用省略哈希，不覆盖别人改动。

1. 重建隔离基线并冻结依赖。
只在系统临时目录的独立副本开发，不改共享 pipocket、桌面 .pi、pi-agent-feature-book.md 或其他 worker 目录。顺序为共享跟踪基线→W3 文本补丁及 candidate/app/assets/engine/pi.tgz→W4/patches/app-proto/app-proto.patch→lead/W4-followup/stable-fixes.patch→C3/status-tests.patch。每步 check 后 apply，资产复读 13/1.5.0。W4 v2 SHA256=ca4bd7757538cc703e4fe20c6f04582f612a0cd5b47909a8b536b3efecc09282；W3 pi.tgz=65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c。
startup-candidate.patch 单独纳入实验并明确组合，不视为已验收；dialog-route 已在 stable，不重复应用；W4-followup/files 含 startup，不能全量覆盖稳定基线。
对比共享 pubspec.lock 与 C3/pubspec-tested.lock，解释实际解析差异；优先使用基线锁，必要变化单独交付并说明原因。测试开始后冻结源码与依赖；任何修改后重跑受影响检查。
验证：保存最终源文件/锁文件/工具链/资产/扩展版本及哈希和各步退出码。

2. 先解除完整测试的误判阻塞。
禁止读取/复制的是用户实际 auth.json 及秘密。asset_bundle_test.dart 在独立系统临时目录写入 auth-canary，再验证安装/重置没有损坏它；这是合成测试，已在当前任务授权内，不需要再次询问用户，不改名绕过、不跳过断言。先检查路径只落在自建测试根，再完整运行。
运行最终 analyze、tools/run-logic-tests.ps1 及相关 runtime 测试。合理等待资产解压并持续记录进展，不能再因外层短超时或文件名中断；若真失败，回源定位修复。保留旧 61/62 exit1，不能改历史日志；新报告写实际测试数、源码哈希和最终退出码。
验证：最终固定代码与依赖对应的完整检查结束，失败项无静默跳过；若工具本身失败，保存根因及最小复现，不冒充产品通过。

3. 修正夹具的重复委派并建立可核对的运行链。
读取 C3 本地 faux 夹具，修复 before_agent_start 重置队列导致一次请求多次委派的问题，保留首次参数错目录的失败记录。engine_args.json 正确路径按 EngineService 源码验证，不根据名字猜 pihome。每个用例明确调用次数、父/子 run ID、开始/结束和实际结果，避免重复运行掩盖恢复或取消缺陷。
默认本地 faux、假凭证，子进程也加载同一受控 provider。固定 pi1.5.0/subagents0.84，独立 home/agent/cwd/tmp；不用用户凭证。原正式 App 1.4.3 的真实模型结果单独保留，不替代 1.5.0 候选结果；父模型 off 不能证明子模型 off。
验证：一次用例只出现预期运行次数，输出、status、进程终止记录和模型/思考元数据按 run ID 一致对应。实际模型配置仅取非敏感字段，绝不输出凭证。

4. 完成 Android 生命周期与状态最小修复。
读取实际 EngineService、async_runs 及 pi-subagents 固定源码后操作；引擎进程仍只能由 EngineService 管理，配置通过 SettingsManager，不增加平行启动通道。
在含最终状态补丁的独立候选 APK 中运行真实前台和后台委派。分别验证：完成；执行中取消；父引擎正常停止/重启；异常退出后的恢复；App 界面重建后的快照恢复；缺 node；测试目录不可写。故障注入只作用于独立测试环境，不能删正式 App node 或篡改用户目录。先从上游源码确定各事件预期，不能预设后台一定应继续存活。
采集实际 UID、cwd、PATH、TMPDIR、PI_SUBAGENTS_TEMP_ROOT、Node/引擎/扩展版本、子进程标识；不全量导出环境变量。每用例保存 App 显示、真实 run 产物、runner 与可观测子进程退出，区分子任务失败和运行器退出 0。复测空/损坏状态不误报成功；没有状态文件的旧行为单独验证。
paused/partial/rejected 等先查固定版本真实触发条件，可达则实际生成；不可达必须给源码依据及适用限制，合成枚举仅标解析测试。0.77 使用归档真实 run 或隔离真实运行，不能伪造“历史样本”。
验证：每个用例有输入、预期来源、结果、退出码、界面与原始证据；无遗留子进程和误报成功。仍有缺口必须写明确关闭条件。

5. 收口慢启动和内存处理。
独立评估 startup 候选：一包数秒启动不能证明六包冷启动，也不能证明 60 秒足够。测试真实固定六包冷加载、受控超过原8/10秒的迟到响应、超过候选等待的超时、启动失败后重试、停止再启动、旧代际迟到帧及此时用户编辑/切会话。不得覆盖用户正在输入的聊天、误关联旧响应或永远显示加载中。先复现，再做最小修复，不能只延长超时。
在同设备相同配置对比无扩展、仅 subagents、六包的启动耗时、进程内存、堆限制及设备可用内存，保留真实失败。区分 EACCES、堆耗尽与系统杀进程；不要照搬模拟器 1400 MiB 到所有设备，不在用户正式 App 制造 OOM。若需 C2/C4 接口，写出确切环境字段/路径/调用方；未取得接口不阻塞本任务独立可完成的部分。
验证：最终候选的慢启动/重试/代际用例和内存测量可复跑；策略与测量逐项对应。

6. 手机、平板和版本对应。
ADB 显式使用 D:/Android/sdk/platform-tools/adb.exe；先只读核对版本和 devices -l，不盲目重置系统网络、杀共享服务或循环重装。历史手机3B1647011PA00000、平板02888C1205441540，实时重查。物理设备按 C3→C2→C4 顺序交接使用，避免并发点按。用户已明确允许切换所需应用，无须因原前台不同重新确认；切换后仍断言目标包和截图尺寸，每次点击前重新 dump，禁用系统返回键。
原调试 APK SHA256=6d24e5bc3c71dd6b93cb2c61bc16e5cd487b4a72fcec44a5437d110acf58a22d 不含 C3 状态补丁；不能用于声称最终补丁真机通过。按项目构建规范产出新独立调试 APK，绑定源代码、依赖锁、资产、扩展和实际安装 APK 哈希；不覆盖正式包，正式升级和恢复交 W6-A。
平板 INSTALL_FAILED_USER_RESTRICTED 只能证明该次安装被拒绝。检查当时安装确认界面和设备设置证据，正常处理已授权安装所需确认；不得推定用户主动取消，不得绕过设备管理或关闭全局安全保护。若必须由用户在系统界面操作，明确具体一步和证据，同时继续手机/模拟器及离线测试。
候选真实模型测试遵守已有明确授权范围；若没有可核实授权，先完成 faux 全链，保留真实模型项给已有授权的会话/W6，不将历史两次调用视作无限计费授权。已有授权时核对候选版本及实际子模型配置，敏感信息不进入日志。
验证：手机和平板分别列实际通过/未验证，不能相互替代；模拟器独立标注。

7. 清理与交付。
先登记原 C3 留在正式 App 的测试会话和后台记录，仅按确切测试 ID/探针文本识别；不能清空全历史或删除混有用户内容的会话。纯测试记录通过已有安全操作删除后复读；混合记录或无独立安全删除入口时保留并如实列明，不为清理新增产品功能。测试配置、临时传输文件、调试包、输入法及模型/思考状态同轮恢复并复读。
C3/cleanup.log 指定的旧临时目录已有自动审批拒绝，原因仅 blocked by policy。不能换脚本/工具/改名绕过该拒绝；单列保留状态。新任务自己的临时目录按解析绝对路径、范围核验、归档哈希后清理；如再被拒绝保留原因，不声称清理完成。
交付 REPORT.md（FACT/INFERENCE/ASSUMPTION/UNKNOWN）、相对明确基线的产品补丁与测试补丁、CHANGED_FILES.md、依赖锁说明、完整输入/输出 SHA256.json、重跑脚本、真实运行夹具、APK 对应关系和两设备矩阵。原始失败日志保留，设备证据与代码版本严格对应。完整套件与运行证据未闭环不得写 C3 完成；可以明确区分已完成的产品修复与尚缺的验收条件。复盘可复用教训，现有规则足够则不堆叠新规则。无需 git 提交。
```

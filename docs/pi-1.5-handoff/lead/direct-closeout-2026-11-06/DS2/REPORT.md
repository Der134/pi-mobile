# DS2-R2 直接复审与修复

**FACT｜结论**：原交付 63 个清单成员独立双读匹配。复审新增 6 个可复现的脚本问题及 3 个 fresh 校验器误通过，均已在自有副本直接修正并留下红绿证据；没有再写返工提示词，没有修改共享 App、原交付或任何设备。交父任务统一复审与组合，当前文件不自行批准最终设备验收。

**FACT｜可合入补丁**：`patches/ds2-direct-vs-r2.patch` 基于封存 DS2-R2，只改 8 个脚本、测试和文档文件，无产品补丁。完整前后 SHA256、check/apply 退出码及后像字节比对见 `PATCH-VERIFICATION.json`。原 R1、R2 有效的局部证据仍保留。

| 编号 | 原字节的独立观察（FACT） | 直接修正与判据（FACT） |
|---|---|---|
| S1 | `/sdcard` 合法系统别名映射到 `/storage/emulated/0` 时，literal realpath 比较拒绝 | 先核系统存储根与 canonical 前缀，再创建；根/子目录始终按 canonical 包含关系和原 owner 复读。合法映射通过，原 symlink escape 门保留 |
| S2 | A 后 owner 已变，B prepare 仍 PASS 并改写 run-id | 已有 bundle 的 prepare 先复读 owner/扩展；matrix 不重复覆盖；前一 fresh 轮目视确认完成后才可准备下一轮。变 owner 拒绝且 identity 原字节不动 |
| S3 | cleanup 直接信任 capture.remote，删除另一个 run 的 fake 文件后仍 PASS | 所有待删 dump 在第一条删除前统一限为本轮 run 根 `dump-N.xml`；异常路径零删除，fake 外部文件保留 |
| S4 | 前台 `目标包.foreign` 仍 prepare PASS | 仅解析唯一 `mCurrentFocus` 的组件包名，精确匹配；不可解析、错包或调用失败即阻断 |
| S5 | 父进程 `目标包.foreign` 仍可进入 capture 目视门 | 父进程名按完整包名或该包的冒号子进程匹配；fresh 与 matrix 统一 pid/starttime/UID/cmdline 绑定 |
| S6 | 13 个普通 Text 节点分别写工具名也能当 13 卡 | 从实际 C3 `ui/chat.dart` 取 `工具 <工具名>，执行成功` 语义；普通文本负例拒绝，真实语义形状正控通过 |
| F1–F3 | fresh 离线 verifier 在缺 PNG 列表、错 UID、缺实际目视侧车时仍 PASS | 截图必须非空、文件/摘要/尺寸重读；实际 visual sidecar 与 capture 一致；统一完整进程门，三项均非 PASS |

**FACT**：S1–S6 调用实际 `ds6_app_runner.main` 或其实际公开校验函数，传输为明确的 fake adb/内存模型；S3 的删除仅发生在自有临时目录的虚拟设备文件系统。没有执行真实 ADB、手机/平板输入、真实模型或计费请求。`SCRIPT-PROBES-red.json`、`PORTABLE-SCRIPT-PROBES.json` 与 `FRESH-VERIFIER-RED-GREEN.json` 记录范围和原始观察。

**FACT｜其余必要保护**：持久 series 的三个 identity 字段必须是安全路径段；后续保存只使用当前显式传入的输出目录，不回写 JSON 中旧/被改的 host 路径。本机截图、dump、事件文件必须是当前证据目录内的真实直接子文件，拒绝路径越界。抓 dump 的错误不再被 `|| true` 隐藏。预存同名扩展在新建 workspace 前即拒绝。

**FACT｜真实 lens 字段核验**：固定 `de3ce94678b18f97894de14c14681f32f2df848175ce8134c47344e46349a563` 资产内的 pi-lens 为 4.4.8，代码有 `lspFilesConfirmed` 与 `blockingCount`，没有直接 `advisoryCount` 字段。C2-R5 受控 Android 原始归档 4 轮 diagnostics 中确有被 LSP 确认的 2322/6133 文本，支持 fixture 从真实规则标签派生计数。不是本轮新设备实测，详见 `REAL-LENS-SHAPE.json`。

**FACT**：原 fixture 在未设置 `PI_LENS_HOME` 时记录 null，三 null 不能证明同一状态根。本轮按固定 4.4.8 的 `machineStateDir()` 实现观察实际路径：显式环境值 trim/resolve，否则 `os.homedir()/.pi-lens`；没有改写环境或配置。`sameProject` 不再接受空/缺失路径。A/B/C 的工作流明确要求在 App 内停止并重启引擎，仅新建会话不足以证明独立进程。

**FACT｜测试与重跑**：最终命令、退出码和原始 stdout/stderr 在 `SUITES.json`、`PORTABLE-COMMAND.json` 及相应日志；在应用补丁后的完整 R2 副本中执行 `tests/test_safety_closeout.py --out <新的绝对TEMP目录>`，输出拒绝回写交付树。`files/` 只存必要后像，不能当完整源码直接运行；复制与重放步骤见 `REPLAY.md`。旧 21 项与实际主入口 9 组、6 场景及 8 个输入/证据路径检查分别列示，不合并成产品通过总数。fresh 三组红绿和完整同身份正控另列。

**FACT｜隔离策略决定**：父任务已接受成功替换 pi/npm 后裁剪其旧隔离、保留最新待恢复 lens 隔离的原策略；不新增产品能力。见 `QUARANTINE-DECISION.md`。最终公开组合和正式恢复包仍由父任务统一验证。

**UNKNOWN｜边界**：真实 13 工具、App 页面与像素、外部存储权限/实际 ABI/native 链接、设备资源、最终 APK 仍缺同一冻结组合的设备证据。现有卡语义不含 toolCallId，不能仅凭工具名证明跨会话的对应；父任务的专用新会话与 debug 只读状态来源需补这条绑定。当前脚本修复只提供可审查候选，不将上述未知改成通过。

**FACT｜收尾**：原 63 成员收尾复读与共享 App 状态见 `FINAL-CHECKS.json`；本轮 TEMP 所有权与清理见 `TEMP.json`、`CLEANUP.json`，旧拒删根未触碰。没有提交 git，也没有改长期记忆或 AGENTS。已有的回源、每阶段身份、owner 前置验证和无证据不通过规则覆盖本轮缺陷，无需另加永久规则。

参考：[Toybox readlink 官方源码](https://raw.githubusercontent.com/landley/toybox/master/toys/other/readlink.c) 将 canonical 路径解析与缺失目录区分；该源码检查不代表目标设备版本验证。

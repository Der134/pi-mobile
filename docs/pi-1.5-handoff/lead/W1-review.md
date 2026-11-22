# W1 交接独立复核与补正派发

日期：2026-11-04。范围：交接审核及后续提示词；本轮未运行引擎、模型、构建或设备测试。

## 结论

**INFERENCE**：W1 可作为 W3/W4 的扩展研究输入接收；下列文档口径及材料归档现已由 lead 直接补正，独立运行验证归 W4。不是六包手机/平板可用验收。依据为下列本地文件与原始记录复核；后续重跑与 Android 行为仍可能推翻桌面预期。

**FACT**：报告输入 SHA256 为 `dad2171184a72cbf3cf5d95c40df1c7c41dd763f742252e9bc8767387bb8b1ae`；此哈希为补正前版本；原稿已保留，主报告与备份已同步修订。10 个交接文件与 `_scratch/pi-1.5-upgrade-2026-11-04/w1/` 同名副本逐字节一致。10 个桌面 guard 文件当前哈希匹配 ENVIRONMENT.json 起始记录；6 包当前 manifest 版本、lock integrity 匹配记录。这里只证明这些文件的当前字节一致，不证明过程中从未改动或完整供应链已验收。

**FACT**：本轮读取六份运行摘要、探针以及临时目录 logs 的七份原始记录。原始 get_commands 有167条，其中44条 extension 来源；摘要将其中42条归六包，另2条为 llama/mcp。probe 列34工具（六包24、内建及其他10）。原始日志包含 todo 成功、ask select 同 id 应答、lens 激活及 outline 成功、未激活 outline 失败对照、subagent guide 成功。复核数据见 [W1-review-verification.json](W1-review-verification.json)。本轮未独立重跑，不能称独立运行验收。

## 必须补正的四项

### R1：保存可复现输入与原始帧（交接缺口）

**FACT**：仓库 W1/evidence 的运行记录是加工摘要：UI 帧省去 type、部分 response 省去 id、工具 content/details 被字符串化或截断。例如 runtime-d-ask.json 的 select 缺 type，不能直接喂给 extension_ui.dart:134 的入口。原始日志仍在 `C:/Users/12648/AppData/Local/Temp/pi-w1-2026-11-04/logs/`，九个顶层 .mjs/.ts 脚本和 cwd/sample.ts 也仍存在；这些材料未在交接目录保存。

将可复现脚本、样本、必要环境变量名与假响应、完整命令、退出码及脱敏原始 JSONL 帧归档；保留摘要为阅读版，注明转换规则。不得恢复缺字段来冒充原始帧。复核文件哈希后由 W1 清理自己临时目录，并留不存在的检查结果；不要由其他 worker 删除尚未归档的材料。

**UNKNOWN**：摘要与 --offline 不能证明所有扩展绝无外网访问。临时 rpc-lib.mjs 继承 process.env；faux 脚本能证明选定模型路径使用本地响应，尚缺整个进程树的网络观测/阻断证据。把“零网络”收窄到有证据的模型路径；不要求为报告补正新增真实网络或付费调用。历史开始/结束均未读取凭证的绝对断言不由当前哈希证明。

### R2：不能把降级说明当作主功能验收

**FACT**：W1:68、148、216、385、392 将可用子集/明确降级列为目标或验收；§6 标题还写“不改六包源码”。用户确认六包手机和平板可用，派发版 v3 允许必要适配，要求逐包主功能证据。

将降级列为缺口告知，不据此关闭核心功能。powerline 的信息等价方案须逐项对应数据来源、操作和更新时机；lens 须验证承诺的代码智能操作，单纯加载/开关不算。必要的扩展适配可以实施，优先最小改动，记录基线、补丁、维护方式；不能将 W1 的“不建议改包”升格为禁止。原生缺口由 W3/W4 联合解决，未解决即保留阻塞。

### R3：清除帧不能证明是工厂组件

**FACT**：W1:376 的“只收到 clear 的工厂型 widget”容易导向错误检测。已读桌面 pi 1.5.0 `dist/modes/rpc/rpc-mode.js:123-135`：undefined 与数组可发送，工厂函数不发送；正常可显示 widget 也会发送清除帧。

提示只依据固定包/版本能力清单及源码，清除帧只删除对应 widgetKey。按 key 存储、独立清除、ANSI 显示清理的需求成立（App extension_ui.dart:88-98、165-170、188-193）；不要把收到 clear 当作识别终端组件的机制。

### R4：对话框超时的删除发生在引擎侧

**FACT**：W1:138 声称超时后 App reply 返回 null 丢弃。App extension_ui.dart:201-206 只有 pending.remove(id) 为空才返回 null，未按 timeout 自动清 pending；引擎 rpc-mode.js:45-75 的 cleanup 删除的是引擎 pendingExtensionRequests，616起收到迟到回复再查该表。因此当前 App 仍可能发出迟到回复，由引擎忽略；不能写 App 已正确处理超时。

修正归因。W4 用真实协议帧覆盖超时、取消、迟到点击、并发及重启；以实际引擎接收和宿主弹层状态作判据，不只检查 reply()。

## W4 必须携带的补充条件

- editorText：缓存回读先复现。已消费的文本不得在页面重挂载时覆盖用户新草稿；一次消费须同时覆盖已挂载实时接收、未挂载后接收、空字符串清空、会话/引擎切换。依据：extension_ui.dart:129、196-197、222；chat_page.dart:271-274。
- powerline 配置：源码 index.ts:618-639 直接写全局或项目 settings.json；W4 明确通过 SettingsManager 管理 App 侧配置及必要扩展写入协调，测试不丢其他字段，不以命令 handled 证明持久化正确。
- lens 原生：本机 @ast-grep/napi 与 cli 0.51.0 optionalDependencies 均无 android 平台条目；这是所审版本的供应缺口，不是所有路线绝对不可行。认证范围证据为包内 docs/release-qa-baseline.md:174。
- subagents：0.84 src/shared/node-executable.js:16-19 会回退 node；App engine_service.dart:556-595 有垫片。旧证据不能替代0.84前台/后台、取消、重启和异步快照验收。

**INFERENCE**：以上条件不阻塞 W3 资产工作与 W4 源码分析/独立宿主修复。W4 把 W1 摘要当作运行夹具前须拿到 R1 材料；正式 Android 验收仍依赖 W3 资产。W5 第二期安排不变。

## 直接修正结果

**FACT**：用户要求能直接修正就直接修正，lead 已修正主报告及备份，保存原稿并归档历史运行材料；见 [补正记录](W1-corrections/README.md)。不再派发 W1-F，也不再要求 W6 等 W1-F。上文为修订前发现的依据，不表示仍需 worker 重做文档补正。

**UNKNOWN**：独立重跑和设备验证尚未执行；W4 使用已归档材料继续本来要求的协议验证，并记录实际运行结果。原临时目录仍由其拥有者确认空闲后清理。

**INFERENCE（复盘）**：已有证据回源和主功能验收规则覆盖本次问题，未另增永久规则。

**FACT（收尾）**：17份历史运行材料归档哈希一致，12处本地引用有效；W1主报告与备份一致，其他9份W1交接文件未变；App仓库状态清单与本轮起始一致。修订报告 SHA256 `7e8eda7ede1b1bc9c714aa4c5d4bb4e09c184c3f8ccfccf749e47ee083d66a9b`。验证命令退出0，详情见 W1-review-verification.json；没有以文档检查冒称运行/设备通过。

# C4 原主任务：powerline / web-access 宿主交付

**FACT**：本子任务只改系统临时副本中固定 `pi-powerline-footer 0.22.0/index.ts`，交付独立补丁和包；共享 App、固定 npm/引擎资产、用户 auth/models/mcp、正式安装均未由本子任务写入。App 参考源为 C3-R4 `candidate-source.zip`，全部输入 SHA 见 `INPUTS.json`。本文件不改变 C1 的原表或 098/115 状态。

**FACT**：最终适配包 `pi-powerline-footer-0.22.0-C4-rpc.zip` SHA256 为 `dae9e07cd97c7ae37b74c6fd84f416aa1d6d8be2fc5ba1b3b2bc1fc3261c5ead`；最终 index SHA256 为 `006a9b6da807aac71443d00f8a7ba08b281fbc9363374301f8afe5883c7e8f51`，固定原 index 为 `17a0223ec5f70606002ed433a48e86048ce8bd604d9267339bce94cca76afefd`。`powerline-rpc.patch` 独立 check/apply 后逐字节匹配最终 index，见 `patch-verification.json`。

**FACT**：修前真实 pi 1.5.0 RPC 运行 `/queue` 和 `/stash-history`，返回 handled 但对话框为 0、editorText 为 0、队列未编辑；红例退出 1。原因回源是共用 `showSelectOverlay` 直接调用 RPC 不执行的 custom 工厂。适配仅在 RPC 回退到已有 select，并返回原 SelectItem；原队列/历史逻辑及 App 输入框复用。最终同入口出现 5 个真实选择往返、2 次 editorText，队列落盘 sent，退出 0。来源：`raw/powerline/before-*`、`after-*`，`powerline-index.ts:1464`。

**FACT**：新增字符串 widget 使用包自身 `buildSegmentContext` 与 `PowerlineQueueStore`，并未用 App 的相似统计值冒充扩展状态。`powerline-status` 含模型、思考、上下文、父会话账本成本、子代理成本、cwd、git；`powerline-queue-preview` 含实际活动队列。无分支时显示 unavailable，不把零计数宣称为干净仓库。来源：`powerline-index.ts:1556`、`:1570`、`:2942`。

## 实际入口与数据来源逐项表

| 主功能 | 现有 App 入口及实际来源 | 本次真实扩展入口、来源与证据 | 结论 |
|---|---|---|---|
| model / thinking | FACT：聊天模型按钮来自 get_state.model/thinkingLevel；参考源 `sources/candidate/app/lib/chat_page.dart:478` | FACT：新 powerline-status 来自 ctx.model 与包既有 thinking 选择逻辑；实际 `w1faux/w1-model · off`，见 `raw/state/result.json` | FACT：宿主真实帧已覆盖；UNKNOWN：设备页面未覆盖 |
| context | FACT：聊天/引擎统计来自 get_session_stats，经 percentFromStats 处理；`ui/engine_page.dart:267` | FACT：扩展使用原 CoreContextUsageCache/resolveDisplayContextUsage，不混作同一字段；实际 `1377/128000`，见 `raw/state/result.json`、`sources/packages/pi-powerline-footer/context-usage.ts:89` | FACT：扩展本源状态可传；UNKNOWN：两者在真实长会话条件下是否一致 |
| cost | FACT：App 原入口显示 RPC cost；`ui/engine_page.dart:274` | FACT：扩展成本来自 SessionUsageCache 的完整账本，子代理成本另列；`token-stats.ts:160`、`:168`、`:328`；空成本受控样本显示两项 $0 | FACT：通道与来源已覆盖；UNKNOWN：真实付费账本数值，缺授权样本 |
| cwd | FACT：App 工作区卡来自 SessionManager.effectiveWorkspace，`ui/engine_page.dart:86` | FACT：扩展 widget 使用 ctx.cwd；宿主实际隔离 cwd 与 get_state 绑定，见 `raw/state/result.json` | FACT：宿主显示真实来源；UNKNOWN：设备切换后的字段/截图 |
| git | FACT：App 参考源仅声明 gitStatus 并在非空时显示；全 lib 搜索未见赋值，`ui/engine_page.dart:97`、`:871`，不能计作现有等价功能 | FACT：扩展使用原 getGitStatus 异步缓存及订阅，原只读 Git 环境未改；真实临时仓库 `probe-C4`、untracked=1，见 `raw/state/result.json`、`sources/packages/pi-powerline-footer/git-status.ts` | FACT：宿主真实状态可传；UNKNOWN：Android git 能力与页面 |
| queue | FACT：现有 App 通用 select/editorText/widget 宿主可承载；原包 custom 无可见入口 | FACT：/queue → 原队列选择 → 原管理操作；edit 清条目并写输入框；取消保持 queued，会话定向条目在新会话/新引擎不显示，按 key 清空，见 `raw/powerline/queue-boundary-*`、`queue-restart-raw.json` | FACT：宿主已覆盖；UNKNOWN：设备操作/文件复读 |
| stash | FACT：App 已有聊天输入框，不另建编辑器 | FACT：/stash-history → 原 Prompt history → Stash history → Insert；原 stash 文件格式不变，见 `raw/powerline/after-*` | FACT：宿主历史取回已覆盖；UNKNOWN：设备输入法、草稿、恢复 |
| editor / reply / bash-mode | FACT：App 消费 set_editor_text 后 takeEditorText；挂载回读与会话切换丢弃在 `chat_page.dart:282`、`:293`、`:328`。原 /reply 已有非 TUI select 回退，见 `sources/packages/pi-powerline-footer/quote-reply.ts` | FACT：本补丁复用现有 select 与 setEditorText，不实现终端编辑器。UNKNOWN：RPC 的 getEditorText 不能证明能读取 App 当前草稿，终端快捷键/粘贴板/常驻 bash 编辑器未获得等价设备证据 | UNKNOWN：这些完整终端操作仍须逐项明确支持范围，不能用静态“不渲染”提示关闭主功能 |

**FACT**：最终 index 的 6 项必要宿主检查记录在 `final-checks.json`：queue/stash、包本源 state、widgets=false、取消/会话切换/引擎重启、关闭后再打开 queue、实际全局/项目文件及坏 JSON。它们是 6 个检查入口，不是全部 C4 主功能完成数。Dart/App analyze 与逻辑套件归根 C4 组合检查，本子任务没有重跑 App 整套或据旧版本结果宣称通过。

**FACT**：独立复核指出两项本补丁偏好回归，均已在交付前处理：保留 `editorPerf.options.widgets` 门禁并实跑 widgets=false；关闭 powerline 后重新 `/queue` 曾重发 1 个非空 widget，真实红例退出 1，加 `!enabled` 后同入口非空为 0、退出 0。来源：`raw/powerline/after-widgets-off-*`、`disabled-before-*`、`disabled-after-*`。关闭当下的 clear 不代替后续操作验证。

## 配置写入：顺序已核验，跨进程仍有缺口

**FACT**：真实 powerline 命令全局写入后，实际 ConfigStore + mergeSettingsPatch 的顺序写入保留 powerline 与哨兵键；隔离项目文件已含 powerline 时只更新该文件，保留 preset/sentinel，全局字节不变。损坏 JSON 在扩展命令后、App 委托调用前后均保留相同字节，App 委托退出 255。来源：`raw/settings-files/result.json` 的时间/hex/SHA 快照和子进程 stdout/stderr。

**FACT**：本重放调用的是 C3 最终源中的真实 ConfigStore + mergeSettingsPatch，**没有调用 SettingsManager 实例**。SettingsManager 参考源的 `_updateSettings` 委托给这两段实现，见 `sources/candidate/app/lib/settings_manager.dart:33`；实际 App 入口由根 C4 的独立宿主/设备检查提供。本子任务不把委托重放称为 App 页面写回验证。

**FACT**：跨进程红例仍在：受控调度先让 App 委托读取 placement=below，再执行独立 Node/真实 powerline 命令写 above，最后让 App 原子提交先前快照，结果回到 below，退出 1。其原始字节/命令帧见 `raw/settings-race/`。这是确定性地安排一种合法交错，证明丢更新的可能；未测现实发生率，不把测试同步点说成产品里的延迟。

**UNKNOWN**：ConfigStore 每文件进程内队列与原子 rename 不约束另一 Node 写者。尚缺 App/扩展两个写者共同串行的实现和同一红例的修后证据；不能单边加锁、重读或抽纯函数后称关闭。接口要求见 `SETTINGS-INTERFACE.json`，由 C3/集成方确定现有进程边界内的协调入口；本包不修改 EngineService。

**FACT**：第六检查初次观察到坏 JSON 已保持原文，但测试委托进程退出 0，外层断言失败；改为 async/await 的当前测试入口实际退出 255，外层检查退出 0。原失败及修后记录均保留，产品 ConfigStore/SettingsManager 未改。

**INFERENCE**：先前测试入口直接返回带有错误监听器的 Future 可能解释退出 0；旧入口源码未单独归档，也未做该写法的独立对照重放，因此不把这一解释认定为已证实根因。若旧脚本或执行条件另有差异，须重审此归因；最终六项有效证据不依赖该归因。

## web-access：受控、公网与 App 分列

| 入口/环境 | 本轮原始结果 | 判定边界 |
|---|---|---|
| FACT：固定 0.46.0 + 本地 faux 模型 + 隔离 SearXNG HTTP 端点 | FACT：fetch_content 取 220 字正文；web_search 得 1 个受控来源；source_check 得 1 源/4 段与 hash，`raw/web-iana/result.json` | FACT：实际工具/缓存/引用提取链；不是公网检索质量证据。source_check 明示 status=unclear、confidence=0.30，需要人工核对，不能称已证实主张 |
| FACT：无凭证公开 `https://www.iana.org/domains/reserved` | FACT：固定包 HTTP 路径得到 3200 字/3285 B、154 行、标题 IANA-managed Reserved Domains；同上原始工具帧 | FACT：只有该公开页面抓取样本；不是真实收费搜索供应商验证 |
| FACT：默认 SSRF 配置与主机 fake-IP DNS | FACT：example.com 解析为 198.18.0.200，首先拒绝，见 `raw/web-initial/`；仅在隔离配置允许 198.18/15 后，example.com 仍因短脚本页完整性判断拒绝，见 `raw/web-example-allowfakeip/` | FACT：两条原始失败保留，未改用户配置；这是本地观察，不声称上游官方已知缺陷/限制。随后采用正文更长的 IANA 样本成功 |
| FACT：显式 OpenAI 搜索、无凭证 | FACT：明确 unavailable/0 successfulQueries，未伪称真实联网供应商通过；`raw/web-iana/result.json` | UNKNOWN：真实供应商成功分支，缺用户授权/真实凭证条件，不在对话索取凭证 |
| FACT：/curator off 与 /websearch，真实引擎入口 | FACT：均 handled，/curator 实际写隔离 workflow=none；/websearch RPC custom 不提供终端界面；`raw/web-iana/result.json`、`raw.json` | FACT：引擎行为；App 的提示/可见结果需要自己的入口证据 |
| FACT：App 命令识别与说明 | FACT：`local_commands.dart:113` 从 sourceInfo.path 取来源；`:140` 只对该包 websearch 提示；chat_page.dart:1021 使用它且仍转发命令。/curator 不被此函数拦截 | FACT：既有修正保留，本轮不改 App 源。UNKNOWN：设备实际说明、来源匹配及工具卡/结果展示 |

## 维护、交付与残余

**FACT**：可应用补丁、最终 `.ts`、原 `.ts`、完整适配包、假配置生成器、原始输出、输入/输出 SHA、复跑脚本在本目录；安装步骤见 `DEVICE-FIXTURE.md`，复跑见 `REPRO.md`。适配包未添加第三方库；主机真实引擎装载/执行覆盖其 TS 解析及实际分支，未声称完整 TypeScript 静态检查。

**FACT**：同路径中间包重封记录见 `PACKAGE-HISTORY.json`。此前包未实际安装到设备，最终当前值以 `package-binding.json` 与本报告完整 SHA 为准。

**UNKNOWN**：手机/平板新包页面、隔离配置写回/复读、输入法/草稿、真实模型账单、常驻 bash 编辑器、终端快捷键及跨进程配置协调尚无本子任务关闭证据。设备执行者通知系统安装返回用户限制/取消；本子任务不重试安装，也不把宿主帧替代设备截图。

**FACT**：收尾对本轮独占 TEMP 根的 PowerShell 清理被自动审批审查拒绝，工具原因为 `blocked by policy`，整条命令未执行，不能记为已清理。归档前只读检查未列出该根的 Node 进程，交付 110 项哈希复核无差异；来源和拒绝范围见 `cleanup.json`。本子任务未更换工具重试，也未触碰旧拒绝目录；本轮 TEMP 根及本轮路径标记保留。

**INFERENCE（复盘）**：可复用教训是既有开关必须覆盖新发布路径，验证“关闭”要包含关闭后的操作，测试进程结束状态须回源到实际错误。依据是本轮 disabled 与 Future 测试红例；若后续表明这些入口并不共享该契约则应重审。本轮现有 AGENTS 的最小改动、真实入口、证据和回源规则已经涵盖，不新增永久规则。

# 原 C4 主功能：已有证据分项对照

**FACT**：本表只汇总归档源码、脚本和原始运行结果；本次没有执行产品测试、设备操作、网络访问或产品修改，只新增本文件。表中的宿主、平板和支持范围分别判定，不形成一个“全部通过”总数；C1 原编号和 44 路径表未改。[H-report]、[T-runtime]、[T-web]

**FACT**：powerline 平板样本绑定 C3 final-v2 APK `c4e7e9683596b140eb8c998a3e3a2b2f3b711a3d49db97010c05e2b52ec88cc6`、源码 `9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c`。web 平板样本绑定 APK `673e72061ef92d4b983bf95227bb5f25a1fa0f54e336ea0ad668d6afca638008`、源码 `676459fa773b416da2452e637322be8d1c0ff03cf5f6164e0c3c10e9fc6c74e9`；不能互换这两轮实装身份。[T-installed]、[T-web-installed]、[T-runtime]、[T-web]

**FACT**：最新实装记录 [T-latest-installed] 已绑定最终 APK `a0ea70a13f3b89b46b3c163ef16b3493e3dd7a2eb658a9b3aca4cd5aebe0cab6`、源码 `fb2889dd533be2862c390bc0d09204fa88885686dbee30b84119a4f6a889ac14`；交付与设备四次读取 SHA 一致、zipValid=true，记录 PID 为 29126。该记录证明安装身份，不证明新引擎启动或页面结果。

**UNKNOWN**：本表收集的证据中尚无最终同入口平板复跑；下列旧实装结果不归到该最终 APK。其主机定向组件/提示检查、构建身份已记录于 [F-report]、[F-binding]，设备项仍需最终同入口截图、运行输出和文件复读才能关闭。

| 主功能 | 脚本／源码来源，不能代替运行 | 宿主真实运行 | 实际平板，保留原 APK 绑定 | 未关闭范围与所缺证据 |
|---|---|---|---|---|
| model / thinking | **FACT**：适配包 `publishRpcState` 消费本包 `buildSegmentContext` 的 ctx.model、thinking 解析结果，`powerline-index.ts:1556–1568,2942`；App 自己的 get_state 模型按钮不是这份扩展状态。[H-report]、[S-powerline] | **FACT**：真实固定引擎帧为 `w1faux/w1-model · thinking off`，并有同轮 get_state。[H-state] | **FACT**：c4e7 样本原始 widget 为 `openai/gpt-6.1-sol · thinking medium`，同文本进入 56 语义树；这是显示的模型状态，不是已向该模型请求的证据。[T-runtime] | **UNKNOWN**：a0ea 最终页面复跑；完整实际模型切换后扩展更新须有同一轮 get_state、widget 与页面。673e 的 picker 选择红屏及其修复另归 [F-report]，不算本项成功切换。 |
| context | **FACT**：扩展用 CoreContextUsageCache / resolveDisplayContextUsage 回退；App 的 get_session_stats / percentFromStats 是另一个消费入口，不能借其 token 值补扩展覆盖。[H-report]、[S-powerline] | **FACT**：扩展真实 widget 从 `0/128000` 更新为 `1377/128000`，同轮 stats 为 1377。[H-state] | **FACT**：c4e7 实际扩展 widget 与 56 语义树均含 `context 0/272000`。[T-runtime] | **UNKNOWN**：真实长会话、压缩、流式过程与回退条件的数值正确性；需相应引擎/会话帧及扩展更新。零上下文样本不能完成这些条件；a0ea 尚待复跑。 |
| cost / subagent cost | **FACT**：扩展由 SessionUsageCache 取完整账本 cost、subagentCost；当前发布美元原值，不借 App 统计卡数值。[H-report]、[S-powerline] | **FACT**：隔离 faux 模型样本为 `cost $0 · subagents $0`。[H-state] | **FACT**：c4e7 widget 与 56 语义树显示两项 `$0`。[T-runtime] | **UNKNOWN**：真实付费账本、子代理费用累计及一般费用保证；缺获准的相应账本样本。web fixture usage=0 也不能证明所有 slash 后续免费；a0ea 尚待复跑。[T-web] |
| cwd | **FACT**：扩展取 ctx.cwd；App 工作区经 WorkspaceManager → EngineService.cwdOverride → SessionManager 传递，不能以支持目录常量替代。[H-report]、[S-powerline] | **FACT**：widget 为该轮独占隔离 cwd，Git init stdout 与 widget 指向同一个 statecase/cwd。[H-state] | **FACT**：c4e7 widget 与 56 语义树为 `/data/data/com.pipocket.pipoc.debug/files`；原始 stat 复读其与 `/data/user/0/.../files` 同为 `65086:1409083`。[T-runtime] | **UNKNOWN**：实际工作区切换后的扩展 cwd 和 session 绑定；当前只证明这两个 alias 的当次同 inode，不证明所有路径等价；a0ea 尚待复跑。 |
| git | **FACT**：原包 `git-status.ts:121,129,173,249,303` 启动 git，cwd 为 ctx.cwd，设 `GIT_OPTIONAL_LOCKS=0`；branch=null 时发布 `unavailable`，不能把零计数称为干净仓库。[S-boundary]、[S-powerline] | **FACT**：真实临时仓库最后发布 `git probe-C4 staged=0 unstaged=0 untracked=1`；初始化及先前 unavailable 帧均保留。[H-state] | **FACT**：c4e7 实际 widget 与 56 语义树为 `git unavailable`。[T-runtime] | **UNKNOWN**：Android 该 Node PATH 能否执行 git、实际仓库分支/计数；unavailable 本身不区分“无仓库”与“git 不可执行”。需真实只读 git stdout/stderr、仓库输入及 widget；a0ea 尚待复跑。 |
| queue / widgets | **FACT**：原 custom 选择器在 RPC 回退到既有 select；activeItems 来自 PowerlineQueueStore，空集按 widgetKey 清除；发布同时检查 enabled 与 widgets 偏好，`powerline-index.ts:1464,1556–1576,1833,1848`。[S-powerline] | **FACT**：修前 `/queue` handled 而无 select/editorText，红例 exit1；修后 Edit 写入原文本并标 sent。取消保持 queued、定向会话过滤/引擎重启、widgets=false 均有实际检查。关闭后再开 queue 原会重发 1 个非空 widget，补 enabled 门后同入口为 0。[H-report]、[H-checks]、[H-powerline] | **FACT**：c4e7 select/reply 同 ID；取消后文件仍 queued，Edit 后文件 sent、发 `probe-C4-queued-text` 并清 preview key；71 页面有该草稿。97/104 关闭与取消后均无状态/队列 marker，111 重新启用后两者出现。[T-runtime] | **UNKNOWN**：a0ea 同入口重放；平板未完成定向会话过滤的独立 session-ID 证据，115 草稿不丢不等于会话切换证明。设备日志含重新播种，不把 Edit 后 sent 外推为最终队列空态。[T-runtime] |
| stash | **FACT**：`/stash-history` 复用原历史存储、select 与 `setEditorText`；Insert 不需要新增编辑器，`powerline-index.ts:2488,2516,2744`。[S-boundary] | **FACT**：真实 `/stash-history` → 历史项 → Insert 的选择往返后发 `probe-C4-stashed-text`，与 queue 合计 5 个选择往返、2 个 editorText。[H-report]、[H-powerline] | **FACT**：c4e7 stash 选择链同 ID，原始行 29 发该文本，85 语义树与截图记录该草稿。[T-runtime] | **UNKNOWN**：a0ea 复跑、完整 stash 新增/删除及所有历史快捷键；需各自原始写回/复读和实际入口，本次只关闭已有历史 Insert 样本。 |
| editor / draft / reply / bash-mode | **FACT**：本补丁仅复用 App 既有 select、set_editor_text 与输入框；`getEditorText` 的 RPC 结果不能充当读取 App 当前草稿的证据。shell 另走 ManagedShellSession，默认 SHELL 或 `/bin/sh`，不由 Insert/Edit 覆盖。[H-report]、[S-boundary] | **FACT**：queue Edit、stash Insert 的实际 RPC 写草稿成立；没有以普通聊天发送 shell 作为 bash-mode 测试。[H-powerline]、[H-report] | **FACT**：c4e7 的 71/85 有截图及文本；75 remount 保留 `probe-C4-new-draft`，115 stop/start 序列后保留 `probe-C4-engine-change-draft`，后两项是语义树与尺寸门记录，非该分析器独立目视截图。[T-runtime] | **UNKNOWN**：终端完整编辑器、快捷键、剪贴板、/reply 全路径、常驻 bash-mode、实际当前草稿反向读取；需明确支持契约与各自真实入口证据。a0ea 草稿/页面仍须独立复跑，不能新增移动端编辑器来补计数。 |
| settings / concurrent writers | **FACT**：App 配置写仍归 SettingsManager；R1 主任务重放调用真实 ConfigStore + mergeSettingsPatch 委托，不是 SettingsManager 实例。跨进程协调接口仍 open。[H-report]、[H-interface] | **FACT**：顺序写保留 powerline/哨兵，假项目更新不变全局，坏 JSON 三次 SHA 相同且 App 委托 exit255。另有确定交错：App 读 below → 独立真实 powerline 写 above → App 旧快照提交 below，extensionUpdateLost=true；未修。[H-files]、[H-race]。**FACT**：独立 [H-app-checks] 实际调用原 SettingsManager，plain/BOM 各32次快照，但执行源是 `d0080c440087f945bf3687206f2f11f8a69ef9a4442da068cea18dfc6b17159e`，v2 仅相关文件相等映射。 | **UNKNOWN**：上述 main 设备帧不证明 App SettingsManager 页面写回或跨进程协调；供应商页面另有 root 消费者交付，不能用该结果补本项并发红例。 | **UNKNOWN**：共同串行两个写者的实现、同一交错修后证据及最终 APK 设备写回/复读。进程内队列/atomic rename 不约束独立 Node 写者；不能称已修。[H-interface] |
| web fetch_content | **FACT**：固定 pi-web-access 0.46.0 dist SHA `5c29722416ef5dd2a6e075899f8bdeb8ef285ee32258ac5e9c61ac5f6bee31e6`，未暗改；闭包 tar 包含既有递归依赖，不新增库。[T-web] | **FACT**：固定引擎实际抓受控 `/article` 得220字符；无凭证 IANA reserved 页得3200字/3285 B。example fake-IP/短页失败原始输出保留，属于本地观察。[H-web]、[H-report] | **FACT**：673e 会话 6→8 / `call_probeC4_web_0` 与 server 回合对应，真实本地 GET、220字符正文进入后续请求；189 截图显示成功卡、同 URL 与标题。[T-web] | **UNKNOWN**：a0ea 复跑；平板公网、PDF/视频/可选原生路径和普遍抓取能力需各自授权输入与实际运行，宿主 IANA 样本不替代这些分支。 |
| web_search 工具 | **FACT**：固定工具与 `/websearch` 命令是不同入口；本轮明确指定受控 SearXNG HTTP 服务。[H-web]、[T-web] | **FACT**：1 条受控来源；显式 OpenAI 搜索在无凭证条件下返回 unavailable，不能计作收费供应商成功。[H-web] | **FACT**：673e 会话 9→11 / `call_probeC4_web_1`，server 第5行返回 tool call，实际本地 `/search` 得1来源；189 卡有相同 query/provider。[T-web] | **UNKNOWN**：公网质量、收费/授权供应商成功及 a0ea 重放；需相应固定输入和实际供应商结果，不索取真实凭证来凑通过。 |
| source_check | **FACT**：固定实现返回可检索 artifact 与 passages；本样本明确说明没有自动语义支持/反驳判断。[H-web] | **FACT**：1来源、4 passages、status=unclear、confidence=0.30，不是主张已证实。[H-web] | **FACT**：673e 会话 12→14 / `call_probeC4_web_2`，artifact/result 进入后续请求；196展开、197截图同时见 unclear、0.30、p-1-0…p-1-3。[T-web] | **UNKNOWN**：自动语义判定未被该工具结果提供，不能转成 App 缺陷或支持判定；其他语义能力需明确契约。a0ea 相同卡/展开尚待复跑。 |
| `/websearch` 命令 | **FACT**：实际缓存 sourceInfo.path 指向已部署固定 dist；固定 `:28799` 启本地 HTTP curator，`:27276–27298` 浏览器入口在 Android 路径尝试 xdg-open，`:28790–28796` 返回结果可 triggerTurn:true。R1“RPC custom 无终端界面”的归因不适用于此固定 bundle，已在 [S-route] 回源纠正。 | **FACT**：R1真实 prompt 返回 handled；仅此不证明浏览器/返回链或零模型调用。[H-web] | **FACT**：673e 实际有 Android 提示并继续转发；日志给本地URL与 `spawn xdg-open EACCES`。无参数本次curator 0queries/0results；新 session 行18结果正文逐字等于 server 第13行第五次模型请求 lastuser，行19为完成回复。[T-web]、[S-route] | **INFERENCE**：返回与 timeout 分支吻合，但具体 callback 原因缺枚举，仍可被 onSubmit 等更细事件推翻。**UNKNOWN**：完整Android浏览器GUI契约/实际流程与 a0ea 新提示复跑。673e“终端界面”literal 误述是本地审计发现；不称上游官方已知限制，不据此新建GUI。[S-route] |
| `/curator off` | **FACT**：同一实际缓存 dist 来源；固定 `:29001–29032` 保存 workflow=none，发 curator-config，triggerTurn:false；App web hint 不拦此命令。[S-route] | **FACT**：真实命令 handled，隔离配置复读 workflow=none。[H-web] | **FACT**：673e 新 session 行16 curator-config 为 workflow:none，命令后实际 web配置仍none；191→194之间无新模型请求。第五请求不归到该 handler。[T-web] | **UNKNOWN**：其他 curator 参数/工作流、完整浏览器流程和 a0ea 复跑；需实际配置、回执与页面。不能从 `/curator off` 的 false 外推所有扩展 slash 流程不触发模型。 |

**FACT**：上述 powerline 状态均来自扩展实际 `setWidget`，并用该次页面语义文本对应；App 自有模型按钮、统计卡、cwd卡和可空 gitStatus 没有拿来补替扩展数据。对截图目视的结论仍以原设备执行者/冻结报告为来源，本次整理者没有重新操作或独立目视设备。[H-report]、[T-runtime]、[T-web]

**FACT**：web 已冻结证据共5次受控模型 HTTP 请求：前三次依次产生 fetch/search/source_check，第四次结束，第五次接收扩展生成的空 curator 摘要；原始 `/websearch` 字符串不是第五次的 lastuser。fixture usage=0；该零值不证明真实供应商收费或任意扩展 slash 零费用。[T-web]、[S-route]

**FACT**：原 R1 独占 TEMP 的清理在进程创建前被自动审批拒绝，原因为 `blocked by policy`；未删除、未换工具重试。本轮整理未访问该目录，残留与 marker 保持停止状态。旧清理命令内的范围 guard 未执行；只读 Node 检查是历史时点，不声称当前仍无进程。[H-cleanup]

**UNKNOWN**：手机证据、外部编辑器GUI、正式覆盖安装 W6-A、全部最终 a0ea 页面与完整主功能验收不由此表关闭；分别需要对应消费者/设备/安装轮次的原始输入、源码资产绑定和同入口输出。Settings race 的未修结论不会被这些入口的单项成功自动关闭。

复跑时，先在新的独占系统 TEMP 按 R1 REPRO/DEVICE-FIXTURE 与 R2 package-prep 重建假配置；不要重用被拒绝清理的目录。宿主以 [H-checks] 的六个实际入口分别保存 command/cwd/exit/raw；设备由 root 排队，先核实实际 APK、扩展每文件 SHA、当前 sourceInfo.path，再按原 select/Edit/Insert、清空/取消/关闭重开入口保存 dump、包名/尺寸门、截图及文件复读。web 按新目录独立采集 server/session/配置，最后恢复本轮假配置并复读；冻结的 673e 文件不追加新结果。

**INFERENCE（复盘）**：本轮可复用判据是按“扩展真实来源→原始帧→实际消费者”分别闭合，并将费用与后续模型回合按实际请求判断；依据为状态来源区别、queue关闭后重发红例与web第五请求。现有 AGENTS 的回源/真实入口规则及用户本轮关闭后操作、停止拒绝清理的要求已覆盖这些判据，本整理未提出新永久规则。

## 来源索引

[H-report]: F:/workspace/pi-mobile/docs/pi-1.5-handoff/C4-R1/main-task/REPORT.md
[H-state]: F:/workspace/pi-mobile/docs/pi-1.5-handoff/C4-R1/main-task/raw/state/result.json
[H-checks]: F:/workspace/pi-mobile/docs/pi-1.5-handoff/C4-R1/main-task/final-checks.json
[H-powerline]: F:/workspace/pi-mobile/docs/pi-1.5-handoff/C4-R1/main-task/raw/powerline
[H-files]: F:/workspace/pi-mobile/docs/pi-1.5-handoff/C4-R1/main-task/raw/settings-files/result.json
[H-race]: F:/workspace/pi-mobile/docs/pi-1.5-handoff/C4-R1/main-task/raw/settings-race/race-result.json
[H-interface]: F:/workspace/pi-mobile/docs/pi-1.5-handoff/C4-R1/main-task/SETTINGS-INTERFACE.json
[H-app-checks]: F:/workspace/pi-mobile/docs/pi-1.5-handoff/C4-R1/checks/REPORT.md
[H-web]: F:/workspace/pi-mobile/docs/pi-1.5-handoff/C4-R1/main-task/raw/web-iana/result.json
[H-cleanup]: F:/workspace/pi-mobile/docs/pi-1.5-handoff/C4-R1/main-task/cleanup.json
[S-powerline]: F:/workspace/pi-mobile/docs/pi-1.5-handoff/C4-R1/main-task/powerline-index.ts
[S-boundary]: F:/workspace/pi-mobile/docs/pi-1.5-handoff/C4-R2/package-prep/boundary-review.md
[S-route]: F:/workspace/pi-mobile/docs/pi-1.5-handoff/C4-R2/web-device/route-source-review.md
[T-runtime]: F:/workspace/pi-mobile/docs/pi-1.5-handoff/C4-R2/runtime/ANALYSIS.json
[T-installed]: F:/workspace/pi-mobile/docs/pi-1.5-handoff/C4-R2/tablet/INSTALLED-APK.json
[T-web]: F:/workspace/pi-mobile/docs/pi-1.5-handoff/C4-R2/web-device/ANALYSIS.md
[T-web-installed]: F:/workspace/pi-mobile/docs/pi-1.5-handoff/C4-R2/tablet/INSTALLED-FINAL-APK.json
[T-latest-installed]: F:/workspace/pi-mobile/docs/pi-1.5-handoff/C4-R2/tablet/INSTALLED-LATEST-APK.json
[F-report]: F:/workspace/pi-mobile/docs/pi-1.5-handoff/C4-R2/hint-fix/CODE-REVIEW.md
[F-binding]: F:/workspace/pi-mobile/docs/pi-1.5-handoff/C4-R2/hint-fix/APK-BINDING.json

## 本表输入 SHA256

**FACT**：下表为本次直接读取并重新计算的证据文件；大包身份引用各 frozen binding/manifest，不把此处小文件核验写成重新装机。原始帧的完整输入清单分别在 runtime/SOURCE-BINDING.json 与 web-device/ANALYSIS-INPUTS.json。

| FACT 来源（相对 docs/pi-1.5-handoff） | SHA256 |
|---|---|
| `C4-R1/main-task/REPORT.md` | `6a4a9f75f886bfa71f860fa9265f70eca7137745b998f40d089248ec24dd3afe` |
| `C4-R1/main-task/powerline-index.ts` | `006a9b6da807aac71443d00f8a7ba08b281fbc9363374301f8afe5883c7e8f51` |
| `C4-R1/main-task/final-checks.json` | `509e10783408e03558321259647137dfb39b2af44a41c2f41da49fbd1e68b5b8` |
| `C4-R1/main-task/raw/state/result.json` | `e8a14d22c835a6cd4d70bcc9b58941ea1406551663bd28396b653c9c55849c0d` |
| `C4-R1/main-task/raw/settings-files/result.json` | `e3e1a12fe135009265b60c97267f5e82624eec068c3b6c8c5cc72118de8ad028` |
| `C4-R1/main-task/raw/settings-race/race-result.json` | `7b67f887fcc2a4ce12f837a30d1d05498ebc820e155c5b29c631777cdbd430d5` |
| `C4-R1/main-task/SETTINGS-INTERFACE.json` | `7661ad34e1c714bbcea958e216e82174a57a443957733bc8da31d4d1ab9b72b3` |
| `C4-R1/main-task/raw/web-iana/result.json` | `3d6db7e4c130a1637b1a8a660e516bf8406d2ee4cab551c30bad5257a18466d8` |
| `C4-R1/main-task/cleanup.json` | `dfb00649f5f90c17c0837d77d887e64989b6be1b1dcf740028e9abc427ac4cff` |
| `C4-R1/checks/REPORT.md` | `3d2ae2abc5c64e78ccf2a40930819139299807b507ff5f6fc579584723ea6265` |
| `C4-R2/runtime/ANALYSIS.json` | `ae76196523dbd3421e70a095fdb04f453bb5e2e8315aa61a190b0e02b5348ba8` |
| `C4-R2/runtime/ANALYSIS.md` | `e9554272f21e205728257ba7f635ad90c34a656a14f7e166496d2be1950632b7` |
| `C4-R2/runtime/SOURCE-BINDING.json` | `189a501d0974891f5824fd10111b3f46a582df93e5d0cc104715a6262fa32809` |
| `C4-R2/tablet/INSTALLED-APK.json` | `aedbd18735a1a651ffcfc9b76076c7fc69f74d5badf302ba85cab740408ce0ed` |
| `C4-R2/tablet/INSTALLED-FINAL-APK.json` | `72c31789d3df12dae349f6056a5aeaa6670389d863d2bb12df5459844ef6cbee` |
| `C4-R2/package-prep/boundary-review.md` | `76c7f6f3916f5d4fa2e737af77ec3e13a9b09730445f4a7cc9cd559e28b88497` |
| `C4-R2/web-device/ANALYSIS.md` | `e44a547a31885b423dc696c9fe7ab47f5e992685db2bdbc821f158897849cd46` |
| `C4-R2/web-device/ANALYSIS.json` | `3315132b6401674f194065cdcb903e5636e3f6f82850eee843bd72cc03f3496a` |
| `C4-R2/web-device/ANALYSIS-INPUTS.json` | `2a0614be51876aa927bb6b26d2e446ae8658b8e939cdbca6da8fd74b81451c8d` |
| `C4-R2/web-device/route-source-review.md` | `b0a2e5561436823711e7e25661427348a932003f5af3594641ad800e3c115c7c` |
| `C4-R2/hint-fix/CODE-REVIEW.md` | `d743e42e89afe31b03036ff76bf04b50f03aab10dd1955cb15ccb08ac44b671c` |
| `C4-R2/hint-fix/APK-BINDING.json` | `18636f18a69274db833fc698ebb3d19f02a5b06dd655d6a271ece86ea10771e5` |
| `C4-R1/main-task/raw/powerline/before-result.json` | `c2180406c28a38bb6c234f8885a13d2dffe63675fc408f924f7c661ea38b786c` |
| `C4-R1/main-task/raw/powerline/after-result.json` | `550bcb781d00b6b6b31df8041ab049d081d6d7d46ca5052810b7a4bc7b3d9b40` |
| `C4-R1/main-task/raw/powerline/after-widgets-off-result.json` | `a1fdfade49f4be2198652e5a48fd7dae00d18d81916fb900b3d43fea6bd986aa` |
| `C4-R1/main-task/raw/powerline/queue-boundary-result.json` | `654a609cc0057e92fa914381e2b1fad362e197ea320a11cd0a401fd756c0b920` |
| `C4-R1/main-task/raw/powerline/queue-restart-raw.json` | `ea9bc2e2ef2af0da7c16f8928ce14cb875625285cfb1e02e7f99be0981cde897` |
| `C4-R1/main-task/raw/powerline/disabled-before-result.json` | `541c346360f72f4f7af8ec6057cc60c3983f38b5a68dc06819dd2f5334703f8f` |
| `C4-R1/main-task/raw/powerline/disabled-after-result.json` | `3a63e55c9295bf9658630ff20a25b06997c7bc8410c0f01f443d739908d4a5e9` |
| `C4-R2/tablet/INSTALLED-LATEST-APK.json` | `a1f9380857b06e9103969d76aed67dbcd1cf3b9204b1cfc2c60d6856f55182cf` |

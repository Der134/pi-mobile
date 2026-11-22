# DS3-after-lead16 交付报告：large、取消与生命周期（宿主续做）

**FACT｜结论**：本轮在 FINAL16 共同源码（SHA256 7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659，622 文件）复原的独立宿主上，用真实 Node→EngineService→SessionManager→ChatReducer 链路和固定本地 HTTP/SSE 夹具复现了 512000 字符 large：**宿主通过**（555 帧、3 卡、A 卡参数 512051、各卡 FINAL/图片/同一 toolCallId 绑定、无迟到事件、源码 622/622 无漂移）。取消/断流/停止重启/后台恢复四个宿主场景全部通过。**这不能关闭手机/平板层**：设备 large 185.17 秒未完成、设备取消/恢复、subagent status.json 与真实设备帧仍未取得；本 worker 不自行关闭设备验收行。

## 0. 执行环境与能力（FACT/UNKNOWN）

- **FACT**：运行入口声明模型为 deepseek-v4.1-flash（会话系统提示）；思考档位/实际开关 **UNKNOWN**（入口未显示档位，未虚构 high）。
- **FACT**：本地具备 shell/文件/终端工具，Flutter 3.47.5、Dart 3.13.4、Node v24.21.0、Python 3.14.7；本轮所有命令/退出码/日志在 OPERATIONS.jsonl 与各 evidence 目录。
- **FACT**：未读用户 auth.json/凭证，未真实付费，未 OAuth，未提交/发布，未改共享 pipocket 产品/测试文件，未操作任何手机/平板命令。

## 1. 输入验证（FACT）

| 输入 | 证据 | 结果 |
|---|---|---|
| FINAL16 candidate-source.zip | checks/source-extraction.json | 427,334,154 B、622 成员、ZIP 完整性通过、无绝对/越界/链接成员、解包 622/622 与 SOURCE-BEFORE-BUILD.json 逐字节相符 |
| 源码内 pi.tgz | 同上 | 0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505，解包 6422 成员，CLI 1.5.0 可执行 |
| 源码内 npm.tgz | 同上 | cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866 |
| engine_manifest.json | 同上 | 31dfc95e5fae222818249f2de6f5b644784d276b7eb6c8a85b0d1bd7d79752a2，解析 assetVersion=16 / piVersion=1.5.0 |
| 已封存 DS3 direct 脚本 | checks/sealed-direct-scripts.json | 归档 SHA256 37aeed0d5450afa9d41016414a1586eb6eee902303083c464e884253391356fd；成员 42/42 与归档内 SHA256.json rows 相符（SHA256.json 自身不在 rows 中，单列 1 UNKNOWN）；sealed negatives 37/37、exit0、realSubprocessCalls=0 |
| 固定夹具 | checks/facts-for-report.json、evidence/host-large-secondrun/SERVER-METADATA.json | faux-server.mjs 3d37f4d9…、probe-c1-r2.ts 1490f036…、image.png 3778b71d…（4096×2048 RGBA，46259 B） |
| 双仓状态 | INPUTS.json | 根仓 HEAD 69ec483749f2139a548b6e2de4df968ca04e81b9（dirty 2275）；pipocket HEAD 7182ed947b97aba909dd39858d0ac0455b53262f（dirty 53）；均只读、未触碰 |

## 2. 既有两种 large 与各自 SKU/源码（FACT，不互相覆盖）

| 轮次 | SKU/环境 | 源码/引擎/APK | 结果 |
|---|---|---|---|
| 前次真实宿主 large | Windows 本机独立宿主，C3-R4 pipeline | App 源码 9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c；W3 引擎 pi.tgz 65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c（资产13） | 7.955 s settled，557 帧，3 卡通过（lead/C3-R4-latest-review/pipeline/PIPELINE-RESULT.json） |
| 既有设备 large | 手机 3B1647011PA00000，1440×3168，主包 c4e7e968… | v2 源码同上 9cba3213…；主包 large 实际 512000 字符 | **185.17 s 未完成**，found=false，seenRunning=true，serial6 641425 B、serial7 263 B（C3-R4/final-v2/phone-recovery-and-cases/large-observation.json）；原因仍 UNKNOWN |
| 本轮 FINAL16 宿主 large | Windows 本机独立宿主 | App 源码 7deca59b…（FINAL16）；引擎 pi.tgz 0b38ddf1…（asset16）；未构建/未安装 APK | **13.687 s settled 通过**（见 §3）；仅宿主层 |

**INFERENCE**：宿主 7.955 s（旧源码/资产13）与 13.687 s（FINAL16/资产16）不可互相替代，更不能覆盖手机 185.17 s；FINAL16 宿主结果只支持“该源码+该引擎在本机链路可收尾”，不证明 Android 主包/设备。

## 3. 宿主 large：真实链路与逐段测量（FACT）

证据：evidence/host-large-secondrun/（PIPELINE-RESULT.json、SUMMARY.json、CHECKS.json、wire-frames.raw.jsonl、wire-frames.redacted.jsonl、fixture-original/、SERVER-METADATA.json、SOURCE-STABILITY.json、COMMAND.json 及原始 stdout/stderr）。

- **FACT**：固定载荷为 C3-R4 原始 faux 响应生成器（未改载荷），请求模式 large：A 参数含 x 重复 512000 的 blob；服务端 2 次请求（non-followup + 跟随 tool result 的 followup），两次都声明 c1_multi。
- **FACT**：wire 555 帧 / 6,733,987 B / 最大单行 797,671 B / 494 chunks；原始 wire hash 5edbc6e0a5c447facd2d607ad37acde880187507ae85c133fe771c789e8d9cec（wire-frames.raw.jsonl，555 行）。文件仅含夹具生成帧；启动器剥离了含 API_KEY/TOKEN/SECRET/CREDENTIAL 的环境变量；全 evidence 410 文件三层凭证模式扫描 0 命中（checks/evidence-credential-scan.json）。
- **FACT**：逐段耗时（prompt 发出为 0 ms）：首 wire chunk/frame 14 ms；首个 agent 事件 19 ms；A 卡参数首个增长 3,664 ms；**参数到 512000 为 6,054 ms**；首个 tool_execution_start 6,088 ms；图片首次持有 7,302 ms；**agent_settled 13,687 ms**。
- **FACT**：事件计数 agent_start 1、turn_start 2、message_start/end 7/7、message_update 518、tool_execution_start/update/end 3/9/3、agent_end 1、agent_settled 1；consumer 异常 0；settled 后 tool/message 迟到事件 0；hasRunBarrier=false、runUnknown=false。
- **FACT**：三卡 c1-r2-1-A/B/C：A 参数 512,051 字符、B/C 37；每卡图片 1；每卡 output 114 字符，且与同一 toolCallId 的真实 tool_execution_end 全部 text 块拼接严格相等；每卡只有自己的 FINAL，无别的卡 FINAL、无 partial；最终助手文本 C1 final large 到达。
- **FACT**：前一次 STRICT 判据失败被保留（evidence/host-large-firstrun/：本轮模板编译错误 firstWireFrame 未定义，属我脚本缺陷，非产品红例）；修复后 host-large-secondrun 全绿。
- **UNKNOWN**：设备主包在各层（stdout/UTF-8/JSONL、会话传递、归并、渲染）是否停止消费仍无同包设备帧；归因者 DS6/leader。

## 4. 页面布局/语义（宿主 widget 层，FACT；非设备页）

证据：evidence/host-layout-fourthrun/（LAYOUT-RESULT.json、CHECKS.json、SUMMARY.json、layout.stdout/stderr、wire-frames.replayed.redacted.jsonl）。

- **FACT**：把上述 555 帧真实 wire 逐帧重放进真实 ChatReducer，得到 3 张工具卡（A 参数 512,051、各卡 1 图），再用产品 PiToolCallCard/PiImageStrip 组件按 ChatPage._render 的相同组合方式渲染。
- **FACT**：800×1280 表面首次布局 715.177 ms（含首帧图片解码/预热），1600×1000 表面 104.795 ms；两表面均无 pump 异常、无卡片重叠、3 个工具卡控件 + 3 个图片条、语义节点 18。
- **FACT｜观察**：工具卡的语义 label 内嵌完整 args（含 512K blob），单条语义文本极长。**INFERENCE**：设备无障碍/语义树可能因此有额外内存/耗时风险，但本宿主未测设备侧影响；不据此改产品，交 leader/DS5 决定是否立红例。
- **UNKNOWN**：真实 ChatPage 整页（含 Composer、顶栏、滚动、Ticker）在设备分辨率下的布局与可见性，本测试只覆盖 reducer→产品卡片组合，不是设备页面证据。

## 5. 取消/断流/停止重启/后台恢复（宿主，FACT）

证据：evidence/host-lifecycle-fifthrun/（LIFECYCLE-RESULT.json、CHECKS.json、SUMMARY.json、SERVER-METADATA.json、wire-raw/*.wire.jsonl 与 redacted、fixture-original/、pipeline.stdout/stderr）。四次尝试的失败原样保留：host-lifecycle-firstrun|secondrun|thirdrun|fourthrun/（均为我脚本判据/断言缺陷，不是产品红例；详见各目录 LIFECYCLE-RESULT.json 与 pipeline.stdout）。

| 场景 | FACT：宿主终态 |
|---|---|
| 服务端断流（fixture mode interrupt，响应被截断 65%） | 轮次在 4,187 ms settled；无 stop bar、无 running 卡、无“C1 final”；随后同会话 success 轮 3 张新卡（FINAL/图片/同一 toolCallId）通过；第一轮卡未被新帧修改。服务端 metadata 记录 deliberateDisconnect=true、responseEndsDone=false |
| 底部停止（真实 abortChatRun 入口；先等每卡 partial+图片出现再停） | abort 回复 success；三卡保留 partial-X-1 + C1 abort X、各 1 图、error=true、aborted=false；stop bar 消失、引擎仍 running；随后 success 轮新增 3 卡且旧卡逐字不变 |
| 显式停止引擎（large 进行中）→ 重启 | engine.stop() 后 isRunning=false、status=stopped、三张运行中卡保留且不被停止事件改写；重启后 PID 改变（示例 46580→12196）、engine_active 标记存在；按 ChatPage._refreshState 合同执行 get_entries+reducer.reset()+absorbMessage 后新 success 轮恰好 3 卡、无重复；构造旧代 stamp（generationId-1）的 tool 帧被 SessionManager 消费门拒绝（staleConsumed=null、reduce 未被调用） |
| 后台崩溃→前台恢复 | setAppForeground(false)+SIGKILL 后 pendingForegroundResume=true、未新增进程（starts=1）；setAppForeground(true) 自动恢复 starts=2、新 PID；页面按 _refreshState 重建后新 success 轮 3 卡，无旧代串卡/重复 |

**FACT｜归因边界**：在没有 ChatPage._refreshState 兜底时，裸 reducer 在“未 settle 的旧 run + 新 run”后会出现同 id 的 running+final 重复块（firstrun/fourthrun 原始观察保留）。产品页面在引擎状态变化时走 _refreshState（reset+get_entries 重建），本宿主按该合同复现后干净；**这不是已证实的产品缺陷**，但设备上该重建路径与真实会话文件的行为仍待 DS6 验证（UNKNOWN）。

## 6. 设备脚本准备（交 DS6；未上机，FACT/UNKNOWN）

- **FACT**：设备脚本基线为已封存 direct 版（37ae…），成员逐哈希相符且其自带 negatives 37/37 通过；未使用旧 R2 直接上机。
- **FACT**：新增 3 个案卷（add-only 补丁，未改任何既有脚本文件）：patches/DS3-device-lifecycle-additions.patch（git -c core.autocrlf=false apply --check → apply 通过；两份后像哈希相符；应用后 sealed negatives 仍 37/37）。文件为 tools/ds3r1/lifecycle_extra.py、tools/ds3r1/cli_lifecycle.py：
  - case-c 服务端断流：要求 fixtureRequestLog + deliberateDisconnect 行，禁止把“看起来停了”冒充终态；
  - case-d 后台/恢复：HOME→前台，要求后台前后卡片 hash 关联、无重复、新轮 tool id 与旧轮不相交；
  - case-e 旧代帧：引擎停止/重启后两轮 tool id 必须不相交、旧卡仍在、新卡只出现本轮 FINAL。
- **FACT**：这些案卷复用 sealed 的空会话门、续跑身份/安装身份/PNG 门、未知草稿保护、focus/空态/停止前置；没有 VM 业务发送或目测点击旁路。
- **UNKNOWN**：三个新案卷尚未在设备执行，其退出码/截图/status.json 必须由 DS6 用同一冻结 APK 实跑；本 worker 不把脚本自检当设备通过。

## 7. 失败保留、归因与未决（FACT/UNKNOWN）

- **FACT**：保留的宿主失败：large 第 1 次（我模板编译错）、layout 第 1/2/3 次（SemanticsNode 导入、redacted wire 非 JSONL、BuildContext 未挂载）、lifecycle 第 1–4 次（测试超时默认 30s、abort 断言过严、裸 reducer 重复块、恢复后旧卡比较错）。每次失败原始 stdout/stderr 与报告均在该目录，未删失败项、未改 expected 凑绿；最终成功轮为 host-large-secondrun、host-lifecycle-fifthrun、host-layout-fourthrun。
- **FACT**：EngineLog.redactLine 对含转义引号的 JSONL 行先转义引号还原再尝试 JSON 解析，无法保持字节形态；因此 redacted wire 不能作为回放输入。处置：证据中同时保留仅夹具数据的 raw wire（hash 已记）与 redacted 投影；本机重放使用 raw（夹具、无凭证，扫描 0 命中）。这是工具行为记录，不据此改产品。
- **UNKNOWN｜设备层**：手机/平板同一冻结 APK 的真实 large 终态帧/当前会话/可见页面、取消后三卡关联的设备截图、subagent 真实 status.json、引擎停止的 signal/writer-close/后代退出、旧代晚帧设备样本、后台/恢复的设备页面——均缺，交 DS6（设备唯一操作者）。
- **UNKNOWN｜subagent status.json**：FINAL16 资产不直接内含 pi-subagents（其在 npm/pipocket-extensions 六包树内）；本宿主未启用该扩展，故未取得真实 subagent run 的 status.json。DS6 若在真实 subagent 运行下执行生命周期场景，须按 runbook 单列该文件与父卡；若无 subagent run，须记录“不适用+原因”，不得代填。

## 8. 交 DS5（只基于 FINAL16 的窄增量）

- **FACT｜无产品补丁**：本轮未修改 app/lib/**、app/test/** 或任何 FINAL16 文件；SOURCE-STABILITY 显示 622/622 前后一致；共享 pipocket 仓库未触碰。
- **FACT｜无测试补丁进共享仓**：宿主测试模板/运行器、设备脚本 additions 都放在本交付目录，不写共享 App/测试树。
- **建议回归**：若 DS5 以后冻结新组合，用本交付 tools/host-pipeline/ 的 runner（改 APP/CLI path 与 asset hash 后）重跑 large + lifecycle + layout，并保持原有 analyze/logic/runtime 基线；本轮没有新红例，不要求产品改动。

## 9. 交付与清理

- 交付目录约 483 个文件、约 154.9 MB（含 raw/redacted wire 与失败历史）；SHA256.json 为非自包含清单（不含自身），写后双次读取稳定、482/482 文件哈希复算一致（checks/SEAL-VERIFICATION.json）。
- **FACT**：HOST TEMP 清理：一次性原生 Remove-Item 删除前已核验解析路径严格位于系统 TEMP 且等于自有根，结果 outcome=deleted、删除后复读 verifiedAfter=false；记录见 OPERATIONS.jsonl 的 host-temp-cleanup 行与 checks/cleanup.json；未换壳/改名/拆分/重试。
- **FACT｜复盘教训（建议 leader）**：① 宿主回放必须带“与页面重建合同一致”的边界，否则会把 reducer 假象当产品缺陷；② 脱敏工具若不能字节保真，回放证据必须另存 raw 并做凭证扫描；③ 设备脚本新增案卷必须 add-only 并保留 sealed 基线 37/37，不能改旧 expected。

**FACT｜本 worker 不自行批准交付**：以上为证据与建议，最终接收/设备关闭由 leader/DS6 决定。

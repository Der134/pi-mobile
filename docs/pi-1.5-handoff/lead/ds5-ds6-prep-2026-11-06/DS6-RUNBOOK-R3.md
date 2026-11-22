# DS6 执行手册 R3：C/D/E 两阶段断流、真实两请求合同、恢复与截图门

**FACT｜基线**：脚本基线 = 封存 37ae（`37aeed0d…`）+ 两个 R2 补丁（先 baseline-narrow，后
lifecycle-additions）+ 本交付 R3 工具补丁 `DS3-R3-request-contract.patch`（在 R2 后像上
check/apply；后像 `checks/post-image-r3.json`，treeSha256=`c46e7190…`，51 文件）。
交付测试工具以本交付 `tests/` 为准。**本 worker 未执行任何设备命令**；本手册不改变 DS6 的设备
唯一操作者身份。

## 0. 硬门（每次必须满足；失败即停，不降门）

1. 只用 leader/DS5 接受的同一冻结 debug APK；preflight/resume 新拉 base.apk 复核，APK 变更即
   BLOCKED。
2. 每次点击前重新 dump；禁系统 BACK；只走应用内导航；前台包名/截图尺寸断言不符即停。
3. 截图后必须**真正目视原图**，再以相同身份 `--resume --approve-visual <png sha256>`；脚本绑定
   APK/run/轮次/卡片状态，未审、旧图、暂停后换卡/换身份都不得继续。
4. 每个全新 case 用全新空会话 + 新 gateStateRoot/tag；同一 case 续跑才 `--resume`。
5. `/probe-state` 新 nonce 证明当前 faux model/provider、单 session、活动 leaf；localProbe 与
   modelSend 分开计数。
6. 逻辑轮身份 scenario-mode-rNN 持久；同轮重发仍被 `Device.send_blockers`/`StateStore` 拒绝；
   **同阶段“已发送但 phaseIndex 未推进”的恢复必须领养既有记录，不得重发**；不得清 sends/换
   run nonce 绕过。
7. 不得改载荷、缩 512000 或放大既有 timeout（largeTimeoutSeconds=240 保留）；设备 large
   185.17 s 失败如实保留。
8. **host 模拟 transport 一律标 SIMULATED**，不能当设备 PASS；不得把测试里的协议审批说成真实
   人工目视。将来若使用真实 Android 模拟器，须另列“Android 模拟器”并注明独占，不把全部一律
   称 SIMULATED 或冒充实体设备。

## 1. C 断流：两阶段分开采集（R3 修订）

### 1.1 case-c（early 阶段，永不可 PASS）

`python -B -m ds3r1.cli_lifecycle case-c --config <cfg> --tag <TAG-C-early>`

- 判据：stop 消失 + 连续稳定 dump；三张新卡有权威终态；无 FINAL/无 assistant final；三条唯一
  工具 id 属本轮；fixture 行 `deliberateDisconnect=true`、`responseEndsDone=false`、正
  responseBytes、64-hex sha、无正文；缺 label/图/anchor 只记 OPEN；错非空 arguments 直接拒绝。
- 结果：**必须是非通过**（phase `OPEN_EARLY_TRUNCATION`，exit 1）。原 tool_started /
  image_kept / cancel_recovery 三项保持 **OPEN**，不能由任何总 PASS 关闭。

### 1.2 case-c-tools（tool_started 阶段，唯一可 PASS 的断流子场景）

`python -B -m ds3r1.cli_lifecycle case-c-tools --config <cfg> --tag <TAG-C-tools>`

- 判据：三卡 label ABC、mode interrupt-tools、权威 success 终态、各自 FINAL、三卡均有图、无
  assistant final；每个 toolCallId 恰一卡且 name/arguments(label,mode)/toolResult 文本与图片
  精确绑定；稳定观测；K5 截图暂停=`C-tools-terminal`，审批后重核同一卡片状态；K7–K10 同会话
  success 轮独立身份、旧断流卡保留、id 不相交、K9 截图暂停。
- **R3 新增（真实两请求合同，必须同时成立）**：
  1. 服务端每 HTTP 请求一个递增 serial；工具请求与 follow-up 是**两次不同请求**，
     `followup.serial == tool_request.serial + 1`、index 紧邻。
  2. 工具行 `followup=false`、`responseEndsDone=true`；follow-up 行 `followup=true`、
     `deliberateDisconnect=true`、`responseEndsDone=false`、`responseTruncated=true`。
  3. follow-up 行 `toolIds` 必须精确等于本轮会话**真实三个 toolCallId**（唯一）且
     `at >= 工具行 at`。
  4. K3 在 `fixtureFollowupSeconds`（默认 120s；建议设备上保留 60–120s）内有界等待本轮
     follow-up **真正到达**；缺失即超时 BLOCKED，**不是通过**；不得在发送后立即要求两行。
- 缺 label/图/arguments/toolResults/元数据、同 serial、错轮/迟到旧行/反序/缺 follow-up、
  换卡、超时、单次偶合 → FAILED/BLOCKED，不能 PASS。
- 服务端：本交付 `fixtures/faux-server-r2.mjs`（原五模式响应字节与 FINAL16 原件 10/10 一致，
  只加派生元数据；不冒充真实供应商）。

## 2. D 后台/恢复

D5 在 HOME 紧邻之前重核精确前台包（不符→BLOCKED 零输入）；D6 回前台后连续稳定观测、旧三卡
hash/内容保留、无重复、同一会话 path+sha256 未变；D7 截图暂停（绑定卡片状态）；D8 审批后
重复核；D9 第二轮独立身份；D10 再截图暂停；D11 审批后连续稳定观测 + 严格判据 + 旧卡保留 +
新旧 toolId 不相交。等待超时/单快照/偶然符合都不得 PASS。

**R3 恢复边界**：若设备在“Device.send 已写 sends.json、round 记录/phase 未提交”处中断，恢复
进程必须用 persisted send 的会话身份通过 resume check，然后**领养**该轮（记录 gate=
`adopted-from-persisted-send`），不得重发；若在完整 send phase 返回后中断，则直接用已保存 round
继续（gate=`allowed`）。两者宿主已用构造边界验证，真实杀进程仍 UNKNOWN。

## 3. E 引擎身份与终态截图

- 停止：记录旧引擎 pid+startTime+argv+parent；点停止后要求页面文案 + **显式旧 PID 查询**：
  ps 行（即便已 reparent 到 PID1）或 `/proc/<pid>/stat` 仍活即 FAILED；ps 不可读 BLOCKED；
  不能仅凭“过滤后无 App 子进程”宣布停止。
- 启动：要求新身份（pid+startTime 与旧不同），App pid 不变。
- E5 第二轮独立身份、旧卡保留、id 不相交；E6 截图暂停；E7 审批后连续稳定观测 + 全身份比较
  （pid+startTime+argv0）+ 卡片状态与截图绑定一致；同 PID 但 startTime/argv 变化视为不同进程 → 拒绝。
- **范围收窄**：E 只证已完成轮重启隔离与进程身份；**设备旧代迟到帧保持 UNKNOWN**，宿主注入
  不能冒充。

## 4. 每个终态必须单列的产物（缺一不得 PASS）

1. 父端卡片：终止时原始尺寸截图+sha256、XML 语义树、三卡 label/partial/FINAL/图片可见性、
   同轮 toolCallId 对齐；截图必须已被操作者目视。
2. 真实 subagent status.json（仅当确有 pi-subagents 运行）；否则写“不适用+原因”，整体
   subagent 验收保持 OPEN。
3. 进程：App/引擎 pid、startTime、argv、退出码；停止前后完整 ps 与旧 PID 查询记录；不能只看
   runner exit。
4. 持久数据：session 路径+sha256+leaf/toolCallId；配置删除复读。
5. 服务端：**本轮两条请求行**（工具请求 + follow-up）各自的 serial/mode/followup/
   deliberateDisconnect/responseEndsDone/responseBytes/responseSha256；serial 必须相邻不同、
   follow-up toolIds 为本轮三真实 id；不得保存正文。
6. 时间：尤其 large 实际耗时；仍 185 s 级未完成则保留 STILL_RUNNING 与截图，不改超时通过。

## 5. 交接口径

- 原始宿主 wire 计数边界：此前宿主 large 证据为 555 条 JSON 记录 = 554 事件 + 1 RPC 响应；
  只说明本机链路收尾，不构成完整设备页面证据。
- **UNKNOWN**：设备 C/D/E 两阶段、early 阶段语义、设备 follow-up 真实时序、真实杀进程、旧代
  晚帧、subagent status.json、512K 语义 label、Android 模拟器 transport 仍缺证据；任何设备结果
  以 DS6 原始输出与退出码为准。
- **FACT**：本 worker 仅交付补丁级/宿主级验证，不自行批准设备 PASS。

**FACT｜清理**：同轮删除自己推入的 nonce 远端根（核 owner/canonical/全成员，禁通配前缀）、
停 server、撤自建 reverse（禁 remove-all）、删自建独立 debug 包/夹具；IME 改过必还原复读；
共享正式包不得卸载/清数据。host 测试的 D 任务根在本轮证据归档双读后按精确路径清理。

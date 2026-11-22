# DS6 执行手册：large / 取消 / 生命周期（基于 DS3-after-lead16 交付）

**FACT｜基线**：脚本基线为已封存 DS3 direct 版（归档 SHA256 37aeed0d5450afa9d41016414a1586eb6eee902303083c464e884253391356fd），本交付只加 3 个新案卷文件（add-only 补丁，已 apply-check/apply 通过，sealed negatives 仍 37/37）。本手册不改变 DS6 的设备唯一操作者身份；本 worker 不执行任何设备命令。

## 0. 硬门（每次都必须满足，失败即停，不降门）

1. 只使用 leader/DS5 接受的同一冻结 debug APK；先核 APK SHA256 与安装身份，APK 变更即 BLOCKED。
2. 当前采集门必须已由 DS6 修好：真实页面 dump 含导航/composer/工具卡节点；dump 只有外层节点时禁止继续（不得 VM 业务发送、不得目测坐标）。
3. 每次点击前重新 dump；禁止系统 BACK；只走应用内导航。
4. 截图后必须真正目视原图并用 SHA 批准（--resume --approve-visual）；模型无视觉能力时暂停并交原图，不用 OCR/像素比例冒充。
5. 每个全新 case 先建全新空会话 + 新 gateStateRoot/tag；同一 case 续跑才用 --resume。已有用户会话、未知草稿一律拒绝。
6. 发送前必须经本地 /probe-state 新 nonce 证明当前 App 的 faux model/provider、当前单 session 与活动 leaf；localProbe 与 modelSend 分开计数。
7. 不得改载荷/缩小 512000/放大 timeout 凑通过；largeTimeoutSeconds 默认 240 s，设备既有 185.17 s 失败必须如实保留。

## 1. 本地 faux 夹具（DS6 独占设备/端口/服务进程）

- 响应生成器：FINAL16 上级目录 C3-R4/final/device-fixture/faux-server.mjs，SHA256 3d37f4d97ee7c4ee38ea28100cf35b62d3ee4a5749d71059a640215b029de8fb（原文见 inputs）。
- probe 扩展：C3-R3/c1-device-fixture-slow/probe-c1-r2.ts，SHA256 1490f0368219bd5832b581a535c3eb4695f8094ec48c74e8b0bc65d0cbc4100；必须把其中唯一 127.0.0.1:18765 改成 DS6 本轮自己的回环端口。
- 原图：C3-R3/c1-device-fixture-slow/image.png，SHA256 3778b71d82055a2184cbe5618d5c2423ca4652e37092fdda3be0b9e968850c1f，4096x2048 RGBA，46259 B；必须逐字节回读。
- 触发词与语义：C1R2 success|error|abort|large|interrupt。large 的 A 工具参数含 512000 个 x 的 blob；A/B/C 三步分别 sleep 1.2/1.6/2.0 秒共 3 步；interrupt 响应被截到 65%（服务端 deliberateDisconnect=true，无 finish/DONE）。
- 传输纪律：沿用新 nonce 远端根 + adb push + 复制进新包 + 逐字节回读；不要用 Windows ADB stdin 承载二进制。
- 服务端日志：DS6 自己启动的 server 需写出 requests.jsonl（含 serial/mode/followup/body/response/deliberateDisconnect），config 的 fixtureRequestLog 指向它；case-c 没有它会直接 BLOCKED。

## 2. 配置（复制 device-config.sample.json，全部绝对路径）

在 sealed 样例基础上新增/确认：
- promptInterrupt = C1R2 interrupt
- disconnectSettleSeconds = 120（截断轮终态等待）
- backgroundSettleSeconds = 5（HOME 后等待）
- resumeUiSeconds = 60（回前台后等页面重建）
- fixtureRequestLog = DS6 本轮服务端 requests.jsonl 绝对路径（case-c 必需）
- largeTimeoutSeconds 保持 240（不得因历史 185.17 s 失败而调大）
- apkSha256 = DS5 冻结 APK 的实际值（DS6 拉回 base.apk 后计算，禁止猜）

## 3. 执行顺序与命令（tools 目录下；命令示例不含真实设备值）

先跑 sealed 既有用例（回归基线，已在宿主 37/37，不代表设备）：
- python -B -m ds3r1.cli case-a --config <cfg> --tag <TAG-A>
- python -B -m ds3r1.cli case-b --config <cfg> --tag <TAG-B> --variant direct
- python -B -m ds3r1.cli case-b --config <cfg> --tag <TAG-B2> --variant bottom

再跑本交付新增案卷（同样 fresh 空会话门）：
- python -B -m ds3r1.cli_lifecycle case-c --config <cfg> --tag <TAG-C>
- python -B -m ds3r1.cli_lifecycle case-d --config <cfg> --tag <TAG-D>
- python -B -m ds3r1.cli_lifecycle case-e --config <cfg> --tag <TAG-E>

每案退出码：0 PASS、1 FAILED、2 USAGE、3 PAUSED_FOR_VISUAL_REVIEW、4 BLOCKED。截图暂停后：先实际看图，再以相同身份 --resume --approve-visual <png sha256> 继续。

## 4. 每个终态必须单列的产物（缺一即不得写 PASS）

1. 父端卡片：终止时 screenshot（原始尺寸，实际设备像素）+ XML 语义树；三卡各自 label/partial/FINAL/图片可见性；同一轮 toolCallId 可从 session 绑定与卡 label 对上。
2. 真实 subagent status.json（仅当该轮确有 pi-subagents 运行）：路径模式 <cache>/pi-subagents-uid-<uid>/async-subagent-runs/<runId>/status.json，记录 state 原文、subagent-log、父端 subagent 卡；若本轮无 subagent 运行，写“不适用 + 原因”，不得代填。
3. 进程：App/pi/引擎 PID、启动时间、退出码；显式停止需记录停止前/后进程快照与 engine 日志 tail；不能只看 runner exit。
4. 持久数据：session 文件路径 + SHA256 + 当前 leaf/toolCallId；夹具/engine_active 标记；本轮新增配置与删除复读。
5. 服务端：对应 serial 的请求行 + mode + followup + deliberateDisconnect（case-c 必需）与响应字节/hash；请求/响应原帧如需留存，按项目脱敏规则（sk-/Bearer/JSON 凭证字段三层）处理。
6. 时间：实际耗时（尤其 large）必须记录；若仍 185 s 级未完成，保留 STILL_RUNNING 与截图，不改成超时通过。

## 5. 各案期望（用于判 FAIL，不用于放宽）

- case-c 断流：stop bar 消失、无 running 卡、无 C1 final、无任何卡 FINAL、三种卡 mode=interrupt；fixture 行 deliberateDisconnect=true；后续同会话 success 轮 3 卡通过且第一轮卡不被修改。
- case-d 后台/恢复：HOME 后前台包名不是本包；回前台后 pre-background 三卡 hash 仍存在且无重复；新 success 轮 3 新卡、旧卡仍在、新旧工具 id 不相交。
- case-e 旧代帧：引擎页停止→启动 UI 文案复读；round1/round2 tool id 不相交、旧卡仍在、round2 只出现自己 FINAL；不得出现旧代串卡/重复累计。
- large（case-a / case-b 的 large 阶段）：三卡各自 FINAL（A/B/C）+ 各图 + 同一会话 toolCallId；late/串卡/截断一律不计通过。

## 6. 清理（同一轮）

删除自己推入的 nonce 远端根（核 owner/canonical/全成员，禁通配前缀）、停 server、撤自己创建的 reverse（禁 remove-all）、删除自己的新 debug 包/夹具；IME 若改过必须还原并复读；复读用户可见配置空态。共享手机/平板正式包不得卸载/清数据。

**UNKNOWN**：case-c/d/e 由本 worker 静态/补丁级验证，尚无设备退出码与截图；任何设备结果以 DS6 原始输出为准。

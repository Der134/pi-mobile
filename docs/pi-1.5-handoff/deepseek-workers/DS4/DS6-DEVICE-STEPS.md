# DS6 逐包设备步骤与断言（DS4 交，仅 DS6 执行）

> 来源：DS4 在固定 pi 1.5.0 资产（W3 pi.tgz）与固定 npm 树（C3 fixed-npm.tgz）上的真实 RPC 结果；DS4 零设备操作。
> 设备层对本报告全部为 **UNKNOWN**：必须由 DS6 在同一最终候选包上重测。不得把 DS4 的主机帧当作设备 PASS。
> 纪律：AGENTS §5.3 —— 每阶段断言前台包名与截图实际尺寸；每次点击前重新 dump；禁系统 BACK；开关先枚举再拨并复读；
> 测试写入的用户可见配置同轮删除并复读空态；正式包不卸载不覆盖（除 DS5/leader 已批恢复方案）。

## 0. 共用前置（每台设备第一件事）

1. `adb -s <serial> shell dumpsys window | Select-String mCurrentFocus` —— **必须含** `com.pipocket.pipoc`；否则零输入退出。
2. 截图并记录**实际像素**（`adb exec-out screencap -p` → PNG 尺寸），方向以截图为准。
3. 独立 debug 包归属确认（包名/签名/版本），已有未知归属 debug 包不得覆盖。
4. 记录 IME 原值；测试后同轮恢复并复读。

## 1. pi-web-access 0.46.0

主机已知（DS4，FACT）：
- tool 结果真实：fetch_content 正文/标题/行数可见；web_search 受控样本 1 来源；source_check 1 源/≥1 段 + status unclear/0.30（**不得**写成“主张已证实”）。
- `web-activity` widget 在 RPC **从未发出**（TUI 快捷键门控）⇒ 设备上**不应期待**该组件出现；若出现内容才记 PASS。
- `/websearch`：notify "Opening web search curator..."，App 有 Android 降级提示（local_commands.dart:131-141）；浏览器打开通道在 Android 缺失。

设备步骤：
1. 前台断言 → 新建空会话 → 发送 `/curator off`。断言：命令回显为本地命令（不进模型）；无红屏。
2. 发送一条不含工具的真实 prompt（faux/本地不可用，**只允许**用 DS6 已批的隔离假引擎；若只有正式包，本步记录 UNKNOWN 不触发真实计费）。
3. 走 App 工具卡入口启动 `fetch_content`（需模型发起；用隔离假引擎脚本）。断言：工具卡出现、正文/URL 可见、无截断错误。
4. 发送 `/websearch`。断言：① 出现 Android 降级提示（含“curator 浏览器页面”“App 尚未提供自动打开入口”“可能触发模型回复”）；② 命令仍转发（引擎日志有命令记录）；③ 无系统浏览器拉起（Android 无通道）。
5. 断言设置页/引擎页“终端组件限制”文案存在（engine_page 扩展卡）；记录截图。
6. 读回：无新增用户可见配置残留（`/curator off` 只改隔离 web-search.json workflow=none，不写用户 mcp/auth）。

判据：工具卡真实结果 + 提示原文 + 前台/尺寸断言；缺一即 UNKNOWN/FAIL。

## 2. rpiv-ask-user-question 2.15.0

主机已知（DS4，FACT）：select 往返、multiSelect 退化 input、cancelled 三条链路通过；confirm/editor 不由本包 RPC 产生。

设备步骤：
1. 假模型发起 1 题 2 选项的 `ask_user_question`（隔离假引擎脚本）。断言：弹层标题/选项逐字与主机帧一致；点选后工具卡显示答案；无红屏。
2. 触发 multiSelect 题。断言：输入弹层出现（placeholder 提示编号）；输入 `1,3` 后工具卡含两项；非法输入（如 `9`）行为记录。
3. 触发同一题的取消（弹层取消按钮/遮罩）。断言：工具结果 declined/cancelled，**不**卡住下一轮。
4. 并发：连续两次题（上一步未答完不得发送下一次 prompt —— 遵守 COMMON#12 的“上一步自然结束”）。
5. 记录弹层在手机窄屏/平板宽屏的截图；记录键盘遮挡（IME）状态。

## 3. rpiv-todo 2.15.0

主机已知（DS4，FACT）：create/list/update/delete + /todos 全通；overlay 只发**清除帧**（无内容）。

设备步骤：
1. 假模型 create 一条 todo（subject 带 `probe-ds4-` 前缀）。断言：工具卡可见；任务出现在工具卡（若 App 有派生面板，记录实际来源）。
2. `/todos` 命令。断言：出现通知文本（No todos yet 或任务数），命令不触发模型。
3. update → completed，delete。断言：工具卡结果文本；**不得**期待编辑区 overlay 出现；若出现内容才记 PASS。
4. 收尾：删除全部 probe todo，复读 /todos 空态。

## 4. pi-lens 4.4.8

主机已知（DS4，FACT）：13 工具 + 9 命令注册；本主机未重跑逐工具（DS2/DS6）。
设备步骤（DS2 批准的 Android 工具子集为准；未批准的工具逐项记 UNKNOWN）：
1. 记录启动后 `pi-lens-lsp` 状态文本是否出现在扩展卡（ANSI 被清理，不出现 \u001b 字面）。
2. 若 DS2 判定 ast-grep 原生不可用：断言 App 扩展卡“终端组件限制”文案 + 工具失败返回的明确错误文本（不得静默）。
3. 每个工具单独一条记录：工具名 / 是否注册 / 调用结果 / 错误原文；禁止用“已加载”代填。

## 5. pi-powerline-footer 0.22.0（C4 RPC 后像）

主机已知（DS4，FACT，真实 pi 1.5.0）：
- `/queue`/`/stash-history` 各产生真实选择弹层；editorText 写入输入框；queue 状态 sent。
- `powerline-status` 含 model/context/cost/cwd/git 四行；`powerline-queue-preview` 含真实活动队列。
- 禁用后 `/queue` 不再发非空 widget；widgets=false 时 0 非空 widget；切会话/重启无旧会话条目；偏好（welcome/workingVibes）保留。
- footer/header/editor/custom **不产生任何帧**。

设备步骤：
1. 断言已装包内 powerline index 为后像：`run-as` 读 `files/pi-apk/...` 或引擎资产解包后算 SHA = `006a9b6da807aac71443d00f8a7ba08b281fbc9363374301f8afe5883c7e8f51`（若资产已由 DS5 重打，记录资产版本与包内文件 SHA）。
2. 打开扩展/引擎页，断言 `powerline-status` 行的 model/context/cost/cwd/git 与 get_state 实际值一致（逐字段截图 + 读回）。
3. 发送 `/queue`（先造一条队列：需真实模型回合后的排队文本，或 DS6 已批隔离方案）。断言：弹层出现、选项文本与主机一致；选 Edit in prompt → 输入框出现原文；取消 → 队列仍 queued。
4. `/stash-history` → Insert → 输入框出现 stash 原文。
5. `/powerline` 禁用后再 `/queue`。断言：无新的非空组件帧/组件行（设备上以扩展卡文本为准）；再启用。
6. 切换会话 + 杀进程重启。断言：旧会话队列条目不出现在新会话/重启后组件行；扩展卡无残留。
7. 记录 footer/header/editor 在设备上**不出现**（不得从 clear 帧推断）；截图三张（正常/禁用/重启）。

## 6. pi-subagents 0.84.0

主机已知（DS4，FACT）：4 工具 + 19 命令注册；委派矩阵归 C3/DS6。
设备步骤：
1. 前台委派一次（C3 已批脚本/假模型），断言工具卡与状态；记录 status.json 实际路径与内容（run-as）。
2. 后台 run：断言 App 异步运行视图来源是**文件系统 run 目录**（async_runs.dart），不是 `PI_SUBAGENT_ASYNC_JSON:` 帧（App 无该前缀解析）。
3. 停止/取消 + 僵尸清理；断言终态与工具卡一致。
4. 收尾：删除 probe run 目录与假配置，复读空态。

## 7. 配置两行（44 路径消费者）设备复测

1. 供应商表单：OpenAI 更新 → 假 key + 回环 Base URL → 保存 → **重开页面读回**；再清空 URL → 保存 → 读回 `files/pihome/models.json`。
   断言：无红屏（`_dependents.isEmpty` 不得出现）；磁盘 JSON 保留 seed 的 provider/model/modelOverrides/compat 结构；Base URL 变化逐字节可核。
2. 模型选择器：搜索自定义模型 → 选择。断言：无红屏；`settings.json` 的 defaultProvider/defaultModel 实际写回（run-as 读回）；列表显示 override name。
3. 44 行其它字段：**不**要求 GUI 逐字段控件（无此契约）；本步只证明容器 2/3/4 的间接消费与两条保存/读取链路。

## 8. 跨包回归

- 六包同时启用一次启动：无崩溃、无黄字未处理异常（logcat 过滤 `flutter`/extension 错误）。
- 引擎页扩展卡：状态/组件按 key 隔离显示，ANSI 已清理。
- 记录手机和平板各自的截图集与读回文件；两者任一缺失即该包设备层 UNKNOWN。

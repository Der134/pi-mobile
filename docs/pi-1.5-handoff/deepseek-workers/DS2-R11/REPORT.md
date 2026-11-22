# DS2-R11 工作汇报（2026-11-09）

> 汇报对象：leader。上一轮：[DS2-R10](../DS2-R10/REPORT.md)。本轮细节与证据索引：[README.md](README.md)。
> 设备 = 实体平板 `02888C1205441540`；被测包 = R10 已装测试包（base.apk `73c4d6bd…`）。本轮无代码改动、无新 APK。

## 1. 结论摘要

1. **FACT**：六扩展在同一 R10 安装包内**全部登记并加载成功**，pi 注册表可逐包归属：
   pi-lens 4.4.8（13 工具/13 命令）、powerline-footer 0.22.0（0 工具/9 命令）、subagents 0.84.0（4/27）、
   web-access 0.46.0（5/4）、rpiv-ask-user-question 2.15.0（1/0）、rpiv-todo 2.15.0（1/1）。
   合计 all_tools 34、commands 56、active_tools 28（探针 `pi.getCommands/getAllTools/getActiveTools` 落盘）。
2. **FACT**：命令级运行证据已拿到 4 条——`/todos`（"No todos yet…"）、`/lens-health`（真实运行时健康数据）、
   `/powerline-perf`（提示设置 env）、`/subagents-doctor`（subagent-slash 状态帧）；powerline 另有 6 个 widget 帧与内容。
3. **FACT**：全程零模型调用（App 未配置模型、provider unknown），所有命令均本地执行，无计费风险。
4. **FACT**：测试配置已收尾删除并复读空态（探针扩展/engine_args/probe 日志/settings packages）。
5. **UNKNOWN**：web-access 主功能调用、ask-user-question 工具调用（需模型回合）、UI 降级可见性、手机侧证据。

## 2. 证据链（FACT）

- 探针扩展 `probe-six.ts` 在 `session_start` 记录 4 类数据，逐包 sourceInfo = `npm:<pkg>@<ver>`；
  原始日志 `evidence/tablet/r11-probe-six.log`（76 KB，4 个会话批次）。
- 发送命令经 App 输入框（EditText 实际内容已复读确认后提交），输出以 `[ext-ui notify/setStatus/setWidget]` 帧
  落在引擎日志（`r11-engine-full.log`）：
  - `19:00:19/19:01:56` /todos → "No todos yet. Ask the agent to add some!"
  - `19:02:17` /lens-health → "🩺 PI-LENS HEALTH … RSS 161MB · p99 25.3ms …"（真实运行时值）
  - `19:04:56` /subagents-doctor → `subagent-slash running...` 状态帧
  - `19:05:36` /powerline-perf → "Set POWERLINE_DEBUG_PERF=1 and reload to enable editor profiling"
- 首轮对照（FACT）：仅拉起引擎、未打开会话时探针不落盘（`six-load-185510`，probeBytes=102 实为 cat 错误串）；
  打开聊天页/新会话后 `session_start` 才触发 —— 说明"加载"与"会话级面"是两件事。

## 3. 六包状态表（FACT）

| 包 | 版本 | 加载 | 工具 | 命令 | 运行证据 | UI 落点 |
|---|---|---|---|---|---|---|
| pi-lens | 4.4.8 | ✅ sourceInfo | 13 | 13 | /lens-health 实测；前轮矩阵 21 tool_result | 仅 pi-lens-lsp 状态（App 兼容清单） |
| powerline-footer | 0.22.0 | ✅ | 0 | 9 | /powerline-perf + 6 widget 帧 | RPC 不渲染组件（固定清单） |
| subagents | 0.84.0 | ✅ | 4 | 27 | /subagents-doctor 状态帧 + async widget | 异步视图（App 说明） |
| web-access | 0.46.0 | ✅ | 5 | 4 | **UNKNOWN** | 工具卡（未实测） |
| rpiv-ask-user-question | 2.15.0 | ✅ | 1 | 0 | **UNKNOWN**（需模型回合） | 对话框（未实测） |
| rpiv-todo | 2.15.0 | ✅ | 1 | 1 | /todos notify | 工具卡（overlay 只发清除帧） |

## 4. 边界与安全（FACT）

- 未使用 auth.json/付费模型（文件为空、App 显示"未配置模型"）；`/google-account` 等未识别输入只得到
  `Unknown provider: unknown` 失败回执，无网络模型调用。
- 未改共享仓库文档、未动 R10 交付/正式包/用户数据；测试物全部 probe- 前缀。
- 收尾复读：无引擎进程、无前台服务；settings 无 packages 键；探针文件已删。

## 5. UNKNOWN 与下一步

1. web-access：用受控本地 HTTP 端点测 `fetch_content`（避免外网与凭证依赖），断言返回内容与工具卡展示。
2. ask-user-question：注册 faux provider 后发一轮 prompt 触发 `ask_user_question`，用 UI 自动应答 3 类问题（select/input/custom）。
3. 六包在手机与正式 release 包上的同等证据链。
4. （历史）原始两次"清理超时"根因复现。

## 6. 建议

本轮把"六扩展"从目录存在推进到**加载+工具/命令面+4 条运行证据**，可以合并进交接材料；
剩余两包的主功能调用需要模型/provider 或受控网络端点，建议单开一轮，不要在无模型环境下勉强下结论。

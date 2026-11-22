# 团队协作阶段 2：移动端口径固化（2026-10-11，**无版本变更**；v1.2.38 / assetVersion 9）

> 目标（D26 阶段 2）：让「用 scout 看看…」这类**普通说法**在 Android 上默认走**前台委派**，并给成本设边界——
> 不依赖用户每次交代 `async:false`，也不改 APK。
> 结论（FACT）：**已达成**。方案 = **工作区项目作用域文件**（`.pi/agents/*.md` + `AGENTS.md` + `.pi/settings.json`）。

## 1. 为什么只能走「项目作用域」（FACT）

| 机制 | 落点 | 设备可写？ |
|---|---|---|
| `subagent` 工具入参 `async:false` | 调用方（模型） | ✅（但依赖模型自觉） |
| agent **frontmatter** `async: true/false` → `defaultAsync`（`agents.js:1961-1967`） | **agent 文件**（用户/项目目录） | ✅ 项目目录 = `<workspace>/.pi/agents/`（`agents.js:2172`，优先级 1 覆盖 builtin） |
| `subagents.agentOverrides.<name>` | **Pi 设置文件**（用户/项目） | ✅ 项目 `.pi/settings.json`；但**解析器不接受 `async`**（`agents.js:760-889` 字段清单里没有）⇒ 只能设 model/thinking/tools/… |
| 扩展 config（`asyncByDefault` / `toolActivation` / spawn caps） | `<agentDir>/extensions/subagent/config.json` | ❌ **App 私有目录**（release 下 adb 不可写） |
| 项目指令（`AGENTS.md`） | 工作区根 | ✅ pi 会加载（`resource-loader.js:116` 读 `AGENTS.md`/`CLAUDE.md`） |

## 2. 交付物（已推到平板工作区 `/storage/emulated/0/pi agent/default`）

| 文件 | 内容 | 作用 |
|---|---|---|
| `.pi/agents/{scout,reviewer,oracle,worker,researcher,evidence-auditor}.md` | builtin 原文 + frontmatter `async: false` | **前台委派成为这些 agent 的默认**（不再依赖提示词） |
| `AGENTS.md` | 移动端委派口径（硬约束 + 纪律 + **激活步骤** + 成本护栏） | 让「用 X 看看」默认触发委派；给模型明确边界 |
| `.pi/settings.json` | `subagents.agentOverrides.{scout,researcher,reviewer}.thinking=false` + `subagents.modelScope.agents.<name>.allow=["inherit"]` | 成本上限：子代理不额外开思考、模型只允许继承父会话（禁止被升级到更贵模型） |

生成脚本（可复现）：`tools/gen_project_files.mjs <builtin agents 目录> <输出目录>`；本地副本在 `project-files/`。

### 2.1 `AGENTS.md` 的三条硬内容（本轮实测换来的）

1. **只能前台**：Android 沙盒无 `node` 可执行（`spawn node EACCES`）⇒ 后台/异步必败；`subagent` 必须 `async:false`（或依赖已设好的 frontmatter 默认）。
2. **激活步骤**：新会话里 pi-subagents 可能只暴露**装载器**（缓存友好设计），此时工具列表没有 `subagent`
   ⇒ 用户点名 agent 时**先调装载器**、再调 `subagent`。
   ⚠️ 反例（真实发生）：跳过激活、自己用 bash/read 做完侦察 ⇒ **单轮 377.5k tok / $0.06 / 31 步**，且一次委派都没有。
3. **成本护栏**：模型自调的侦察类工具（bash/read/grep/find）**≤2 次**；需要更多就交给子代理；单轮 token 超 ~40k 要停下来请示。

## 3. 验收（FACT，平板）

| # | 判据 | 结果 |
|---|---|---|
| 1 | 项目文件就位 | ✅ `.pi/agents` 6 个文件（`scout.md` frontmatter 末行 `async: false`）+ `AGENTS.md`（3011 B）+ `.pi/settings.json` |
| 2 | 引擎加载项目设置**无报错** | ✅ 首次发现并修掉我引入的形状错误（`modelScope.agents.<name>` 必须是对象，`model-scope.js:130-137,158-163`）；修正后重启引擎，**新时间段无 stderr 报错**（零成本核验） |
| 3 | **普通说法即委派**（核心） | ✅ 提示词 `Use the scout agent to recon ./fx2 in read only mode. Report each file MARKER string. Under 80 words.`（**完全没提 async**）⇒ 模型原文「I'll activate the subagent tool and launch a read-only scout.」，工具卡 **`subagent 执行成功`** |
| 4 | 结果正确 | ✅ `one.txt → FX2-MARKER-ONE-1122`、`two.txt → FX2-MARKER-TWO-3344`（子代理读到的原文） |
| 5 | **成本受控** | ✅ `$0.01 · 1 轮 · 3 步 · 13.7k tok · 缓存 69.7%`；且模型自调侦察工具仅 **1 次**（先 `ls/find` 列目录，随后委派）——对比未经固化的失败轮 `$0.06 / 377.5k tok / 31 步` |
| 6 | 设备还原 | ✅ 探针会话全部删除、`fx2/` 夹具删除、工作区只剩用户文件 + 本轮交付文件、引擎保持 `运行中` |

截图：`shots/40_stage2_result.png`（工具卡入参/成功位/`Run fan-out: 1/64 used`/成本条）；
日志：`verify.txt`、`settings_check.txt`、`diag_s2.txt`（错误现场）、`diag_s2b.txt`（修正后无报错）。

## 4. 边界与残余（UNKNOWN）

- **全局 spawn/fan-out 上限改不了**：`maxSubagentSpawnsPerSession`/`PerRun`、`globalConcurrencyLimit`、`asyncByDefault`、`toolActivation`
  都在**私有扩展 config** 里 ⇒ 设备侧目前只能靠：① 项目指令（每轮 ≤1 个子代理）② `thinking=false` ③ `modelScope` 继承限制
  ④ 工具卡里可见的 `Run fan-out: n/64`（默认上限 64）。
  若要在移动端硬性收紧到 1~2，需要 App 提供「写入扩展 config」的能力或把默认值做进资产（下一轮/后续候选）。
- **`toolActivation` 同理**：无法设成 `eager`（让 `subagent` 常驻）⇒ 依赖 `AGENTS.md` 的激活步骤；模型若不遵守仍会退化（本轮已用成本护栏兜底）。
- **模型依从性**：本轮 1 次验证为顺；不同模型/长上下文下的稳定性未做多样本（UNKNOWN；判据 = 重复 3 次普通说法均出现 `subagent` 卡）。
- **手机侧**：项目文件尚未推到手机（设备未接入）；口径文件与设备无关，补装 v1.2.38 后按同一脚本推送即可。

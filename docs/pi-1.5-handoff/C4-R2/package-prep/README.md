# C4-R2 离线设备夹具

**FACT**：当前 tar 为 `probe-C4-powerline-debug.tar`，SHA256 `915464d898a0e0f1129978c8debcd973e0db2e7cd065d3e5c7dc88978f3197af`。它只包含 R1 最终包的 34 个运行时 `.ts`/package.json 文件、三个假配置与一份校验文本，共 38 个普通相对路径成员；构建后已逐成员读回核对，见 `BUILD.json`、`PAYLOAD-SHA256.json`。R1 zip 全部 40 个成员的 SHA（含未进入 tar 的文档/样例）在 `R1-PACKAGE-SHA256.json`。

**FACT**：R1 原 zip SHA 为 `dae9e07cd97c7ae37b74c6fd84f416aa1d6d8be2fc5ba1b3b2bc1fc3261c5ead`，tar 内 index.ts 仍为 `006a9b6da807aac71443d00f8a7ba08b281fbc9363374301f8afe5883c7e8f51`；本轮没有改包源码、R1 冻结输出或共享产品。没有新建或访问任何 TEMP，也没有操作设备。

| 绑定项 | 值 |
|---|---|
| FACT：debug 包 | `com.pipocket.pipoc.debug` |
| FACT：agent | `/data/user/0/com.pipocket.pipoc.debug/files/pihome` |
| FACT：cwd | `/data/user/0/com.pipocket.pipoc.debug/files` |
| FACT：扩展入口 | `/data/user/0/com.pipocket.pipoc.debug/files/pihome/npm/node_modules/pi-powerline-footer/index.ts` |
| FACT：tar 展开根 | 上述 `files/`；tar 自带 `pihome/` 前缀 |
| FACT：三个假配置 | `pihome/settings.json`、`pihome/powerline-footer/inbox.jsonl`、`pihome/powerline-footer/stash-history.json` |
| FACT：校验文本 | `files/probe-C4-SHA256SUMS`，相对 `files/` 校验 37 个载荷文件 |

**FACT**：settings 保留 R1 生成器结构：`packages=[]`、唯一绝对 extensions 入口、welcome=false、probeC4Sentinel。R2 另外明确设置顶层 `workingVibe="off"`；这是 working-vibes.ts:224 的实际关闭字段，不能用 `powerline.workingVibes.enabled=false` 代替它。队列是一个 global/queued 条目 `probe-C4-queue`，内容为 `probe-C4-queued-text`；stash 有一条 `probe-C4-stashed-text`。时间戳和路径输入固定在 `FIXTURE-INPUT.json`。

**FACT**：归档不含 auth.json、models.json、mcp.json 或 engine_args.json，不含真实凭证、模型供应商、网络服务或新依赖。它依赖 debug App 已有的 pi 1.5.0/Node 和实际扩展加载器，不是独立 Node 程序。`@earendil-works/pi-coding-agent`、`pi-tui` 由引擎解析，pi-ai 为 type-only import；普通 Node 的 node_modules TS stripping 不能替代实际 pi 加载。完整边界见 `boundary-review.md`。

## 设备执行次序

1. 仅由 root 在已授权的平板独立 debug 空环境部署。先确认 debug 安装/前台包名与截图尺寸；每个点击前重新 dump，禁系统 BACK。本子任务不提供另一套安装重试工具，不执行 ADB。
2. 用 root 已有的归档部署入口把 tar 在上述 `files/` 展开；不要直接覆盖已有用户 agent。按 `probe-C4-SHA256SUMS` 复读全部载荷文件，index SHA 必须与本页完整值相同。启动前复读三个假配置。
3. 由 App 的 EngineService 启动引擎，`--offline` 通过 debug 设置入口的 SettingsManager 管理并复读，不另起 Node/RPC 引擎。本 tar 不承担 App 引擎资产安装或启动参数持久化。复读实际 PI_CODING_AGENT_DIR/cwd、get_commands 中 queue/stash-history/powerline 的 sourceInfo.path；仅文件路径存在不等于加载成功。
4. 保存真实启动帧、引擎页截图、`powerline-status` 和 `powerline-queue-preview`。模型/上下文值按实际 ctx/get_state 来源核对，不套用 R1 宿主数字；无模型、无 git 时允许依实际帧明确 unavailable，不据此认定扩展未注册。
5. 先取消：输入并发送命令 `/queue`，打开条目选择后在应用对话框中取消。保存回执和输入框，复读 inbox 条目仍 queued；没有 editorText。不要发送任何普通草稿。
6. 再检查关闭：发送 `/powerline` 关闭，应看到状态与 queue key clear；关闭状态下再次 `/queue` 并取消，必须没有重新出现非空 widget。再发送 `/powerline` 开启，原 active queue 重新发布。每阶段分别留截图和原始帧。
7. 队列编辑：`/queue` → `probe-C4-queue` → `Edit in prompt`，仅写草稿。断言输入框恰为 `probe-C4-queued-text`，inbox 变 sent，queue-preview 发该 key 的 clear。不要选 `Send to current session`/`Retry`，不要发送出现的草稿。
8. 清空该草稿，发送命令 `/stash-history` → `Stashed prompts` → 第一条 → `Insert`，断言输入框恰为 `probe-C4-stashed-text`。选择项含序号/说明，按本次 dump 实际标签定位；不发送草稿。先清空旧草稿可避免把 RPC getEditorText 当作 App 当前草稿的读取证据。
9. 用应用内导航离开/重进，输入新的未发送草稿，确认已消费的旧 editorText 不再覆盖；再用产品停止/重启入口观察 widget 清空与新代状态。此夹具条目 target=global，本来跨会话可见，不能以仍显示判错；current-session 分支必须另取实际 sessionId 才可构造。
10. 完成后由设备执行者恢复/删除本轮独立 debug 配置或卸载 debug 包，复读空态与前台基线。R1 被拒清理的宿主 TEMP 根不在本包范围，绝不触碰或另换工具删除。

**FACT**：queue 的 Edit 与 stash 的 Insert 路径不调用 shell。git 状态另行执行只读 `git symbolic-ref --short HEAD` / `git rev-parse --short HEAD` / `git status --porcelain`，并设置 GIT_OPTIONAL_LOCKS=0；Android PATH 缺 git 或 cwd 非仓库时实际帧可为 `git unavailable`。本轮不执行 `/bash-mode on`，不把普通聊天文本当 shell 命令。源码/SHELL/TMPDIR 与可选联网边界见 `boundary-review.md`。

**UNKNOWN**：本包准备没有证明实际 Android 加载、命令往返、页面、文件写回或清理成功；这些需要 root 当前设备原始日志、截图、逐项复读与最终哈希。不得把本 tar 的构建/闭包校验替代设备验收。

## 宿主重建

从工作区根运行 `python docs/pi-1.5-handoff/C4-R2/package-prep/build-fixture.py`。脚本只读 R1 zip/生成器，严格校验原 zip 和 index 的 SHA，并只写本目录。它复用绑定的 FIXTURE-INPUT.json，tar 成员时间统一为 0，可重建相同字节；无需 TEMP、npm 安装或设备。

**INFERENCE（复盘）**：实际关闭字段和静态配置中相似字段需要回源区分，依据是本轮 workingVibe 核对；若固定包更新或字段契约改变需重审。现有 AGENTS 回源与不夸大验证范围规则已覆盖，不新增规则。

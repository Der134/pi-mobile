# Android 包加载与命令边界复核

**FACT**：本轮只读固定 R1 最终 zip 的成员及根规则，没有操作设备、网络或任何 TEMP，没有改 R1 输出和产品。输入 zip SHA256 为 `dae9e07cd97c7ae37b74c6fd84f416aa1d6d8be2fc5ba1b3b2bc1fc3261c5ead`，其中 index.ts SHA256 为 `006a9b6da807aac71443d00f8a7ba08b281fbc9363374301f8afe5883c7e8f51`；根 AGENTS.md SHA256 为 `a7794bf502800038d392a126788e98cdf392e863f96f8fe13d74c3f7ea1c42f1`。以下行号均为该 zip 内 `pi-powerline-footer/` 成员的原行号。

**FACT**：该包的运行时外部模块只有 Node 内建 `node:fs`、`node:fs/promises`、`node:path`、`node:os`、`node:url`、`node:child_process`、`node:crypto`，以及 pi 引擎提供的 `@earendil-works/pi-coding-agent`、`@earendil-works/pi-tui`。`@earendil-works/pi-ai` 出现在 type-only imports 中，不是本包另需安装的运行时依赖。依据：全部 `.ts` import/动态 import 扫描；代表入口 `index.ts:1`、`:7`、`:8`、`queue/store.ts:1`、`context-usage.ts:1`、`bash-mode/editor.ts:2`。本包没有需要随 tar 部署的原生二进制或 shell 脚本。

**FACT**：这里的“自足”是完整包内 `.ts` 闭包加三个假配置，依赖 App 已有 pi 1.5.0 引擎及其扩展加载器；不能把 tar 当成独立 Node 程序执行，不能直接用 Node 的 node_modules 内 TS stripping 代替 pi 加载。包声明的扩展入口为 `package.json` 的 `./index.ts`；外部 `@earendil-works` 名称必须由实际引擎加载入口解析。本复核没有重新证明 Android 的实际加载成功。

| 验证入口 | 静态可核验行为 | Android 运行边界 |
|---|---|---|
| `/queue` 选择条目，再选 `Edit in prompt` | FACT：RPC 使用 `ctx.ui.select`，选项带序号并映射回原对象（`index.ts:1471`）；edit 只发 `setEditorText(item.text)`、把条目标 sent、更新 widget（`:1833`）。取消在 `:1820` 或 `:1867` 返回 | UNKNOWN：需要真实 App select 回执、草稿截图与 inbox.jsonl 复读。不要选 `Send to current session` 或 `Retry`，它们确实调用投递路径（`:1822`、`:1827`） |
| `/stash-history` → `Stashed prompts` → 条目 → `Insert` | FACT：命令先检查 hasUI 与 enabled（`:2744`），历史来自 agent 内 stash-history.json，选择后复用 setEditorText；没有创建新编辑器（`:2488`、`:2516`） | UNKNOWN：需要真实页面及输入框；草稿文本不得发送给模型。若 App 已有草稿，RPC getEditorText 不能作为读取该草稿的设备证据 |
| status / queue widget | FACT：仅 RPC、enabled 且 widgets 偏好开启时发布（`:1556`、`:1570`）；空队列发该 key 的 undefined 清除（`:1573`），关闭后再开 `/queue` 不应重发 widget；安装入口尊重 widgets 偏好（`:3200`） | UNKNOWN：需要实际扩展帧和引擎页截图；模型缺失时可显示 unavailable，未产生模型请求不等于已验证真实模型数值 |
| git 状态 | FACT：包直接 `spawn("git", args)`，传实际 ctx.cwd；只读环境加 `GIT_OPTIONAL_LOCKS=0`（`git-status.ts:121`、`:129`）。分支查询是 `git symbolic-ref --short HEAD`，再回退 `git rev-parse --short HEAD`（`:173`）；计数是 `git status --porcelain`（`:249`） | UNKNOWN：Android 是否有能从该 Node PATH 启动的 git，须实际命令/帧。默认 cwd `/data/user/0/com.pipocket.pipoc.debug/files` 也未必是仓库。命令失败/超时时返回 null（`:154`、`:158`、`:162`），最终 widget 在 branch=null 时显示 `git unavailable`（`index.ts:1561`），不可把零计数当仓库干净 |
| bash-mode / 终端快捷键 | FACT：只有 ensureShellSession 路径才构造 ManagedShellSession，shell 默认取 `process.env.SHELL || "/bin/sh"`（`index.ts:1313`）。运行类会先在 Node tmpdir 建目录，再 `spawn(shellPath, [], {cwd, detached:true})`（`bash-mode/shell-session.ts:94`、`:135`）。这与 queue/stash 的 select/edit 路径不同 | UNKNOWN：Android 的 SHELL/TMPDIR、可执行权限、shell 初始化及终端编辑器均需另证。不要执行 `/bash-mode on` 来验证本轮夹具，更不能在普通聊天输入框发送 shell 文本并据此称 bash-mode 可用 |

**FACT**：agent 配置位置由 `PI_CODING_AGENT_DIR` 决定，否则回退 HOME 下 `.pi/agent`；依据 `paths.ts:19`。设备执行必须复读实际引擎环境和命令 `sourceInfo.path`，与指定 `/data/user/0/com.pipocket.pipoc.debug/files/pihome/npm/node_modules/pi-powerline-footer/index.ts` 绑定；仅把文件放到这个路径不证明引擎真的使用它。queue 的 global 条目本来跨会话可见（`queue/store.ts:330`），不能以切换会话后仍可见判错。

**FACT**：`powerline.workingVibes.enabled=false` 不是独立 working-vibes 模块的主题开关。该模块读取顶层 `workingVibe`，字符串 `off` 归一为 null（`working-vibes.ts:220`）；在没有 theme 或 context 时直接返回，不进行装饰性生成（`:596`）。Fresh 假配置缺 workingVibe 同样得到 null；为了使意图可复读，R2 可显式设顶层 `workingVibe: "off"`，无需改固定包。本轮 queue/stash 指令不应触发模型回合。

**FACT**：包中还存在可选联网路径，例如非 USD 汇率刷新（`currency-rates.ts:76`、`:116`）及带 TYPESAFE_API_KEY 的 auto-follow-up。当前 RPC 状态发布直接使用原账本美元值，不调用货币换算；本轮仅选择/edit/insert、缺省主题关闭的假配置不能用于宣称包所有功能永不联网。不得输入普通模型请求、启用 vibe、切非 USD 货币或选择队列 Send/Retry 来完成本轮用例。

**UNKNOWN**：本复核没有设备、安装、模型调用或 shell/git 执行证据；尚缺真实包加载 stdout/stderr/命令表、widget 原始帧、App 截图、假配置写回/复读与最终清理。设备结果必须单独记录，不能用本文件静态闭包核验替代。

**FACT**：用于边界结论的关键成员 SHA256 如下，其余成员由父任务的逐文件清单绑定：

| zip 成员 | SHA256 |
|---|---|
| paths.ts | `ffd51cc9e397b71d83094bbedd2f05dcca2fcca64d9f798c6c5bf7993b88ccc2` |
| git-status.ts | `6bdff27ad289edecccbf5a02a4fc7f78f0e9b4ad122fed6346b3c378a5dd2463` |
| bash-mode/shell-session.ts | `275d6ed6ffdd16612a8409f08eb7b0c60aebcaf726d1656f9c2beb3bf3bd6aa8` |
| working-vibes.ts | `2b0e6ae48e06148d722811fcdfecf62e2c1088ecb2d27b545eb7f23b21755013` |
| queue/store.ts | `3158adf750ccea95c1b324462471dafaf693f9cb6739a227023a8a232525ebd4` |
| currency-rates.ts | `61012c26dc5704ddc91672f51949328f4e1a482c3dfe96c2f8833e44198cacd2` |
| package.json | `5a07c1708b363f9023e764d5929b974cc0fba62e6fd59d3f3b8c16ad30f5f760` |

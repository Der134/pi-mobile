# 上游事实核查（pi 1.5.0 计划）— upstream-scout

- 核查对象：`docs/pi-1.5-upgrade-worker-plan-2026-11-04.md`（127 行，只读）
- 核查时间：2026-11-04 17:19–17:30 +08（Asia/Singapore）
- 模式：只读。未改 docs/、pipocket/、用户配置；未装/升级包；未构建；未跑设备；未发起模型调用。
- 网络来源仅官方公开：registry.npmjs.org、api.github.com / raw.githubusercontent.com / github.com、pi.dev。
- 证据原件（本目录，全部为抓取时的只读快照）：
  `npm-pi-coding-agent*.json`、`release-v1.5.0.json`、`release-v1.5.0-body.md`、`release-v1.4.0-body.md`、
  `ca-changelog-v150.md`、`docs-v130.json`/`docs-v140.json`/`docs-dir.json`、`doc-v1.3.0-*.md`/`doc-v1.5.0-*.md`、
  `settings.schema.v130.json`/`settings.schema.v150.json`、`npm-*.json`（六个扩展包 packument）、`SHA256SUMS`、`install-package.json`、
  `pi-dev-changelog.xml`、`wiki.html`、`pi-dev-docs-latest.html`。
- 标签固定（本核查使用的提交）：v1.3.0=`71023aec1546d6d677a65669c5665c0927ce0dd0`，v1.4.0=`4a080252f06caf63a525d7873c5d94d3c23887e0`，v1.5.0=`f9a26365568127461c47a07a37dcb42c140a3ac5`。
  命令：`git ls-remote --tags https://github.com/earendil-works/pi.git "refs/tags/v1.3.0" "refs/tags/v1.4.0" "refs/tags/v1.5.0"`（EXIT=0）

---

## 1. 版本时效（计划 L9「1.5.0」锁定是否合适）

### F1 FACT　1.5.0 是 npm 最新版，且没有 1.5.x/1.6.x
命令：`Invoke-WebRequest -Uri 'https://registry.npmjs.org/@earendil-works%2Fpi-coding-agent' -UseBasicParsing` + 正则提取原始 ISO 时间
实际输出：
```
dist-tags = "legacy-node20":"0.74.2","latest":"1.5.0"
TIME 1.3.0 = 2026-10-15T19:13:30.662Z
TIME 1.4.0 = 2026-10-21T22:48:58.431Z
TIME 1.5.0 = 2026-11-02T11:05:09.564Z
TIME 1.5.1 = <not found>
TIME 1.6.0 = <not found>
```
npm 全部 1.x 版本：`1.0.0,1.0.1,1.0.2,1.0.3,1.0.4,1.1.0,1.2.0,1.3.0,1.4.0,1.5.0`（无 1.3.x/1.4.x/1.5.x 补丁版）。

### F2 FACT　GitHub 最新 release = v1.5.0；标签止于 v1.5.0
命令/输出：
```
GET https://api.github.com/repos/earendil-works/pi/releases/latest
  -> tag_name=v1.5.0, published_at=2026-11-02T11:05:31Z, prerelease=false
GET https://api.github.com/repos/earendil-works/pi/git/matching-refs/tags/v1.
  -> v1.0.0 v1.0.1 v1.0.2 v1.0.3 v1.0.4 v1.1.0 v1.2.0 v1.3.0 v1.4.0 v1.5.0   (共 10 个 ref)
git ls-remote --tags ... "v1.5*" "v1.6*"
  -> f9a26365568127461c47a07a37dcb42c140a3ac5  refs/tags/v1.5.0   (无其它)
```

### F3 FACT　官方 changelog 最新条目 = 1.5.0（2026-11-02）
命令：`GET https://pi.dev/changelog.xml`；输出首 6 个 `<title>/<pubDate>`：
```
Pi Changelog | Pi 1.5.0 | Pi 1.4.0 | Pi 1.3.0 | Pi 1.2.0 | Pi 1.1.0
Mon, 02 Nov 2026 00:00:00 GMT | Wed, 21 Oct 2026 | Thu, 15 Oct 2026 | ...
```

### F4 INFERENCE　计划把目标锁定 1.5.0 与「最新版」一致；但计划未写升级窗口信息
依据：F1–F3 证明 2026-11-04 时 1.5.0 确为最新、且**发布仅 2 天、尚无任何 1.5.x 补丁版**。
反证条件：若 W3 开工时 npm dist-tags 已出现 1.5.1+，则「固定 1.5.0」需要重新评估（补丁版通常修 1.5.0 的回归）。
影响：计划 L9/L11/L78 全篇以 1.5.0 为唯一目标；建议 W3 提示词加一句「开工前重查 dist-tags，若出现 1.5.x 需记录差异再决定」。

### F5 FACT　1.5.0 与 1.3.0 的 Node 引擎下限相同：`>=22.19.0`
命令：`GET https://registry.npmjs.org/@earendil-works%2Fpi-coding-agent/1.3.0`（及 /1.5.0）
输出：1.3.0 `engines={"node":">=22.19.0"}`；1.5.0 `engines={"node":">=22.19.0"}`；官方安装包 `pi-coding-agent-install-package.json` 亦为 `"node": ">=22.19.0"`。
⇒ 计划 L80「核对 Node/Android 架构」可据此定基线（Node 下限未抬高）。

### F6 FACT　1.3.0→1.5.0 之间只有 1.4.0 一个中间版本，没有补丁版
依据：F1 的 npm 1.x 版本列表 + F2 的 tag 列表 + 官方 changelog 顶部三行（1.5.0/1.4.0/1.3.0 连续）。
⇒ 计划 L46「覆盖中间补丁版本」在当前上游事实上为空集；W0 实际只需覆盖 v1.3.0→v1.4.0→v1.5.0 两个区间的 release/changelog。

---

## 2. 计划 L9 对 1.5.0 发布说明的五项声称（逐项回源）

source: `release-v1.5.0-body.md`（GitHub API `releases/tags/v1.5.0` body=28,107 字符）；同一内容在官方 changelog `ca-changelog-v150.md` 的 `## [1.5.0] - 2026-11-02` 节（27,423 字符）。
版本正文结构（按 `###` 分节、按 `- ` 计数）：New Features=4，**Breaking Changes=1**，Added=10，Changed=7，Fixed=73，Removed=1（共 96 条）。

### F7 FACT　「工具参数校验迁移到 pi-schema」成立，且是 1.5.0 唯一的 Breaking Changes 条目
原文（Breaking Changes，release body）：
> Tool argument validation runs on `@earendil-works/pi-schema`. TypeBox features outside JSON Schema (`Type.Refine()`, `Type.BigInt()`, `Type.Undefined()`, codecs, `Format.Set()` formats) no longer apply to tool arguments; … Plain JSON Schema tools, including MCP tools, now get the same coercion as TypeBox tools, such as converting numeric strings and wrapping a single value into an array.

### F8 FACT　「扩展更新记录」成立（原文为 Extension update changelogs，New Features 第 1 条）
原文：
> **Extension update changelogs**: see what changed in installed extension packages on the next fresh launch after an update. Package authors can choose the changelog path, and `collapseChangelog` condenses the notices.

### F9 FACT　「流式性能改进」成立（New Features 第 2 条「Faster streaming」+ Fixed 中 #9265/#10971）
原文：
> **Faster streaming**: large tool calls are parsed incrementally, and code-heavy answers and tool rows reuse highlighting and rendered Markdown instead of repeating the work on every update.

### F10 FACT　「新模型」成立（New Features 第 4 条 GPT-6.1 Terra；另有默认模型与模型目录变更）
原文：
> **GPT-6.1 Terra**: available through OpenAI, Azure OpenAI Responses, and OpenAI Codex, with tool search, mid-conversation thinking-level changes, and thinking `off`. Codex offers a 500K context window.
> Changed: Changed the default OpenAI model from `gpt-5.5` to `gpt-6.1-sol`, … ; Updated the built-in model catalog to models.dev v2. Realtime and image-only models are no longer offered as chat models.

### F11 FACT　「`pi.exec` 变化」成立（Added 第 2 条 + 多条 Fixed）
原文：
> `pi.exec()` accepts a `maxBuffer` option that limits stdout and stderr combined, and its result has a `truncated` field that is true when output exceeded the limit (#11360)
> Fixed `pi.exec()` crashing pi with `RangeError: Invalid string length` … ; Fixed `pi.exec()` never returning when a command ignored SIGTERM after a timeout or abort. pi now sends SIGKILL 5 seconds later …

### F12 INFERENCE　L9 的五项均有原文支持（准确），但「摘要/覆盖度」侧缺 4 类移动端相关上游事实
缺项（均为 release body 原文，计划 L9 未列）：
1. 默认模型变 `gpt-6.1-sol` + 内置模型目录升级 models.dev v2（realtime/image-only 不再作为 chat 模型）→ 影响移动端「模型列表/默认模型」。
2. MCP OAuth 默认行为变更：默认用 Client ID Metadata Document（支持时），否则动态注册；新增 `oauth.clientRegistration` 三种模式 auto/dcr/cimd 与 CLI `pi mcp add --oauth-client-registration`。
3. 会话写入完整性修复 #11460（"Fixed failed session writes leaving entries in memory that were absent from disk … resumed sessions lost earlier history and tools"）→ 直接影响「旧会话不丢」验收。
4. `pi update --extensions` 修复 #11536：旧版「报成功但实际未升级」，现报告 installed 与 expected 版本 → 直接影响 W1 核对「插件已升级很多版本」。
另：新增 `Usage.cost.totalFromProvider`（成本/用量区分）、session-entry `messageId`/ISO `timestamp`（MarkdownTransformContext）、`blocked` 自定义 UI 选项。
反证条件：若 W0 377 项矩阵已逐条覆盖上述条目，则此条只降级为「计划正文摘要缺项」，不影响执行。

---

## 3. 计划 L9 对 1.4.0 的四项声称（逐项回源）

source: `release-v1.4.0-body.md`（GitHub `releases/tags/v1.4.0`，body=10,571 字符；结构 New Features=5, Added=5, Changed=7, Fixed=25）。

### F13 FACT　「摘要」成立 → 原文标题「Summaries without a fixed output cap」
> **Summaries without a fixed output cap**: compaction and branch summaries use the model's output limit, so long reasoning no longer makes them fail.

### F14 FACT　「codemode 排队」成立 → 原文标题「Codemode waits for a free worker」
> **Codemode waits for a free worker**: parallel scripts and in-process subagents queue instead of failing, and `PI_CODEMODE_MAX_WORKERS` raises the limit.

### F15 FACT　「分类器图片」成立 → 原文标题「Image input for classifiers」
> **Image input for classifiers**: codemode `models.classify()` accepts `images` for TypeSafe's Jev and Cloudflare's Clef models on `typesafe`, `cloudflare-workers-ai`, and OpenRouter.

### F16 FACT　「供应商变更」成立（Changed 节多条）
原文例：
> Provider attribution headers now come from pi-ai's client identity. … Cloudflare requests send pi's detailed `User-Agent` instead of `pi-coding-agent` …
> Changed the default GitHub Copilot model from `gpt-5.4` … to `gpt-6.1-sol`. / Changed the default NVIDIA model to … / Changed the default Xiaomi model to `mimo-v2.6-pro` …
> Added `MiniMax-M3.1-Flash` to the `minimax` and `minimax-cn` providers …

### F17 INFERENCE　L9 后半四项也准确；但「供应商变更」写得过泛，无法直接映射到 W0 的「模型和供应商」分类做优先级
反证条件：若 W0 矩阵已按 provider 逐条列出，则无需改计划。

---

## 4. 计划 L10 两个链接：可访问性与原文支持

### F18 FACT　两个链接均 200 可达
```
GET https://github.com/earendil-works/pi/blob/v1.5.0/packages/coding-agent/docs/rpc.md
  -> 200, title "pi/packages/coding-agent/docs/rpc.md at v1.5.0 · earendil-works/pi · GitHub"
GET https://github.com/earendil-works/pi/blob/v1.5.0/packages/coding-agent/docs/packages.md
  -> 200, title "pi/packages/coding-agent/docs/packages.md at v1.5.0 · earendil-works/pi · GitHub"
```

### F19 FACT　rpc.md 支持「标准输入输出交换 JSONL」
原文（`doc-v1.5.0-rpc.md`）：
- L3: "RPC mode runs Pi as a long-lived subprocess controlled through JSON records on stdin and stdout."
- L10（对比表）: "RPC | Child process | JSONL commands, responses, and events | Other languages, isolated processes, IDEs, or custom clients"
- L52: "RPC uses strict JSONL framing. Write one complete JSON object per record and terminate it with LF (`\n`). …"

### F20 FACT　packages.md 支持「包可包含扩展、技能、模板、主题及依赖」
原文（`doc-v1.5.0-packages.md`）：
- L3: "Pi packages install and distribute extensions, skills, prompt templates, and themes as one unit."
- L5: "A package is an ordinary directory or npm package. It can expose conventional resource directories, declare explicit paths under the `pi` key in `package.json`, and carry its own runtime dependencies."
- L100-102: "## Declare dependencies / Put runtime packages imported by extensions in `dependencies`. Pi installs package dependencies when it installs an npm or git source."
⇒ 计划 L10 两条 FACT 原文支持成立（措辞「模板」对应 prompt templates，「依赖」对应 runtime dependencies）。

---

## 5. 官方资源面（计划提示词可执行性）

### F21 FACT　GitHub Wiki 功能开关为 true，但**没有任何 wiki 内容**
```
GET https://api.github.com/repos/earendil-works/pi  -> "has_wiki": true
git ls-remote --heads https://github.com/earendil-works/pi.wiki.git
  -> remote: Repository not found.
     fatal: repository 'https://github.com/earendil-works/pi.wiki.git/' not found
     EXIT=128
GET https://github.com/earendil-works/pi/wiki  -> 最终 URL 被重定向到 https://github.com/earendil-works/pi（status 200）
```
⇒ 结论：**wiki 不存在（无内容）**。任何「逐条查看 wiki」的提示词均不可执行。

### F22 FACT　计划文本里没有「wiki」，也没有「pi.dev」「npm」
命令：对计划全文 grep `wiki` / `pi.dev` / `npm` → 0 命中；`changelog` 仅 2 处：L46（W0 提示词"changelog/release"）、L126（§五 FACT）。
⇒ 任务简报中「W0 提示词要求逐条查看官方 changelog/wiki」需更正：计划只写 changelog/release，从未写 wiki。真正的缺口是**计划从未给出 changelog 的具体位置/URL**。

### F23 FACT　官方 changelog 存在于仓库内 + 官方站点，两处可用
- 仓库内：`packages/coding-agent/CHANGELOG.md` @v1.5.0 = 682,079 字节，6,482 行，291 个版本标题，顶部为 `## [1.5.0] - 2026-11-02`（根目录没有 CHANGELOG.md）。
- 官方站点：`https://pi.dev/changelog`（200，title "Changelog · Pi"）与 `https://pi.dev/changelog.xml`（RSS，首条 Pi 1.5.0 / 2026-11-02）。
⇒ W0 的「changelog」可执行，但必须指到上述两处之一；计划 L46 未指。

### F24 FACT　官方文档站 = https://pi.dev/docs/latest，且内容已是 1.5.0
验证（正文关键词）：
```
GET https://pi.dev/docs/latest/packages  -> 200，"Show a changelog" 存在、collapseChangelog 存在
GET https://pi.dev/docs/latest/rpc       -> 200，"strict JSONL framing" 存在
GET https://pi.dev/docs/latest/extensions-> 200，"pi-schema"、"Tool parameter schemas and TypeBox" 存在
```
站点导航含：Documentation/Changelog/Models/Packages，docs 路径 `/docs/latest/...`。
⇒ 官方文档站可作为 GitHub blob 之外的稳定来源；计划 L10 只给 GitHub blob 链接（可用但非唯一官方源）。

### F25 FACT　官方包目录 https://pi.dev/packages 与六个扩展的官方页均存在
- `https://pi.dev/packages`（200，title "Package Catalog · Pi"）是官方包目录，页面内可直接搜到 pi-web-access / rpiv-* / pi-lens / pi-subagents。
- 逐包页面均 200 且版本号与 npm latest 一致：
  `/packages/pi-web-access`→0.46.0，`/packages/@juicesharp/rpiv-ask-user-question`→2.15.0，`/packages/@juicesharp/rpiv-todo`→2.15.0，`/packages/pi-lens`→4.4.8，`/packages/pi-powerline-footer`→0.22.0，`/packages/pi-subagents`→0.84.0。
- pi-lens 页正文含维护者兼容声明原文（见 F38）。
⇒ W1「查询维护者发布记录和兼容声明」有第三个公开来源；计划完全未提 pi.dev。

### F26 FACT　v1.5.0 GitHub Release 自带 10 个发布资产（含官方安装 lockfile 与 SHA256SUMS）
命令：`GET https://api.github.com/repos/earendil-works/pi/releases/tags/v1.5.0` 的 `assets`：
```
pi-1.5.0-source.tar.gz                       10,428,112 B
pi-coding-agent-install-package-lock.json    52,054 B
pi-coding-agent-install-package.json            317 B
pi-darwin-arm64.tar.gz / pi-darwin-x64.tar.gz     48,027,930 / 50,541,720 B
pi-linux-arm64.tar.gz / pi-linux-x64.tar.gz       58,742,522 / 58,876,253 B
pi-windows-arm64.zip / pi-windows-x64.zip         56,568,696 / 61,890,147 B
SHA256SUMS                                        822 B
```
`SHA256SUMS` 原文（节选）：
```
df870ba0e344cb7b3358d8d8f19397b8b8d225a8669784736ad68a5c2169d53b  pi-linux-x64.tar.gz
5d5711b48600756473682e86360b026b11abf7591e5d112eb411d4da2c100d9a  pi-linux-arm64.tar.gz
12d58a70e80b16ba9f764950b7a42bdeb07959495c0db68396cf2988c0b71af3  pi-windows-x64.zip
d3d2abb9ed4e078b7978ecd0f6316cc4357cb8d7777d344020acfa23190e24b4  pi-coding-agent-install-package-lock.json
```
`install-package.json` 全文（317 B）：`name="@earendil-works/pi-coding-agent-install"`, `version="1.5.0"`, deps: `@earendil-works/pi-coding-agent: 1.5.0`, overrides `protobufjs 7.6.6`, engines node >=22.19.0。
仓库内 `packages/coding-agent/install-lock/` 亦含同名 `package.json`(317B)+`package-lock.json`(52,054B)。
⇒ 计划 L80「固定官方 1.5.0 安装包、lockfile/完整依赖及哈希」**完全可执行**；但计划没写这些资产的名称/位置/哈希，W3 worker 需自行寻找。
⇒ 10 个资产中**没有 Android 目标**（只有 linux-arm64 等）。INFERENCE：PiPocket 嵌入引擎仍需打包 npm 依赖树 + Android Node（非直接用官方 standalone 产物）；反证条件：若 PiPocket 现有打包脚本用的是 linux-arm64 tar（Termux proot 等），则需改为点名该资产。

### F27 ASSUMPTION　「pi.dev 是 earendil-works/pi 的官方站点」
依据：仓库 README（v1.5.0）顶部链接 `https://pi.dev` 并引用 `https://pi.dev/logo-auto.svg`；站点导航 GitHub 指向 earendil-works/pi；页脚 Earendil Inc.。
影响：若站点非官方（例如第三方镜像），则 F23/F24/F25 的「官方」定性需要降级；目前无反证。

---

## 6. v1.5.0 的 docs/ 变更（对移动端/RPC 有影响的）

### F28 FACT　docs 文件集基本稳定：v1.3.0→v1.5.0 只新增 1 个文档
`docs-v130.json`(43 项) vs `docs-dir.json`(44 项)：新增 `models-configuration.md`（v1.4.0 引入），无删除；`docs.json` 导航页数 49→50（唯一新增即 models-configuration.md）。

### F29 FACT　真正的「大改」是 extensions.md（且主要发生在 1.5.0）
三标签字节数/标题数：
```
extensions.md  21,516 (17 headings) -> 28,998 (19) -> 156,365 (136)
packages.md     6,106 -> 6,106 -> 8,171
tui.md          8,959 -> 11,654 -> 12,105
windows.md      3,143 -> 3,660 -> 5,918
cli.md         17,188 -> 17,188 -> 18,212
mcp.md         19,870 -> 19,870 -> 20,459
message-types.md 7,536 -> 7,536 -> 7,569
sessions.md     4,818 -> 4,818 -> 5,457
settings.md    13,778 -> 13,799 -> 14,305
models.md      12,614 -> 13,992 -> 13,992
codemode.md    14,450 -> 14,585 -> 14,585
```
（数据源：GitHub contents API 三标签的 size 字段 + 直接下载文件长度。）

### F30 FACT　RPC 协议文档 v1.3.0→v1.5.0 **逐字节相同**
对两标签的同一文件计算 sha256 前 16 位：
```
rpc.md             37a03d180115460a == 37a03d180115460a
rpc-commands.md    4deeee367852f463 == 4deeee367852f463
rpc-extension-ui.md 3c6f2c6edfc8b1ac == 3c6f2c6edfc8b1ac
json.md            f103191816fdcf36 == f103191816fdcf36
session-format.md  4f8fc42179b332bc == 4f8fc42179b332bc
message-types.md   b832893fb762f87f != 78bb9c295e88948c   (7,536 -> 7,569 B)
```
message-types.md 唯一实质改动一行：
```
+ `responseModel` records the concrete model reported by the provider, when the provider reports one. It may equal the requested model. …
- `responseModel` records a concrete provider response model when it differs from the requested model. …
```
⇒ 计划 W4 L91「对固定 1.3.0/1.5.0 RPC 文档…逐项对照」在文档层几乎为空差；真正要对照的是 extensions.md（7.3 倍）、tui.md、mcp.md、message-types.md 与 release notes 的协议相关条目。

### F31 FACT　settings 配置 schema 的 1.5.0 新键（顶层 +2）
`packages/coding-agent/schemas/settings.schema.json`：v1.3.0 59 个顶层属性 → v1.5.0 61 个，新增：
- `selfUpdateCommand`（`pi update` 的自更新命令数组；`PI_SELF_UPDATE_COMMAND` 优先）
- `extensionChangelogVersions`（扩展更新记录已见版本，内部簿记）
同时 `models.schema.json` 41,984→46,008 B（模型/供应商 schema 扩展）。
settings.md 对应原文（`v150-settings.md`）：
> `selfUpdateCommand` | `string[]` | None | Command and arguments `pi update` runs to update Pi itself, with `{packageName}`, `{version}`, and `{installSpec}` placeholders. `PI_SELF_UPDATE_COMMAND` takes precedence.
⇒ 移动端 SettingsManager 若做「配置键白名单/透传」，需知道这 2 个新键（尤其 `selfUpdateCommand` 是用户可见设置，计划 L46/W0「配置」类应覆盖）。

### F32 FACT　MCP OAuth 的 `clientRegistration` 语义在 1.5.0 变更（auto/dcr/cimd）
`mcp.md` 新增原文（v1.5.0）：
> Set `clientRegistration` to choose the method: `auto` (default) as described, `dcr` to always register, or `cimd` to always use the document. …
> `pi mcp add --oauth-client-registration <mode>` sets it when adding a server. `cimd` cannot be combined with `clientId` or `clientName`, and a `callbackUrl` must use `localhost` or `127.0.0.1` with the path `/callback`.
v1.3.0 对应段是「Set `clientRegistration` to `cimd` …」单一用法。
⇒ 1.5.0 对 mcp.json 的 oauth 子键新增了第三个取值与互斥规则；PiPocket 直接写 mcp.json（AGENTS.md §5.1 D23 的「四值校验/写回语义」）在 1.5.0 下需要复核。计划 W4 L92 只写「检查 MCP 工具与扩展交互」，未提 MCP OAuth 配置面。

### F33 FACT　codemode/models 相关 1.4.0 文档增量（计划 L9 后半的落点）
- codemode.md +135B（v1.4.0）：worker 上限 2、`PI_CODEMODE_MAX_WORKERS`、脚本按到达顺序等待空 worker（原文见 `v150-codemode.md` L228）。
- models.md +1,378B（v1.4.0）：classifier 模型「不参与聊天、不出现在 /model」（`v150-models.md` L144/L159）。
- models.schema.json 41,984→46,008B；docs 新增 models-configuration.md（v1.4.0）。
⇒ 与移动端「模型列表/用量」相关；计划 L9 的摘要未列，W4 L93 仅泛提「模型列表、用量」。

---

## 7. 六个本机已装扩展的公开元数据（npm + pi.dev + GitHub）

方法：`Invoke-WebRequest https://registry.npmjs.org/<pkg>` 存全量 packument（本目录 `npm-*.json`），再用 Node 解析 `dist-tags.latest` / `time[latest]` / 版本数 / peerDependencies / README。
「近月版本数」= 2026-10-01 及以后发布的 npm 版本数（截至 2026-11-04）。

| 包 | npm latest | latest 发布时间(UTC) | 总版本数 | 近月版本数 | 仓库 | 维护者 pi 版本声明 |
|---|---|---|---|---|---|---|
| pi-web-access | 0.46.0 | 2026-10-29T04:28:48.314Z | 56 | 11 | nicobailon/pi-web-access | README L175: "Requires Pi v0.37.3+." |
| @juicesharp/rpiv-ask-user-question | 2.15.0 | 2026-10-24T01:54:45.561Z | 142 | 15 | juicesharp/rpiv-mono | 无最低版本；README L46 声明 RPC/ACP host 行为 |
| @juicesharp/rpiv-todo | 2.15.0 | 2026-10-24T01:55:34.005Z | 140 | 15 | juicesharp/rpiv-mono | 无 |
| pi-lens | 4.4.8 | 2026-11-01T09:41:09.131Z | 149 | 9 | apmantza/pi-lens | README L170: Node >=22.19.0 且 "a pi host of 0.86.1 or newer" |
| pi-powerline-footer | 0.22.0 | 2026-10-29T14:29:48.113Z | 79 | 6 | nicobailon/pi-powerline-footer | 无；peerDeps `@earendil-works/pi-coding-agent: >=0.81.0` |
| pi-subagents | 0.84.0 | 2026-10-29T05:33:28.731Z | 156 | 15 | nicobailon/pi-subagents | README L17: "pi-subagents needs Pi 1.2.0 or newer." |

### F34 FACT　六个包的 latest 全部早于 1.5.0 发布（2026-11-02T11:05Z）
最晚的是 pi-lens 4.4.8（2026-11-01T09:41:09Z，早 1 天多）；其余 2026-10-24～10-29。
⇒ 「插件已升级很多版本」量级成立（近月 6–15 个版本/包；总版本 56–156），但**没有任何包在 npm/pi.dev 上声明 1.5.0 兼容**（因为 latest 均早于 1.5.0）。

### F35 FACT　六包 peerDependencies 对 pi 运行时基本都是 `*`（无版本闸门）
```
rpiv-ask-user-question: @earendil-works/pi-coding-agent *  (peer)
rpiv-todo:              @earendil-works/pi-coding-agent *
pi-lens:                @earendil-works/pi-coding-agent *   + typebox ^1.0.0
pi-powerline-footer:    @earendil-works/pi-coding-agent >=0.81.0
pi-subagents:           @earendil-works/pi-coding-agent *   + @earendil-works/pi-ai >=1.2.0
pi-web-access:          @earendil-works/pi-coding-agent *
```
⇒ 版本兼容要靠运行时实测，不能靠依赖解析拦截。注意 6 包中 5 包 peer-dep `typebox`（`*`/^1.0.0），而 1.5.0 的 Breaking Change 正是 TypeBox 超出 JSON Schema 的特性不再生效（F7）；pi-lens 是唯一声明 `typebox: ^1.0.0` 的包。

### F36 FACT　五个 GitHub 仓库的最近 release 全部早于 1.5.0，且 release notes 未提 1.5.0/pi-schema/TypeBox
命令：`GET https://api.github.com/repos/<repo>/releases?per_page=5`，逐条 body 搜 "1.5.0/1.5/pi-schema/TypeBox/breaking" → 0 命中。最近 release：
```
nicobailon/pi-web-access        v0.46.0  2026-10-29T04:27:16Z
apmantza/pi-lens                v4.4.8   2026-11-01T09:35:51Z
nicobailon/pi-powerline-footer  v0.22.0  2026-10-29T14:31:13Z
nicobailon/pi-subagents         v0.84.0  2026-10-29T05:30:28Z
juicesharp/rpiv-mono            releases=[]（该仓库无 GitHub Releases）
```

### F37 INFERENCE　W1「查询维护者的 1.5.0 兼容声明」按公开元数据会得到「无此声明」
依据：F34–F36（latest/release 全部早于 1.5.0；README 最低版本声明停留在 0.37.3/0.86.1/1.2.0；无 1.5.0 提及）。
反证条件：维护者在 2026-11-02 之后的默认分支提交/issue 中可能已声明兼容，但我未查提交历史（见 UNKNOWN）。
⇒ 建议把 W1 该步改为「记录每包公开声明；对 1.5.0 以运行时实测为准」，否则 worker 会把「无声明」误判为「不兼容」或空转。

### F38 FACT　pi-lens 的官方页给出唯一较完整的兼容声明（且未提 1.5.0）
pi.dev 包页正文原文：
> Requires Node.js >=22.19.0 (matches the pi host's own floor — see `engines` in `package.json`), and a pi host of 0.86.1 or newer.
⇒ 与 F35 一致：声明的是旧下限，不是 1.5.0 兼容。

### F39 FACT　rpiv-ask-user-question 公开文档声明了 RPC 模式降级行为（对移动端有直接价值）
README 原文：
> **Works outside the terminal too** — in RPC and ACP hosts such as the VS Code pendant or Zed the questionnaire walks through the host's native dialogs (notes are terminal-only and do not carry over)
> [Hosts and runtime behavior](https://github.com/juicesharp/rpiv-mono/blob/main/packages/rpiv-ask-user-question/docs/hosts.md) — terminal vs RPC vs non-interactive, what degrades in each, and the load-failure envelopes.
⇒ W1 应把「每包在 RPC 模式下的降级/加载失败行为」列为必查项；计划 L57 只写「发布记录和 1.5.0 兼容声明」，没有 RPC 运行模式这一维度。

### F40 FACT　六个包在官方 pi.dev 包目录均有页面，版本与 npm 一致（见 F25）
⇒ 可作为 W1 的公开来源之一；计划未提。

---

## 8. 对照计划文本：哪些准确、哪些过时/缺失

### 8.1 §一（L5–L13）
- C1（准确）L9 对 1.5.0/1.4.0 发布说明的 9 项摘要均有原文支持（F7–F11、F13–F16）。**未夸大到原文没有的功能**。
- C2（过时/不足）L9 未标出「pi-schema 是 1.5.0 唯一 Breaking Changes」这一事实，也未列 F12 的 4 项移动端相关变更（默认模型、MCP OAuth、会话写入修复、pi update --extensions）。
- C3（准确）L10 两个链接 200 可达，原文支持两处断言（F18–F20）。
- C4（可收窄）L11 的 UNKNOWN「每个扩展最新版本及兼容性」中，「最新版本」已可由 npm/pi.dev 公开查得（F34/F25）；真正 UNKNOWN 只剩「本机实际安装清单/设备版本」。
- C5（缺失）§一完全没有提到官方文档站 pi.dev、官方包目录 pi.dev/packages、仓库内 CHANGELOG.md、v1.5.0 release assets（F23/F24/F25/F26）。计划 L126 自述「只核对了上述官方来源」，实际漏了最大的官方站点。

### 8.2 §二（L17–L27）与 worker 提示词
- C6（准确）W0 L45-49 的「固定标签及提交」可行（F2 tag/commit 已给）；「逐条 changelog」有官方源（F23），但 L46 未给路径。
- C7（错误前提）W0 L46「覆盖中间补丁版本」：v1.3.0→v1.5.0 之间没有补丁版本（F6），只有 1.4.0；该句应改为「覆盖 1.4.0 中间版本」。
- C8（范围偏窄）W0 L46 只点名 coding-agent / ai / agent；monorepo v1.5.0 实有 12 个包（agent, ai, chord, codemode, coding-agent, durable, env, evals, mcp, schema, telemetry, tui；v1.3.0 为 11 个，新增 schema）。建议点名 mcp/codemode/schema/tui。
- C9（可执行性风险）W1 L57「查询 1.5.0 兼容声明」在公开面基本无声明（F37）；应补 RPC 运行模式与 TypeBox 用法两条。
- C10（重要缺口）W3 L80 未点名官方资产；实际有 install-package.json / install-package-lock.json / SHA256SUMS / 6 平台 standalone（F26），且无 Android 资产（INFERENCE：需继续用 npm 树 + Android Node）。
- C11（重要缺口）W4 L91「RPC 文档逐项对照」在文档层为空差（F30）；真正差异在 extensions.md（7.3x）、tui.md、mcp.md、message-types.md。
- C12（缺口）W4 L92-93 未覆盖 MCP OAuth 配置面（F32）与新 settings 键（F31）、默认模型/模型目录变更（F10）、用量字段 `Usage.cost.totalFromProvider`。

### 8.3 计划提示词应补的上游信息点（给 lead 的 action list，均附链接）
1. 官方 changelog（仓库）：https://github.com/earendil-works/pi/blob/v1.5.0/packages/coding-agent/CHANGELOG.md （682KB，291 版）
2. 官方 changelog（站点）：https://pi.dev/changelog 与 https://pi.dev/changelog.xml
3. 官方文档站导航：https://pi.dev/docs/latest （rpc/packages/extensions/settings/mcp/codemode/models…）
4. 官方包目录：https://pi.dev/packages 与逐包页（如 https://pi.dev/packages/pi-lens）
5. v1.5.0 发布资产与哈希：https://github.com/earendil-works/pi/releases/tag/v1.5.0 （install-package.json/-lock.json/SHA256SUMS）
6. 1.5.0 Breaking Changes 原文：https://github.com/earendil-works/pi/blob/v1.5.0/packages/coding-agent/docs/extensions.md#tool-parameter-schemas-and-typebox
7. TypeBox/pi-schema 迁移细则（同 6），含 Type.Refine/BigInt/Codec/Format.Set 不复用的清单
8. settings schema 新键：https://github.com/earendil-works/pi/blob/v1.5.0/packages/coding-agent/schemas/settings.schema.json
9. MCP OAuth 新默认/模式：https://github.com/earendil-works/pi/blob/v1.5.0/packages/coding-agent/docs/mcp.md
10. 扩展更新记录机制：https://github.com/earendil-works/pi/blob/v1.5.0/packages/coding-agent/docs/packages.md#show-a-changelog
11. 1.4.0 codemode 排队/限量：https://github.com/earendil-works/pi/blob/v1.5.0/packages/coding-agent/docs/codemode.md（limits 节）
12. 1.4.0 classifier 图片：https://github.com/earendil-works/pi/blob/v1.5.0/packages/coding-agent/docs/models.md（classifier 节）
13. RPC 文档（1.5.0，与 1.3.0 逐字节相同，可只对 release notes 里的 msg/usage 变化实测）：https://pi.dev/docs/latest/rpc
14. 六个扩展的公开页/兼容声明：见 F25/F38/F39 的 URL

---

## 9. UNKNOWN（缺什么证据才能判定）

1. **桌面端实际已装版本是否确为 1.5.0**：本核查员按只读边界未读 `C:\Users\12648\.pi`、未运行 `pi --version`；**已由 lead 的本机证据闭合（转引，见 §11），本核查员未独立复核**。
2. **2026-11-04 之后是否出现 1.5.x/1.6.x**：本次核查时点结论；W3 开工前需重查 dist-tags（命令见 F1）。
3. **六个扩展的默认分支在 2026-11-02 之后是否已适配 1.5.0（未发 npm）**：我只查了 npm/pi.dev/GitHub Releases，未查 main 分支 commit/issue。需要：`GET /repos/<repo>/commits?since=2026-11-02` 或 CHANGELOG.md main 版。
4. **六个扩展是否实际使用 Type.Refine/BigInt/Undefined/Codec/Format.Set**：需本地源码审查（另派核查）；公开元数据不足以判定。
5. **pi.dev/packages 全量目录是否完整包含 pi-powerline-footer**：目录页 100KB 截断内未出现该名，但直连 `/packages/pi-powerline-footer` 200 有页；需分页/接口确认目录完整性。
6. **W0 377 项矩阵是否已覆盖本报告 F12/F31/F32/F33 的条目**：属 W0 审计范围，我未重复造矩阵；需 lead 用本报告 C2/C10/C11/C12 对照 W0 文档核对。
7. **官方 standalone 产物是否可直接用于 Android/Termux 场景**：10 个资产无 Android 目标；需项目现有打包脚本/架构证据（本地核查）。

---

## 10. 证据文件（本目录，可直接复核）
- `npm-pi-coding-agent-1.3.0-manifest.json` / `npm-pi-coding-agent-1.5.0-manifest.json`（engines/deps/dist）
- `release-v1.5.0.json`、`release-v1.5.0-body.md`、`release-v1.4.0.json`、`release-v1.4.0-body.md`、`releases-latest.json`
- `ca-changelog-v150.md`（682KB，仅存快照）、`pi-dev-changelog.xml`
- `docs-v130.json`、`docs-v140.json`、`docs-dir.json`、`v150-docs.json`、`v130-docs.json`
- `doc-v1.3.0-*.md` / `doc-v1.5.0-*.md`（rpc/rpc-commands/rpc-extension-ui/message-types/json/session-format/packages）
- `settings.schema.v130.json` / `settings.schema.v150.json`、`models.schema.v130.json` / `models.schema.v150.json`、`schemas-v130.json`/`schemas-v150.json`
- `v150-extensions.md`、`v130-extensions.md`、`v140-extensions.md`、`v150-cli.md`、`v150-settings.md`、`v150-mcp.md`、`v150-codemode.md`、`v150-models.md`、`v150-tui.md`
- `npm-<pkg>.json` ×6（六个扩展 packument）、`releases-<repo>.json` ×5
- `SHA256SUMS`、`install-package.json`、`pkgs-v130.json`/`pkgs-v150.json`、`ca-v150.json`、`install-lock-v150.json`
- `wiki.html`、`pi-dev.html`、`pi-dev-docs-latest.html`

---

## 11. 补记（lead 于 2026-11-04 转告的本机证据；本核查员未独立读取，按转引 FACT 记录）

- FACT（转引）：桌面端 pi 版本 = 1.5.0 —— 证据：`~/.pi/agent/settings.json` 的 `lastChangelogVersion=1.5.0`；`F:\Pi\node_modules\@earendil-works\pi-coding-agent/package.json` 的 `version=1.5.0`。
- FACT（转引）：桌面端已装扩展 6 包实际版本 = pi-web-access 0.46.0 / @juicesharp/rpiv-ask-user-question 2.15.0 / @juicesharp/rpiv-todo 2.15.0 / pi-lens 4.4.8 / pi-powerline-footer 0.22.0 / pi-subagents 0.84.0 —— 证据：`~/.pi/agent/npm/package.json`（6 包）+ `npm/node_modules` 已装树；与 §7 由 npm registry 独立查得的 latest 完全一致（F34/F40）。
- 说明：以上闭合 §9 UNKNOWN 第 1 项与「插件已升级很多版本」的设备侧事实，但不改变 §7 的结论——这 6 个已装版本仍全部早于 1.5.0 发布，公开面依旧没有针对 1.5.0 的兼容声明（F34–F36）。


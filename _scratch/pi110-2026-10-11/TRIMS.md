# pi 1.1.0 闭包裁剪决策（A1）

> 输入：`closure.json` / `closure.txt`（dist 326 个 js 文件静态扫描 + `npm ls --omit=dev --all` 安装树传递）。
> 根包 21 个（每个带 `file:line` 证据）；传递闭包 **113 包 / 83.8 MB（raw）**。

## 1. 入选项（运行时必需，全部保留）

21 个根包（dist 直接 import）：

| 根包 | 证据（示例） |
|---|---|
| `@earendil-works/pi-agent-core` | `<pi>/dist/core/agent-session.js:17` |
| `@earendil-works/pi-ai` | `<pi>/dist/bun/runtime-setup.js:1`（bedrock-provider / bun-oauth / compat） |
| `@earendil-works/pi-codemode` | `<pi>/dist/extensions/codemode/execute.js:5` |
| `@earendil-works/pi-mcp` | `<pi>/dist/extensions/mcp/runtime.js:10` |
| `@earendil-works/pi-tui` | `<pi>/dist/cli/list-models.js:4` |
| `@silvia-odwyer/photon-node` | `<pi>/dist/utils/photon.js:108` |
| `chalk` | `<pi>/dist/cli/args.js:4` |
| `cross-spawn` | `<pi>/dist/utils/child-process.js:2` |
| `diff` | `<pi>/dist/core/tools/edit-diff.js:4` |
| `grok-mermaid` | `<pi>/dist/modes/interactive/components/mermaid.js:2` |
| `highlight.js` | `<pi>/dist/utils/syntax-highlight.js:1` |
| `hosted-git-info` | `<pi>/dist/utils/git.js:1` |
| `ignore` | `<pi>/dist/core/package-manager.js:24` |
| `jiti` | `<pi>/dist/core/extensions/jiti-loader.js:3`（**扩展加载必需**，1.0.4 事故根因） |
| `minimatch` | `<pi>/dist/core/model-resolver.js:6` |
| `proper-lockfile` | `<pi>/dist/core/auth-storage.js:7` |
| `quickjs-wasi` | `<pi>/dist/bun/runtime-setup.js:5`（`quickjs.wasm`） |
| `semver` | `<pi>/dist/utils/version-check.js:1` |
| `typebox` | `<pi>/dist/bundle/chunks/chunk-OIM2DMFI.js:272` |
| `undici` | `<pi>/dist/core/http-dispatcher.js:2` |
| `yaml` | `<pi>/dist/utils/frontmatter.js:1` |

传递闭包全部保留（含 `openai` / `@google/genai` / `@anthropic-ai/sdk` / `@aws-sdk/*` / `undici` / `ws` /
`protobufjs` / `marked` / `lru-cache` / `web-streams-polyfill` / `node-fetch` 等）；
`@aws-sdk/*`（Bedrock 通道，~3MB）**保留**：`dist/bun/runtime-setup.js` 静态 import `pi-ai/bedrock-provider`，
缺包会在动态加载时炸，代价远小于风险。

## 2. 剔除项（逐条理由）

| 剔除 | 体积 | 理由 |
|---|---|---|
| `@types/node` | 2.43 MB | 纯类型声明（`.d.ts`），运行期零引用；我们的扫描里没有它作为 root |
| `@types/retry` | 0.01 MB | 同上（`p-retry` 的类型依赖） |
| `undici-types` | 0.12 MB | 同上（`undici` 的类型依赖） |
| `esbuild` / `@esbuild/*` | ≈10 MB | **不在闭包内**（dist 326 个 js 无 `esbuild` 裸 import）⇒ 不打进资产（沿用 1.0.4 口径） |
| `*.map` / `*.md` / `.d.ts` / `docs` / `examples` / `test` / `.github` | — | 非运行期文件，打包时按扩展名/目录名过滤（沿用 1.0.4 assemble 口径） |

## 3. 与 1.0.4 资产（75 包）的差异（FACT）

- 1.0.4 资产是**手工 ROOTS 列表**（`F:\workspace\pi-104\assemble.js:9-23`）算出的 75 包；
  1.1.0 改为**静态扫描 dist + 安装树传递**（本脚本），得到 113 包——多出的主要是
  `@aws-sdk/*`、`zod`→无、`@modelcontextprotocol/sdk`→无、`web-streams-polyfill`、`@types/*` 等。
- 1.1.0 移除了 1.0.4 的 `@earendil-works/pi-ai` 旧版直接依赖形态，但包名仍为根包（版本 1.1.0）。

## 4. 未决 / 风险

- **UNKNOWN**：`dist/bun/**` 在 App 的 `--mode rpc` 路径上是否被加载（该目录是 Bun 运行时专用）。
  证据：本清单按「全 dist 扫描」取**超集**；若本地/真机冒烟出现缺模块，按 `closure.json.roots` 追加即可。
- **INFERENCE**：剔掉 `.d.ts` 不影响运行（Node 不执行类型声明）；若某包用 `.d.ts` 当数据文件会炸——
  本地 RPC 冒烟（A3）会暴露。

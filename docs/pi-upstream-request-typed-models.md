# 上游特性请求：把「类型化模型目录」暴露到 RPC / CLI

> 提出方：PiPocket（pi 的第三方 Android 客户端）· 2026-10-12 · 针对 **pi 1.1.0**
> 目的：让**客户端**能像 codemode 脚本一样看到并（可选）配置 `classifier` / `image` 型模型。
> 本地回源证据：`_scratch/c2-2026-10-11/SOURCE-EVIDENCE.md`（本文所有 `file:line` 均现场 grep/read 原文）。

## 1. 现状（FACT，逐条回源）

| 事实 | 依据 |
|---|---|
| pi 的模型类型是一等公民：`ModelTypeMap = { chat, image, classifier }`（**没有 `decision` 类型**——「决策」是分类器的一种 API：`openai-decisions`） | `pi-ai/dist/types.d.ts:966-972`；`:19-20`（`KnownClassifierApi = typesafe-system-one \| cloudflare-workers-ai-system-one \| llama-cpp-classify \| openai-decisions`） |
| 库层有类型化访问器：`getModelsOfType` / `getModelOfType` / `getAvailableOfType` | `pi-ai/dist/models.d.ts:144-160`（文档明说：**非限定** `getModels/getModel/getAvailable` = chat） |
| 分类器调用**必须显式传模型**，且模型由 **codemode 脚本**取用 | `pi-ai/dist/models.d.ts:192`；`pi-coding-agent/dist/core/model-runtime.js:553-561`；`extensions/codemode/execute.js:568-580` |
| **RPC 没有类型化入口**：33 条命令里模型相关的只有 `get_available_models`（chat-only 快照）、`set_model`、`cycle_model` | `dist/modes/rpc/rpc-mode.js`（全部 `case` 标签）；`get_available_models` → `session.modelRuntime.getAvailableSnapshot()` |
| **CLI 也是 chat-only**：`pi --list-models` 用非限定 `getAvailable()` | `dist/cli/list-models.js:29` |
| 实测：`pi --list-models`（离线 + 假 key）= **62 行、0 条分类器**；`gpt-6-luna` 只以 **chat 变体**出现 | `_scratch/c2-2026-10-11/list-models.txt` |
| 机制实证：同一 provider 下 `getModelsOfType('classifier')` 可取到分类器，而非限定 `getModels()` 只剩 chat、`getModel(…, 分类器 id)` 返回 `undefined` ⇒ **过滤在访问器，与 auth 无关** | `_scratch/c2-2026-10-11/probe_typed.txt` |
| **没有任何「默认分类器」设置** | `settings-manager.js` 全文 grep `classifier\|Classifier` = 0 命中 |
| 本地决策模型的唯一来源是内置 llama.cpp 扩展（`builtin: true`），端点 `/v1/systemone`，需要为该 provider 配 auth | `dist/extensions/index.js`（`builtInExtensions`）；`extensions/llama/provider.js:73-90`；`extensions/llama/index.js::configuredClient()` |

**后果（对客户端）**：客户端只能看到 chat 型模型；`classifier`（含本地 llama.cpp 决策模型）与 `image` 型条目对用户**完全不可见、不可选**，
即使供应商已配置。客户端无法自造这条链路——它必须走 RPC 或 CLI。

## 2. 请求（proposal，尽量小改动、不改语义）

1. **RPC：让 `get_available_models` 支持类型参数**
   `{"type":"get_available_models","type":"chat"|"image"|"classifier","id":"1"}`（`type` 缺省 = `"chat"`，**向后兼容**）。
   返回体沿用现有 `{ models: [...] }`，要求每条带 `type` 字段（现为 chat-only，加参数后需真实回传类型）。
   *或者*新增独立命令 `get_available_of_type`（更干净、但客户端需探测命令是否存在）。
2. **CLI：`--list-models --type classifier`**（缺省仍 chat），便于脚本/CI 与客户端 fallback。
3. **（可选，二选一）默认分类器的选择面**：
   - 若产品上**允许**用户固定一个分类器：请给一个 settings 键（如 `classifierModel`），并在 `settings-manager` 文档化；
   - 若**设计上就是脚本内逐次决策**：请在 RPC/CLI 文档里明确写一句「分类器只由 codemode 脚本按次选择，无全局默认」——
     客户端即可据此**关闭**该功能面，不必猜。
4. **`image` 型同理**（同一 `ModelTypeMap`，客户端已有图片能力，愿意一并展示）。

## 3. 非目标

- 不要求把分类器做成「聊天模型」（客户端不会用 `set_model` 选分类器）；
- 不要求改变现有 chat 行为或默认模型解析；
- 不要求暴露凭证/密钥相关面。

## 4. pi 侧验收判据（客户端据此写断言）

1. 在一个**已配置**且目录内含分类器条目的供应商下，`get_available_models(type=classifier)`（或新命令）返回该条目，且条目带 `type`；
2. `pi --list-models --type classifier` 输出同一集合；
3. `type=chat` 行为与 1.1.0 现状逐字一致（回归 0 变化）；
4. 第 3 条若为「脚本内逐次决策」，则文档里有一句明确说明。

## 5. 客户端现状与就绪度（PiPocket v1.3.2 / 242）

- 已有**分区只读**的模型选择器兜底：`pipocket/app/lib/model_picker.dart`（按 `type` 分区 + 非 chat 行只读 + 用途说明），
  当前因数据源 chat-only 而**不渲染**该分区；一旦上面 1/2 落地即自动生效（无需再改渲染层）。
- 相关测试：`app/test/logic/model_picker_test.dart`（34 断言，含缺 `type` ⇒ chat 的兜底）。
- 研究结论与残余：`RESEARCH.md` R19、`TODO.md` §A24。

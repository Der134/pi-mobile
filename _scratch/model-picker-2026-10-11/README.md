# 模型选择器取证（3B 新模型标记 + 2C-C1 分类器单列）— 2026-10-11

## 判据
`get_available_models`（pi 1.1.0，App 资产 `pipocket/app/assets/engine/pi.tgz` 解出的同一份
`_scratch/pi110-2026-10-11/smoke/pi-apk`）返回的条目里，**有没有 `type != "chat"` 的分类器/决策条目**？
—— 这决定 2C-C1「分类器 · 决策模型」分区当前是否真有数据源。

## 复现（零成本：假 key + `PI_OFFLINE=1`，不发起任何模型调用）
```powershell
node F:\workspace\pi-mobile\_scratch\model-picker-2026-10-11\probe_available_models.mjs
```
脚本自建临时 agent 目录（`%TEMP%\pipocket-model-probe\run\pihome`），给
`openai`/`typesafe`/`cloudflare-workers-ai`/`openrouter`/`anthropic` 写**假 key**
（`sk-fake-probe-000`，只为「已配置供应商」判定），只发一条 `get_available_models`。

**探针所跑字节 = App 随包资产**（2026-10-11 复核，`tar -xzf app/assets/engine/pi.tgz` 后逐一 sha256）：
`package.json` `C662A36F8BC4…`、`dist/bundle/cli.js` `E79626F2DD6F…`、
`dist/core/model-runtime.js` `732C2BE87AC9…`、`dist/bundle/chunks/chunk-OIM2DMFI.js` `463DB439B55A…`
四项与 `_scratch/pi110-2026-10-11/smoke/pi-apk`（探针实际使用的目录）**全部一致**，版本 `1.1.0`。

## 结果（原始输出见 `probe-stdout.txt`，完整载荷见 `probe-out.json`）
```
frames = 1 types = response
get_available_models success = true count = 462
type histogram = {"chat":462}
non-chat entries = []
has claude-haiku-5-5 = true
has gpt-6-luna = true
```

## 结论
- **FACT**：pi 1.1.0 的该 RPC 在本轮取样里返回 **462 条，全部 `type:"chat"`，零 classifier/decision**。
  条目字段含 `id`/`name`/`api`/`provider`/`type`（`probe-out.json`）。
- **FACT**：`anthropic/claude-haiku-5-5` 与 `openai/gpt-6-luna` 都在列表里，且都是 **chat**
  （`openai/gpt-6-luna` = `api:"openai-responses"`, `type:"chat"`；另有一个同 id 的
  `api:"openai-decisions"` **classifier** 变体被过滤掉，不出现在 RPC 返回里）。
- **INFERENCE**：`snapshot.available` 是 **chat-only**，与源码一致 ——
  `rpc-mode.js:381-384` → `model-runtime.js:176-183` → `pi-ai/dist/models.js:308-311`
  （`provider.getModels()`，而 `provider.getModels()` 内部按 `isModelType(model,"chat")` 过滤，
  见 `pi-ai/dist/models.js:570`、`core/provider-composer.js:395`）。
  可能被推翻的情形：pi 后续版本把 RPC 改成 `getAllAvailable()`/`getAllModels()`。
- **因此**：本轮「分类器会混在对话模型列表里」的前提**不成立**；2C-C1 的「分类器 · 决策模型」分区
  在当前引擎下**没有数据源、不会渲染**（渲染代码按 `type` 兜底，pi 放开或 models.json/扩展登记
  非 chat 条目时会正确显示为只读）。

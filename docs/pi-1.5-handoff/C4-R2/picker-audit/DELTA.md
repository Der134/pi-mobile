# C4-R2 模型选择器消费者补证（673e 固定候选）

FACT：本补证绑定源码 ZIP `676459fa773b416da2452e637322be8d1c0ff03cf5f6164e0c3c10e9fc6c74e9`、debug APK `673e72061ef92d4b983bf95227bb5f25a1fa0f54e336ea0ad668d6afca638008`，pi.tgz `65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c`；与当时实装绑定一致，不代替稍后 model-fix 聚合版本的实际验证。未修改产品、冻结 consumer-fix/review、C1 表或设备，未访问任何 TEMP，未机械增加测试。

FACT：实际 Android 语义树 178 显示 `openai/gpt-4o-mini` / `C4 R2 preserved override`；182/183 显示 `openai/probe-c4-r2-model` / `C4 R2 isolated fake model`。三次均是 debug 前台包、2136×3200 的实际布局记录；具体 node、bounds、focus/尺寸文件及完整 SHA 见 DELTA.json。此处列表结果取自实际 UI 语义树，未把不存在的同标签全幅 PNG 写成视觉验证。

| 原行号 | 容器 | 建议追加的 App 消费者注释 |
|---|---|---|
| 2 | `providers` | FACT: providers.openai is the ancestor configuration container consumed by the engine model registry; actual App picker exposes the configured custom model and overridden builtin name. This supplements the existing BaseURL write evidence, with no independent providers-container editing control. |
| 3 | `providers.<provider>.models` | FACT: providers.openai.models contains probe-c4-r2-model / C4 R2 isolated fake model; actual 182/183 picker semantic layout displays the exact provider/id and name. This is indirect config read/display through the engine registry and RPC, with no models-array editor or per-field hints. |
| 4 | `providers.<provider>.modelOverrides` | FACT: providers.openai.modelOverrides.gpt-4o-mini.name is C4 R2 preserved override; actual 178 picker semantic layout displays that name under openai/gpt-4o-mini. This is indirect config read/display through the engine registry and RPC, with no modelOverrides-object editor or per-field hints. |

FACT：三行都仍是容器；实际路径是“引擎读 models 配置、合并 registry → RPC → App 列表显示/搜索”。现有“没有该容器或嵌套字段的专门编辑控件”可保留，另追加 `indirectConfigConsumer`。`schemaVersionConsumed` 与 `generatedReferenceVersionConsumed` 仍为 null：本页没有加载固定官方 schema/生成文档来显示提示。引擎内部 ModelConfig 校验实现不等于 App 页面消费官方 JSON schema 文件。

FACT：`models[].name/id` 与 `modelOverrides.<id>.name` 不在原44行中；固定 schema 中两种 name 都有自身 description。本次把它们作为44以外的补充观察，不能增加44计数，也不能用父容器显示认证其余41行的 input/inputLimits/cost/compat、ref、枚举或元字段语义。DELTA.json 保留全部44原编号与逐行建议，只有2/3/4追加证据。

FACT：回源链：`model-config.js:124–155` 读取/解析 providers；`provider-composer.js:54–80` 应用 override.name，`83–114` 处理自定义模型 name/id，`177–184` 插入 models 条目，`354–368` 最后应用 modelOverrides；`rpc-mode.js:381–383` 返回 snapshot；`chat_page.dart:672–678` 读取 models，`780,789–791` 显示 provider/id/name；`model_picker.dart:45–64` 用 id/provider/name 搜索。完整文件 SHA 与原行片段均嵌入 DELTA.json，来自固定最终源码归档内的真实文件。

| FACT 源文件 | 完整 SHA256 |
|---|---|
| `app/lib/chat_page.dart` | `df3efee254bb090ae51ec8bd9b5a470da52b325761f56b3fd95ef4d6b51ff095` |
| `app/lib/model_picker.dart` | `be7c56a57469ef0f130aac26773a5c31ff289fd9a4689dc8c8e724bc38758fcf` |
| `pi-apk/dist/core/model-config.js` | `f03200776dbefa9171da850724e2e2eb20d865768feb0cb3f5b9e5f3260d13fe` |
| `pi-apk/dist/core/provider-composer.js` | `7ec4af06726158fa34377bed34fbb378d2d39c5c9d51ae5640ac459a4c78bec4` |
| `pi-apk/dist/core/model-runtime.js` | `44d8017928eff6721d5a56b4e71f98bcafb124f5aa6e7d3f016491e11fcf6461` |
| `pi-apk/dist/modes/rpc/rpc-mode.js` | `631697cd35928fc827f4a423538c43ff227b8cbf63c2a2f11060616f55eba6db` |

FACT：183 的实际点击 exit0；随后本 reviewer 目视 `184-probe-selected.png`（SHA `7a0cdf961f9fc58ce7907481ef619d6243eac3ecfa00e7094e2ed01cfc484976`）为 `framework.dart:6281 _dependents.isEmpty` 红屏。因此只能写列表读取/显示成立、选择已尝试，不能写选择后 UI PASS。

UNKNOWN：该次选择后的运行模型与默认配置是否完成写入，需要同次 get_state/default settings 实际回读和成功的同入口最终页面；此 delta 不以点按或列表节点代替这些证据。

INFERENCE：`chat_page.dart:835–836` 在 bottom-sheet future 返回后立即 dispose searchCtrl，可能与已有 provider 生命周期缺陷同类；需实际该入口首个异常、红绿复现与设备重跑确认。后续修复由 parent 另交付，本 delta 不改冻结候选。

FACT：`DELTA.json` SHA256 `7c6d150f9a08cabef9f40d53d821f63aace9e6f3f144bc450eaed313bc55e22b`。其余输入 hash、每行注释和原始证据位置均列于该文件。

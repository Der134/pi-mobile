# W0-F：两项遗留的最小补正

日期：2026-11-04，Asia/Singapore。

**FACT**：按派发版v3的隔离与文件归属要求，本任务只创建 `docs/pi-1.5-handoff/W0-F/`。共享原审计未修改，交W6集成人合并；本轮不是引擎、应用或设备测试。

## 输入与版本绑定

| FACT：输入 | 本轮值 / 依据 |
|---|---|
| 根HEAD | `69ec483749f2139a548b6e2de4df968ca04e81b9`；`git rev-parse HEAD`，退出0 |
| pipocket独立HEAD | `7182ed947b97aba909dd39858d0ac0455b53262f`；`git -C pipocket rev-parse HEAD`，退出0 |
| 原审计SHA256 | `e6ce837b0711fcfec33900e3fd3c3b8f49e0cc784444873dac3b5099a1c0ca4a`；与派发版v3、最新复核绑定值相同，无版本漂移需要合并 |
| 官方目标 | `f9a26365568127461c47a07a37dcb42c140a3ac5` / v1.5.0；临时克隆后rev-parse退出0 |
| 现场状态 | 两仓库均有既有未跟踪资料；根还有12条已跟踪修改，pipocket无已跟踪修改；全局ignore访问警告存在，不称工作树干净。开始/结束状态计数、摘要及HEAD见 [state.json](evidence/state.json) |
| 前置读取 | 根AGENTS/PROJECT/TODO沿用本聊天完整阅读并回读相关段；本轮读派发版v3全文、最新复核§2–3、原审计相关探针及引用。没有改App代码或进入ondevice-android |

**FACT**：两份审查记录哈希在收尾状态检查中不变，详见state.json；未将它们的动态断言作为本轮运行结果。

## 两项改动

1. **FACT**：修订版Q-overflow/Q-413改为引用P-Q-C条件，明确非分裂准备结果、非空历史、自动压缩开启、输入/模型/压缩设置先冻结、排除额外重试/阈值压缩/扩展替代与取消。只有前提成立才断言生成2、历史摘要1、前缀摘要0，共3。P-Q-S另列分裂准备结果及两类非空摘要输入，条件成立才用2/1/1=4。未冻结材料保持UNKNOWN，不事后改期望或使用“至少3次”。
2. **FACT**：transcript.ts文字引用及链接范围统一改为230–263；固定文件共263行，resolveTranscriptTools函数252–263。仅ai-033的固定实现链接改变，原矩阵编号、changelog原文及来源、Breaking列不变。

**FACT**：回源依据为 [compaction.ts:980–1037](https://github.com/earendil-works/pi/blob/f9a26365568127461c47a07a37dcb42c140a3ac5/packages/coding-agent/src/core/compaction/compaction.ts#L980-L1037)、[请求前检查](https://github.com/earendil-works/pi/blob/f9a26365568127461c47a07a37dcb42c140a3ac5/packages/coding-agent/src/core/agent-session.ts#L1947-L1953)、[扩展替代分支](https://github.com/earendil-works/pi/blob/f9a26365568127461c47a07a37dcb42c140a3ac5/packages/coding-agent/src/core/agent-session.ts#L3178-L3249)与 [transcript.ts](https://github.com/earendil-works/pi/blob/f9a26365568127461c47a07a37dcb42c140a3ac5/packages/ai/src/utils/transcript.ts#L230-L263)。实际读取的行号、文件总行数与文件哈希保存在 [source-lines.txt](evidence/source-lines.txt)。

## 操作、检查与结果

| 步骤 | 操作与输入版本 | 实际命令 / 退出码 | 证据与结果 |
|---|---|---|---|
| 绑定 | 原审计与两审查记录、根/pipocket现场 | `Get-FileHash`、`Get-Content`、`rg`、两仓库`git rev-parse HEAD`/`git status --porcelain=v1 -uall`；均退出0 | 原审计符合输入哈希；状态基线及结束复核见state.json；只读输出不含凭证 |
| 回源 | 官方v1.5.0 | `git clone --depth 1 --branch v1.5.0 https://github.com/earendil-works/pi.git <本轮系统临时目录>/upstream`；退出0；单命令`git -c safe.directory=<精确临时副本> -C <副本> rev-parse HEAD`退出0 | 目标提交符合绑定值；仅临时读取，不改全局Git设置；源码证据见source-lines.txt |
| 隔离修订 | 绑定的原审计临时副本 | `python <本轮系统临时目录>/build.py`；退出0；随后仅修补补丁生成的行尾比较 | 修订版维持CRLF行尾。初次补丁因内存文本换行比较膨胀，检查后用前后实际字节重生成71行补丁；没有写共享原报告 |
| 原文及引用 | 固定11包changelog、原副本、修订版 | `python docs/pi-1.5-handoff/W0-F/check.py <固定官方副本> <原审计副本>`；两次运行均退出0 | [check.json](evidence/check.json)：377来源覆盖、377唯一编号、377组来源列保持；唯一矩阵变化ai-033；443处带行号固定链接检查，越界0；不是重做矩阵分类 |
| 补丁可应用性 | 共享原审计仍为绑定哈希 | `git apply --check docs/pi-1.5-handoff/W0-F/W0-F.patch`；退出0 | [patch-check.json](evidence/patch-check.json)；只检查，未应用 |
| 范围复核 | 两仓库及两审查记录 | Python标准库读取哈希、调用两仓库status并比较既有条目；退出0 | state.json：排除本任务目录后，既有状态丢失0、额外新增0；共享原审计和两审查记录哈希不变。这是该次采样结果，不排除其后并发工作 |

**FACT**：源码与引用检查未安装目标依赖、未调用模型、未操作设备、未构建、未提交。检查输出没有设备或真实服务PASS。

**FACT**：清理本轮系统临时副本的 `Remove-Item -LiteralPath` 命令退出0，复读 `remaining=false`；见 [cleanup.json](evidence/cleanup.json)。工作区文件未删除；交接校验值见 [SHA256.json](SHA256.json)。

## W6合并输入

- [修订版审计](pi-1.3-to-1.5-audit-2026-11-04.md)，SHA256：`3f8c932cdf45a7a78f8fd15e2372a26e03ad89a50dfcfead911251e8d56205ee`。
- [最小补丁](W0-F.patch)：只针对共享 `docs/pi-1.3-to-1.5-audit-2026-11-04.md`；71行。修订内容及边界在补丁中可直接查看。
- [检查脚本](check.py)及evidence/：用于复跑原文覆盖、编号和带行号引用检查；需重新取得固定官方副本和绑定原审计副本，不依赖已删除的临时目录。

合并步骤：先核对共享原报告仍为绑定哈希；相符时重新运行补丁检查，再由W6应用并复核产物哈希。若共享报告变化，先比较其差异，保留他人改动，重新绑定并合并这两项；不得用本修订版整文件覆盖未知修改。

## 动态遗留与下一步

**UNKNOWN**：未固定可执行的授权会话副本、模型/精确压缩参数、受控响应与usage、实际prepareCompaction投影及扩展清单。W4须先补齐并登记哈希，再分别执行Q-overflow和Q-413；若纳入分裂覆盖，另准备P-Q-S材料。必须计数生成/历史摘要/前缀摘要三类实际请求，记录额外尝试与压缩事件；条件不成立时不得套用总数3或4。

**UNKNOWN**：实装扩展消费者、目标Android运行、真实服务与设备回归仍需W1/W3/W4/W6证据。本任务不要求代跑；手机/平板安装授权没有改变W0-F只修文档的范围。

**INFERENCE**：两项文档遗留可按上述静态证据交W6合并；不能据此宣布运行兼容。可复用教训是精确计数必须先绑定压缩准备与控制流，引用校验必须检查行范围。现有AGENTS回源和事实分类规则足以覆盖，无需新增永久规则；若实际运行与固定源码推导不同，应重新检查前提而非改宽计数。

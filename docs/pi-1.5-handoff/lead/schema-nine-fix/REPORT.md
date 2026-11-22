# schema-001：九个原反例的实现与验证

## 结论

**FACT**：按用户“全部 9 项”“你直接修复”的要求，已直接修改固定官方源码、构建并替换实际候选引擎里的 pi-schema。不是仅写派发提示词。原 0–8 的 expected 均未修改；九项现在全部符合原预期。依据：baseline-suite.json、fixed-suite.json、runtime-suite.json 的 watched 九项及 source-changes.json。

**FACT**：新资产是 **pi 1.5.0 / assetVersion 14 / pipocket-schema-nine-20261105**；pi-schema package.json 保留上游版本号，包内 pipocket-patch.json 明确标识本地修改及每个构建文件哈希。它不是官方新发布，也不能继续声称修改后的 pi-schema 与原 npm integrity 相同。依据：provenance.json、runtime-package-changes.json、asset-verification.json。

**FACT**：本轮未覆盖共享 pipocket 的产品文件、未操作真实设备、未发起真实计费模型请求；修复已实际落入可交付的源码补丁和候选运行资产。原 W3 和 C1-R5 归档保持原样。最终 App 与设备闭环仍由现有集成行承担。

## 输入和实现

**FACT**：源码固定到官方提交 `f9a26365568127461c47a07a37dcb42c140a3ac5`，取自 C1-R4/archives/pi-official.tgz（SHA256 `1015146ce05a9219a0256861013633b10609668c6d14187fc8f47f540befaea3`）。运行基线固定到 W3 原 pi.tgz（SHA256 `65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c`）。只安装原锁已有的构建/测试依赖；未增加第三方运行依赖。依据：npm-ci.json、source-changes.json、provenance.json、独立审核清单。

| 原反例 | FACT：修改与边界 |
|---|---|
| 0、8 跨 draft | Resolver 为各资源保存 draft 与所属资源；已注册 meta-schema 可沿其 $schema 识别 draft。普通编译、错误解释、注释分支和三个 coerce 入口使用相同资源规则。根 options.draft 的优先级保留。|
| 1、2 format | 已注册 2020-12 meta-schema 声明 format-assertion 时启用内置格式检查；true/false 两例均按官方套件的原预期执行；显式 formats 条目覆盖对应内置条目。|
| 3 vocabulary | 缺 validation vocabulary 的 2020-12 资源只停用该词汇表的断言，仍执行 applicator；优化、错误解释及 coercion 同步使用投影，不修改输入 schema。其他 draft 不被 2020 URI 误停校验。|
| 4–7 content | draft 7 增加严格 base64、JSON 及 base64→UTF-8→JSON 校验；非字符串、未知编码和后续 draft 按限定语义处理。实现不依赖 Buffer、eval 或 Function。|

**FACT**：合并时额外修正了实际复现的资源交互缺陷：draft 7 经 annotating 分支时误执行 ref 兄弟/后续 draft 关键词、2019-09 误执行 dynamicRef、停用 const 后错误解释仍按 tag 选错字段、跨 draft 注册 meta 的识别，以及 2019 vocabulary 被当成 2020 而漏拒。新增 resource-policies.test.ts 和 content.test.ts 保留回归；独立红记录未覆盖。依据：source-changes.json、证据子目录各审核结果。

**FACT**：源码补丁仅 11 个文件：8 个实现/说明文件及 3 个测试文件；fixtures 和 expected 数据没有变化。旧 conformance.test.ts 的九项 it.fails 包装在修复后移除，并统一 Windows 路径分隔符。依据：schema-nine.patch、source-changes.json。

## 验证

| FACT：检查 | 实际结果与来源 |
|---|---|
| 未修复的固定基线 | 4,213 输入，9 项差异，check/errors 分歧 0；baseline-suite.json |
| 修复后的源码 | 4,213/4,213，九项全部符合 expected，分歧 0；fixed-suite.json |
| 完整 Vitest | 8,732 通过、17 跳过，退出 0；vitest.stdout、vitest-command.json |
| 严格 TypeScript 源构建 | 退出 0；build-command.json；产物在 schema-dist.zip |
| 实际精简运行包 | 4,213/4,213，分歧 0；禁用字符串代码生成；runtime-suite.json、runtime-commands.json |
| 实际 pi-ai 和 Agent | 11 次直接校验、11 次 Agent 循环、22 次本地 faux 响应；无效工具不执行，有效工具恰执行一次，保留旧整数 coercion；runtime-result.json |
| 实际 CLI | 隔离用户目录下 --version 为 1.5.0、退出 0；engine-version.stdout、runtime-commands.json |
| 补丁可应用性 | 原版上 check/apply 均退出 0，11 文件逐字节匹配；runtime-commands.json、source-changes.json |
| 独立审核 | crossdraft 22/22；content/资源/隔离环境 55/55；vocabulary 合并复核 28 项断言；均绑定最终源文件哈希 |
| 归档资产 | 6,421 文件往返匹配；包外 6,371 文件不变；双次读取包 SHA 一致；asset-verification.json |
| 真实 Dart 安装器 | 原资产 13 → 新资产 14 两次安装成功；错版本判断为 false，合成 pi-home 字节不变；安装后包内 50 文件、其中 45 JS 与 provenance 全匹配；asset-install/COMMAND.json、DART-INSTALL.json、INSTALLED-VERIFICATION.json |

**FACT**：runtime-result.json 的 faux 路径拦截 fetch，记录请求数 0；这不等于所有 CLI 导入或任意第三方扩展已经做过网络审计，也不代表真实供应商已验证。

**FACT**：首次未经修正的官方 Windows Vitest 为 936 失败，原因是文件名使用反斜杠，format 选项及已知差异匹配没有命中；它不是 936 个产品规范缺陷。统一路径后的独立基线实际仍为原 9 项。首次补丁应用还受全局 autocrlf 影响，check/apply 虽退出 0，文件字节却改变；改用 `git -c core.autocrlf=false apply` 后，逐字节检查通过。原输出保留在 baseline-vitest.*、harness-first-baseline-*、patch-crlf-commands.json 及 source-patch-*。

## 资产与状态

**FACT**：pi.tgz 为 **15,043,854 B**，SHA256 **`b1d98f425c34cae3787c32bfb82c9cf57b3c1071971771949512e9b8661c6801`**。只变化 pi-schema 包内 9 个运行路径，包括新增 content.js、policies.js 和 provenance；包内 41 路径、包外 6,371 路径保持字节不变。gzip 重新装配，因此压缩字节数不能被当成单个模块的体积增减。依据：asset-verification.json、runtime-package-changes.json。

**FACT**：新候选的 134 行本地表为 **122 本地 / 10 部分 / 2 未知**；只将 schema-001 从部分改为本地满足，owner=C1、原编号与原文不变。原 C1-R5 表仍是其历史的 121/11/2。依据：STATUS-UPDATE.json、COVERAGE-ROWS-candidate14.json、OPEN-ITEMS-candidate14.json。

**UNKNOWN**：新资产的最终 APK、手机、平板、真实供应商及动态 MCP 消费组合尚缺同一候选的运行证据；不能把本地状态计入设备验收。pi-ai 现有入口不暴露 compile 的外部 schemas 注册表；本轮没有给它虚构这个能力。注册 meta 的三例已在实际打包的 pi-schema 入口携完整注册表验证。

**UNKNOWN**：完整 2019-09、任意自定义 vocabulary、真实浏览器/Cloudflare 均不在本次通过声明内；需要各自完整套件或实际平台证据。已知同一 JavaScript subschema 对象跨不同 draft 资源复用的旧对象身份缓存限制仍存在；JSON 资源树无此共享对象身份，README 已明确需逐资源克隆。

## 交接与复盘

按 README.md 的五步将二进制资产与清单成对叠到最终冻结组合；原 W3 13、其他宿主补丁及其他 worker 的候选都保持原样。恢复包的 assetVersion 要高于实际安装值，本候选对应至少 15，不沿用旧 14 恢复探针。

**INFERENCE**：本轮支持关闭 schema-001 的本地九项差异条件；新反例、最终资产身份不一致或候选集成失败可推翻相应结论。它不关闭 C1 整体、C2、C3 或设备发布条件。

**FACT**：复盘已覆盖路径分隔符、逐字节归档和来源绑定；现有 AGENTS §5.3/§5.5 已要求这些检查，本轮不新增永久规则，不修改受保护的功能手册。当前轮临时目录及交付最终核验另记 CLEANUP.json、FINAL-VERIFY.json；旧审批拒绝目录未触碰。

**FACT**：schema 修复与此前 C3 v2 独立审核新建的两个临时根均已删除并复读不存在；归档后的源码、产物和日志仍在本交付及对应 C3 审核目录。没有重试删除以前被拒绝的目录。依据：CLEANUP.json、cleanup-targets.json。

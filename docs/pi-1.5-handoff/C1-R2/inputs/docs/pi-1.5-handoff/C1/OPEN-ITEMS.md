# C1-v1 开放项与关闭条件

**UNKNOWN**：以下条件未由本轮证据全部满足，不能作正式通过。详细原文逐行见COVERAGE-ROWS.md。

- **UNKNOWN P-E.1**：Android弹层/停止清pending/status/widget仍需C3；不由模块导入证明 证据入口：W4-RAW-RECHECK.json; f-v2/result.json。
- **UNKNOWN P-E.2**：Static/TSchema类型兼容未编译；固定APK无该d.ts且未带TypeScript，需固定上游工作区类型检查 证据入口：f-v2/named-130.json; f-v2/named-150.json; f-v2/sdk-view.json; e-independent/result.json。
- **UNKNOWN P-C/F.5**：需App SettingsManager真实改一项全局暴露、复读保留字段及项目原始hash；本轮未把启动只读不变冒充写回验证 证据入口：c-v3/config-preserved.json; c-http/config-preserved.json; logs/logic-final.stdout。
- **UNKNOWN P-F.1**：引擎普通/BOM读取已覆盖；App统一SettingsManager真实读改写尚未执行，需改全局一项并保留未知键及项目hash；项目models仅为只读哨兵，不声称被引擎支持。 证据入口：W4-RAW-RECHECK.json; c-http/; f-config/plain.json; f-config/bom.json。
- **UNKNOWN P-I.2**：App6MiB限制/回显仅一条/输出放大可见仍需设备；本地响应不证明真实识图 证据入口：i/read-image.json; i/image-*.json; q-image/; c-classifier-v4/。
- **UNKNOWN Q-error.1**：5242880 bytes数值样本未另跑；本地传输不能证明厂商网络 证据入口：q-errors/; q-more/q-numeric-id.json。
- **UNKNOWN Q-error.2**：计数token=2、model=1；实际OAuth外部授权未覆盖 证据入口：q-vertex/result.json; scripts/q-vertex.mjs。
- **UNKNOWN Q-other**：逐行执行指定适配器真实complete/stream/classify；固定合法响应/精确发送次数，再回填各行；本轮不宣称全部兼容 证据入口：COVERAGE-ROWS.json; COVERAGE-ROWS.md。
- **UNKNOWN Android**：C3独立构建含稳定基线+C1的候选；启动断言包名/截图尺寸，逐次dump后点按，覆盖部分结果/终态/待请求清理；正式安装归W6-A 证据入口：logs/emu-node-version-libs.stderr; logs/emu-guest-linker-env.stderr; android-screen-metadata.json; logs/own-emulator-stop.command.json。

- **FACT 清理受阻**：本轮临时根仍存在；自动审批拒绝删除，原因`blocked by policy`。**UNKNOWN 关闭条件**：需在允许该删除操作的环境中，由使用者或获准流程仅清理CLEANUP.json中的确切路径并复读不存在；不得触及其他worker目录。

## leader 补齐的开放项（2026-11-05）

- **UNKNOWN P-C.4**：真实 MCP OAuth 端到端仍未验证；需已授权真实服务 URL/metadata、账户同意、实际回调与 token 访问受保护工具。依据 COVERAGE.md 的 P-C.4；oauth/ 受控传输不能替代外部授权。
- **UNKNOWN P-I.1**：自然照片特征与各转码透明度边界仍未证明；需公开授权自然照片和透明样本、真实编码/解码及对应 MIME/尺寸/alpha 断言。依据 COVERAGE.md 的 P-I.1；合成渐变和单项 PNG RGBA 结果不能覆盖全部范围。
- **FACT**：逐行表当前为25行 FACT_PARTIAL、109行 UNKNOWN；部分覆盖不等于整行关闭。leader独立复核与下一轮要求见 [C1复核](../lead/C1-review/REVIEW.md)和[续做提示词](../lead/C1-review/C1-CONTINUE.md)。

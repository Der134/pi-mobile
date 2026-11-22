# schema 九项修复：直接交付

**FACT**：用户指定的原反例 0–8 已全部修复；源码及实际运行包均完成验证。交付是 **pi 1.5.0 的本地修订候选 / assetVersion 14**，不是新的官方版本或已发布 APK。详见 [REPORT.md](REPORT.md)。

| FACT：交付 | 用途 |
|---|---|
| [schema-nine.patch](schema-nine.patch) | 对固定官方源码的 11 文件补丁；包含实现、测试及失效说明修正 |
| [source-overlay.zip](source-overlay.zip) | 补丁后的源文件，便于逐字节核对 |
| [schema-dist.zip](schema-dist.zip) | TypeScript 实际构建产物；完整开发产物，非移动运行包裁剪清单 |
| [pi.tgz](candidate/app/assets/engine/pi.tgz) | 已把修复打入的实际候选引擎资产 |
| [engine_manifest.json](candidate/app/assets/engine/engine_manifest.json) | assetVersion 14 / pi 1.5.0 |
| [W3-to-schema.patch](W3-to-schema.patch) | W3 的 13 → 14 清单变更；不能替代二进制资产复制 |
| [provenance.json](provenance.json) | 官方提交、补丁及构建文件身份；运行包内另有 pipocket-patch.json |
| [STATUS-UPDATE.json](STATUS-UPDATE.json) | 仅新候选的 schema-001 本地关闭；原 C1-R5 归档不改 |

**FACT**：源码和精简运行包各自 4,213 个官方输入全部符合原 expected，错误解释无分歧；完整 Vitest 为 8,732 通过、17 跳过；严格源构建退出 0；实际打包的 pi-ai 校验器及 Agent 循环 11 组通过。证据：[源码](fixed-suite.json)、[运行包](runtime-suite.json)、[完整测试](vitest.stdout)、[构建](build-command.json)、[真实消费者](runtime-result.json)。

**FACT**：pi.tgz 为 15,043,854 B，SHA256 `b1d98f425c34cae3787c32bfb82c9cf57b3c1071971771949512e9b8661c6801`；6,421 个文件往返哈希一致，只有 pi-schema 包内 9 个路径变化，包外 6,371 个文件不变。依据：[资产核验](asset-verification.json)。

**FACT**：真实 Dart 安装器完成原 13 → 新 14；两轮标记正确、合成 pi-home 内容不变、安装后 50 个包文件与资产一致。依据：[安装证据](asset-install/INSTALLED-VERIFICATION.json)。这是 Windows 隔离安装，不是 Android 装机。

集成到最终候选时：

1. 保留 W3 → W4 v2 → C1 / C3 等已经冻结的宿主补丁组合；本补丁不替代这些工作。
2. 对照 W3 原资产 SHA256 `65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c` 与原清单 13/1.5.0；不匹配时先核对并发候选，避免覆盖别人的新资产。
3. 将本目录 candidate 下的 pi.tgz 和 engine_manifest.json 成对放入最终候选。npm.tgz、原生库及其余包不替换。
4. 将最终源码、APK、安装标记、pi-schema/pipocket-patch.json 绑定到同一份资产 SHA；继续原有手机、平板及最终包检查。
5. 恢复包的 assetVersion 必须高于实际安装候选；相对本候选至少为 15，还需同签名和更高 versionCode。旧 14/1.3.0 事务探针不能直接当恢复包。

**UNKNOWN**：最终 APK 与手机、平板组合尚缺本候选安装/运行证据；本交付不关闭这些设备行。固定原上游资产保持原样，共享 App 未被本轮覆盖。

复跑见 [REPRODUCE.md](REPRODUCE.md)。

**FACT**：本轮临时根已清理并复读不存在；最终交付哈希与归档检查见 [FINAL-VERIFY.json](FINAL-VERIFY.json)。

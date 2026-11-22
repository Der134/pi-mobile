# 诊断叶子保真修订候选

**FACT：当前交付仅为诊断源码候选，未编 APK、未上机。** 原 C3 `81b593…` APK 也没有在其交付记录中取得设备验证；不得套用 `db5ff80a…` 的实机生命周期结果。

**FACT**：唯一当前入口是 [diagnostic-leaf-fix.patch](diagnostic-leaf-fix.patch) 和 [variant-files](variant-files/)，SHA/基线见 [variant-delivery.json](variant-delivery.json)。补丁基于已发布 trace-structured（EngineService `8fec6601…` + EngineLog `91889caa…`），用于该诊断组合；共享 App 和正常 v2 冻结源未修改。

**FACT**：最终27项功能对照通过，其中11项 legacy redactLine 输出逐字相同；缺闭引号的 plain/escaped 片段，30/60/100/1000个连续反斜杠，共8个子进程均在2秒上限内退出0，实际方法约1.3–2.9毫秒。完整转义 JSON 凭证值仍遮盖，非敏感引号/路径/空白保持。依据：[功能结果](variant-linear-proposal-green-result.json)、[有界片段结果](boundary-linear-proposal-results.json)。这些是有限输入，不是任意分块流隐私保证。

**FACT**：首稿27项通过后，又发现其 escaped 值正则在60/100斜杠无闭引号输入上超时；首稿不作为当前候选。旧补丁、源文件、元数据与原红绿证据已按字节归档至 [history-before-boundary-fix](history-before-boundary-fix/)。最终仅将该值匹配改为互斥分支，补丁检查/应用和两份纯 Dart analyze 均退出0，见 [variant-linear-delivery.json](variant-linear-delivery.json)。

**UNKNOWN**：最终候选尚需 leader 在完整独立 App 组合验证实际 EngineService/Flutter 检查；如需诊断 APK，须另行构建、固定新哈希后验证。large 主包卡住的原因仍不能由本诊断修订单独关闭。

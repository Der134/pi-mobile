# trace-structured 独立审核

**FACT**：审核对象是新诊断 APK `81b593417399b233c5cc253fa5bbffcdf1eb66c8d59d42ef5408dd51212f9bb5`，不是此前实机采集使用的 `db5ff80a…`。本轮未访问设备、ADB、任何 auth 文件或未脱敏历史追踪；未修改产品。依据：artifact-verification.json、本轮命令。

**FACT**：交付 APK 独立重算 SHA256 与两次交付记录、apk-binding.json 和 artifact-audit.json 一致；ZIP CRC 检查通过。包内引擎仍是 W3 assetVersion13/pi1.5.0，pi.tgz SHA256 `65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c`。frozen.json 及 source-before.json 绑定仅 engine_service.dart 和新诊断测试两文件，补丁/测试 SHA 对应；284项镜像逐文件匹配是已回源的记录，本轮未再读旧临时根中的镜像。依据：artifact-verification.json。

**FACT**：原 red.log 是真实的 JSON 解析失败：旧诊断对整帧调用 EngineLog.redactLine，先解除嵌套字符串的转义，引起外层 JSON 无效。测试在读取诊断行时已失败，尚未走到三类假凭证断言。因此不能称其为“三类凭证泄露红例”。green.log 的同一测试通过，覆盖了实际 success 风格 delta 和三类假凭证全文消失。依据：trace-structured/red.log、green.log、trace_structured_test.dart。

**FACT — MAJOR，诊断专用**：新递归包装仍未保证非敏感工具参数片段保真。已从发布的 trace-structured.patch 原样提取 `_c3RedactFrame`，引用冻结的真实 EngineLog，纯 Dart 运行退出0：合法 JSON delta 含普通转义引号和 Windows 路径时，输入52字符→输出50字符，输入内层 JSON 可解析，输出内层 JSON 不可解析；外层帧仍可解析。另有不完整引号片段的反斜杠被删。依据：probe.dart、run-probe.py、COMMAND.json、probe-result.json。

**FACT**：根因在叶子字符串仍调用 `EngineLog.redactLine`；该函数首先执行 `replaceAll(r'\"', '"')`，因此日志的 delta 可与真实收到的 delta 不同。当前简单 success delta30字符原样保留，不能覆盖转义字符串边界。有效 JSON 的无敏感空白也会被重新编码（16→13字符），语义仍可相同，但非敏感字节不相同。依据：冻结 engine_log.dart:137起、probe-result.json。

**FACT**：独立纯 Dart 检查中，假 sk token、Bearer 和 api_key 全值均消失。普通参数 `{"key":"node_modules/parser"}` 也会被替换为 `***`；这是当前宽泛字段名策略造成的可复现误伤，本报告将其列为诊断保真边界，不据此扩展安全承诺或新建与任务无关的漏洞。依据：probe-result.json。

**INFERENCE**：该问题会削弱用诊断日志重放复杂工具参数来定位 large 的可靠性；它不证明主包引擎或 UI 本身会修改参数。建议先修诊断的叶子字符串处理并加入合法转义/分片保真回归，再用新诊断采集故障现场。只要反例被真实实现修正并复跑，本项即可关闭。

**UNKNOWN**：新 APK 尚缺自身的实机安装和生命周期证据；artifact-audit.json 与 frozen.json 都写明未设备验证。此前 db5ff80a 的 SIGTERM/143/writer-close 实机结果不能归到本新包，且同步记录的时序影响仍须保留。

## 直接修订的诊断源码候选（首稿历史）

**FACT**：按 leader 后续指令，已在本轮临时根的独立 variant 修改两文件，未改共享 App、冻结 v2 或 C3 原交付。新增 EngineLog.redactText 只做既有文本规则的脱敏，不全局反转义、不解析/重编码 JSON；共用原正则主体，旧 redactLine 仍使用原边界。新入口另用片段安全的 JSON 凭证值/Bearer 边界，保留引号及分隔符；诊断 `_c3RedactFrame` 的叶子和非 JSON 回退都接到新入口。依据：diagnostic-leaf-fix.patch、variant-files/、variant-delivery.json。

**FACT**：27 项原样对照，旧 helper 8 项失败、退出1，首稿0失败、退出0。覆盖普通 delta、转义引号/路径、空白、片段、转义斜杠、三类假凭证、凭证值本身带转义、一次转义 JSON、Bearer 闭引号及普通 key 保守遮盖；11 个旧 redactLine 输出逐字相同。EngineLog 与探针的纯 Dart analyze 均退出0。此首稿随后被有界片段反例推翻，现按字节保存在 history-before-boundary-fix；不能因27项通过而继续使用。依据：variant-boundary-red-result.json、history-before-boundary-fix/variant-boundary-green-result.json、相应 command/stdout。

**FACT**：补丁基于已发布 trace-structured EngineService SHA `8fec6601b7084a963e8c66726eaf7ec82d7dbe38a2cf81a5845811ac32411b1e` 和冻结 EngineLog SHA `91889caa139b5d28935cb0c4a073bc00a4b82118ae916ff8d3f5ed2fcf3bf80d`。独立副本上 check/apply 均退出0、应用后两文件逐字节匹配；原行尾分别保持 CRLF/LF。EngineLog 新增19行，EngineService仅两个调用点变更。依据：variant-delivery.json、diagnostic-leaf-fix.patch。

**UNKNOWN**：该修订仅为诊断源码候选，尚未构建或上机，因此原81b593…APK仍是原诊断包；也不继承旧包实机结果。需要 leader 合入独立诊断组合，运行实际 EngineService/Flutter 检查，再按新 APK 自身身份验证。凭证恰跨两个独立帧分开、且无可识别字段或前缀的任意文本不在本入口保证范围；仍保留既有 URL/标识符的保守遮盖规则，不声称所有日志内容可逐字重放。

## 有界片段修订（当前源码候选）

**FACT**：首稿 escaped JSON 值正则存在重叠分支。无终止引号的字段后接连续反斜杠，30个约12毫秒，60和100个都触发独立子进程2秒上限。原证据保存在 boundary-results.json 与 history-before-boundary-fix；没有以延长超时处理。依据：boundary-probe.dart、run-boundaries.py。

**FACT**：最终只将该值匹配替换成按首字符/第二字符互斥的分支。原27功能用例全部通过，11项旧 redactLine 输出不变；plain/escaped、30/60/100/1000斜杠共8子进程全部退出0，方法约1.3–2.9毫秒。补丁 check/apply字节一致、两份纯 Dart analyze退出0。依据：variant-linear-proposal-green-result.json、boundary-linear-proposal-results.json、variant-delivery.json。

**FACT**：当前顶层 diagnostic-leaf-fix.patch SHA256 为 `7c1d0e4be49e12812bf9e4ce98f41ac4b21052215ed57af1c88cc6ddae1cc4ab`；当前 variant-files 的 EngineLog SHA256 为 `7d3dc6b25bc2d45e12656496bf4064c39aa8bfcf51d2ac324acc57b0e40abf62`，EngineService 为 `d625961795634582c8c89f01dd12857f68404ebd645f90c3418f83f638137d61`。旧首稿补丁、两文件和元数据已逐字节归档。依据：variant-delivery.json、history-before-boundary-fix/SHA256.json。

**UNKNOWN**：有限长度反例复跑不代表所有输入的形式复杂度证明；当前仅支持已测边界和代码分支审核。完整 App 集成、诊断 APK及设备验证仍须独立完成，不将此修订当成 large 主包缺陷已关闭。

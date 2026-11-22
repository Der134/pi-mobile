# C3 最新交付：归档、绑定与脱敏独立复核

**FACT**：本次只读取固定的 source、主 APK、safe 诊断 APK、已列明的镜像/拉回 APK 与 safe 追踪；未读取 `trace-life/`、`trace-v2/` 未脱敏追踪，没有设备命令、共享产品修改或既有临时目录删除。来源：本目录复核脚本与各结果 JSON。

## 归档与实际字节

| FACT：对象 | 独立重算结果 |
|---|---|
| source | 600 成员，358,422,193 B，SHA256 `9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c` |
| 主 APK | 641 成员，123,067,255 B，SHA256 `c4e7e9683596b140eb8c998a3e3a2b2f3b711a3d49db97010c05e2b52ec88cc6` |
| safe 诊断 APK | 641 成员，123,069,839 B，SHA256 `db5ff80aa0ca9181f7efd54bfdd85d661b21f887815583bc94ce55075777d36d` |

**FACT**：三项均双次读取 SHA 一致、ZIP CRC 无坏成员；两份构建镜像与五份既有设备拉回 base.apk 也实际重新读取，全部匹配相应候选。此处重新核对的是已存文件，不是重新访问设备。主包与 safe 包内 pi.tgz 均为 `65fb4a06…baf8b8c`，清单 13/1.5.0；未含 leader 另交的 schema 资产14。来源：ARTIFACT-CHECK.json、audit_artifacts.py。

## safe 诊断实现与验证

**FACT**：trace-safe.patch 的 raw 字段先经过 `EngineLog.redactLine`，再进入外层 `jsonEncode` 与同步追加写入。独立在新临时根应用官方交付的 apply_trace_safe.py，退出0，目标 engine_service.dart 逐字节 SHA为 `1da70e812e58132742bfd66bd21dad78b0da022e5d209d6e4c987293ea3aafa7`，符合冻结记录。来源：safe-patch.stdout、redaction-commands.json、REDACTION-BINDING.json。

**FACT**：以冻结 source ZIP 中的真实 EngineLog 独立执行12个合成用例，全部通过：sk 家族、Bearer、六种 JSON 字段形式、嵌套列表、JSON 字符串和转义 JSON；普通文字与图像 payload 保真。未使用实际凭证，未调用导出方法或访问任何 auth 文件。来源：redaction_probe.dart、REDACTION-CHECK.json、redaction.stdout。

**FACT**：C3 原先的 corrected selftest 在实际服务入口注入三类假凭证并检查追踪文件，日志为1项通过、exit0；本次12项是另外的纯 Dart 红线检查，不能写成重跑了整套 Flutter 服务测试。来源：C3-R4/trace-life-safe/trace_redaction_selftest.dart、redaction-corrected.log/.exit 与本目录 redaction-commands.json。

**FACT**：只对白名单 safe 追踪作摘要，共181行、2,608,741 B；generation1/PID23441 在12:52:29依次记录 SIGTERM sent=true、process-exit code143、writer-close-begin、writer-close-ok。只输出这些白名单字段，没有复制或输出 raw frame。来源：SAFE-TRACE-SUMMARY.json、summarize_safe_trace.py。

**FACT**：固定三类语法残留扫描为0；该实际追踪中 JSON 凭证字段出现数本身也是0，因此 JSON 字段脱敏覆盖的证据来自合成测试，不能由本追踪的零残留扩大证明。来源：SAFE-TRACE-SUMMARY.json 的 scan 与 REDACTION-CHECK.json。

**FACT**：对 C3 新交的 trace-json-validation.json 再次回源逐行复核：181条外层 JSON 均可解析，129条 line 中123条 raw 可解析、6条 raw 不再是合法 JSON；6条均含 toolcall_delta 类型。signal、process-exit、writer-close-begin、writer-close-ok 四条 raw 各自可解析，记录与既有生命周期白名单一致。独立结果只保存行号、类别和解析错误位置，没有输出 raw 内容。来源：RAW-JSON-CHECK.json、SAFE-TRACE-SUMMARY.json 的 rawJsonValidation。

**INFERENCE**：该 safe 追踪在本轮只接收为生命周期观察材料，不能作为完整协议重放或完整 ID 归并输入。依据是6条诊断 raw 的结构失真；外层 JSON 可解析、脱敏通过及四条生命周期 raw 有效，均不能补足这6条协议内容。需要保留结构的安全追踪及独立全帧解析/重放验证，才可扩大用途。

**UNKNOWN**：这些落盘诊断 raw 的失真并不直接证明 App 收到了非法原帧或产品归并出错；缺少未受诊断文本转换影响的相同主包输入与执行证据。本次不据此归因 App 故障或修改产品。

## 结论和边界

**INFERENCE**：在本次归档身份、补丁可复现性与三类脱敏的限定范围内，未发现新 MAJOR/BLOCKER；上述协议重放用途明确不接受。依据是归档和7份镜像/拉回文件的实际字节、独立补丁应用和12项合成验证；后续发现错包、字节漂移或漏脱敏输入可推翻相应结论。

**UNKNOWN**：主包自身的 writer close、全部后代退出和大调用未完成原因仍未由这些诊断证据关闭。同步写入可改变时序，safe 包 hash 与主包不同；需同一主包的可归因运行证据。平板关键交互、前后台委派和其余 C3 矩阵行仍按原缺项处理。

**FACT**：新建的唯一审查临时根仅用于两份冻结源码与纯 Dart 测试，路径记在 temporary-root.json，交由 leader 统一收尾；没有尝试删除该目录或任何先前拒绝目录。本任务只新增本目录审查文件，没有修改 C3 原报告、原归档或产品。

# C4-R2 模型选择器生命周期修复（中间候选）

FACT：实际673e供应商修复包的 `../tablet/178-model-picker.json` 显示 `modelOverrides` 覆盖名，`182-probe-model-option.json` 显示配置自定义模型；183点击该条目后，184原图为 `framework.dart:6281 _dependents.isEmpty` 红屏。列表读取与选择后UI结果分别成立，未把红屏记为选择成功。44路径补证只影响容器2/3/4，具体见冻结 `../picker-audit/DELTA.*`。

FACT：原 `_pickModel` 为实际 ChatPage 的现有入口（`chat_page.before.dart:665–837`），搜索控制器在 bottomsheet 的返回 future 后于 finally 立即 dispose。测试使用原 ChatPage、原 EngineService/SessionManager 单例和原 SettingsManager；未在产品中添加注入、功能或抽象。测试平台通道、启动marker及本地 Node JSONL 响应为明确自产隔离边界，模型列表值来自本轮实际 UI；它不认证上游引擎 registry 或模型网络功能。普通 prompt 在 fixture 中直接拒绝。

FACT：完整实际组件的修前输出首先出现 `A TextEditingController was used after being disposed`，随后同一 `_dependents.isEmpty` 断言，`before-command.json` exit1。最小产品补丁保存实际 `ModalRoute<void>`，等其 `completed` 后进入原 finally 释放 searchCtrl；保存/选择与 SettingsManager 语义均未改。修后同入口 exit0（`after*`）；最终测试去掉一条多余 import 后，模型选择一例和供应商保存/清除两例在同一份源码重跑，3/3 exit0，10.546秒（`aggregate-widget*`）。

FACT：最终 analyze stdout `No issues found!`、exit0。初轮 analyze exit0但含1条 unnecessary_import info，曾被误报为零问题；构建前文本门正确拦住，删除本次新增测试的多余 import 后复跑。初轮输出保留 `harness-first-analyze*`，不拿初轮 exit0代替零问题。更早启动marker误用SHA256与缺Material测试壳分别保留 `harness-first-before*`、`harness-second-before*`；最终修前红例已排除这些准备条件。

FACT：原完整63逻辑进程自然结束 exit0、63/63、599.759秒；未超时、未杀进程、未续跑。前台独有构建镜像 debug 构建 exit0、59.045秒。应用产品 patch 的独立 git apply 结果等于最终 chat SHA；源码ZIP与601文件供应商候选相比，只改 chat_page、只增模型回归测试，共602文件。与C3原始600相比，仅两个产品文件与两个新增测试文件。`SOURCE-MANIFEST.json`、`patch-verification.json`、`HOST-EVIDENCE.json` 提供逐字节证明。

FACT：本中间源ZIP SHA `6bbeac44b5798a833b2de0e1bb6dbf5b41c7569804ab294f80e11936d6533ff8`，中间APK SHA `da7c402fff75e576002358462905f87be5e487b7bb37b63d5a6b84ad53b41630`。chat前 SHA `df3efee254bb090ae51ec8bd9b5a470da52b325761f56b3fd95ef4d6b51ff095`，后 SHA `21f5729bbc6d929d0a4fb07150bb58ec1f3eb062eaa22c3501ca3f94c70a6b8e`。APK四读一致、ZIP完整、25个引擎资产同固定源码，manifest13/pi1.5.0。

FACT：root随即回源确认另一既有 `/websearch` 提示误述；本中间602源码和APK保持原字节、未请求装机，最终候选转入新 `../hint-fix/` 副本。这里的完整63只绑定本中间源码，不冒称覆盖新提示最终源码。两个已拒绝清理目录均未访问；本轮独有 model-fix-c9d8o2y8 的归档/清理状态单列，不触碰旧目录。

INFERENCE：首个controller错误、实际原方法、completed最小红绿与SDK生命周期一致，支持与供应商表单同类的过早释放归因；如果最终字节下相同入口仍出现相同错误，需要重新排查。最终设备复跑应以 `../hint-fix/` 实装绑定及root实际截图/回读判断，不用本地假RPC替代。

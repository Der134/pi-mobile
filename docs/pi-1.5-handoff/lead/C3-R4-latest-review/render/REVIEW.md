# C3 large：参数布局与页面事件的独立复核

**FACT**：只读对象为 C3-R4 v2 冻结源码（source ZIP SHA256 `9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c`）。本轮没有修改任何产品文件，没有使用 ADB、设备或历史未脱敏追踪。测试输入来自已有 `phone-recovery-and-cases/server/requests.jsonl` 中的实际 large 首响应，输入长度及哈希在 input.json。

**FACT**：按首响应的 SSE `tool_calls[index=0]` 参数片段顺序拼接，得到 label=A、mode=large、blob 512000 字符的真实参数对象。测试只输出长度、哈希及耗时，不输出请求正文；参数副本在本轮临时根。依据：prepare-input.py、input.json。

**FACT**：冻结 `ChatReducer` 的 toolcall_delta 每次拼接完整参数并标记 structural；`ChatPage._onEvent` 对 structural 调用 setState，工具卡构建时将完整参数替换换行后传入 `PiToolCallCard`；官方主题以 `Text(maxLines:2, overflow:ellipsis)` 布局完整字符串，参数文本也参与语义树。依据：冻结 lib/chat_reducer.dart:583–585、chat_page.dart:640–660、2876–2880、ui/chat.dart:604–618、683–687。SessionManager 的消费入口按 generation/stopIntent 过滤，没有以参数大小拒绝事件（session_manager.dart:89–108）。

**FACT**：已加载实际 JetBrainsMono 与 NotoSansSC 字体，在 Windows Flutter 宿主运行独立测试，最终退出 0、2 项通过。实际参数字符串经过现有 pretty-print/flatten 后为 512051 字符；TextPainter 宽420、两行省略布局耗时169129µs。三张实际工具卡初始 running 页面 pump508274µs，终态更新 pump74560µs，三个 FINAL 输出均可见，第一卡语义 label 长512091。依据：layout_test.dart、test.stdout、result.json、COMMAND.json。

**FACT**：首次测试有两个本测试自身的问题：SemanticsNode 方法名写错导致编译失败，以及语义句柄在测试验证前未释放；修正后通过，原输出保存在 test-api-first.*、test-handle-first.*。它们不是产品失败，不能用作产品修复红例。

**INFERENCE**：大参数确实交给完整文本布局和语义处理，但这两项有限宿主实验没有复现185秒停顿，也没有证明该路径就是设备故障原因。宿主、Android 字体/排版后端、事件节奏及帧调度不同，真实设备或更完整事件回放可以推翻该有限结论。

**UNKNOWN**：当前仍缺失败现场完整且已脱敏的实际 RPC 事件序列、App 消费位置及页面构建时间。仅凭 UI 参数语义文本长度不能判断 App 实际累计参数长度；语义文本可能有平台输出限制，当前未验证具体限制。未据此修改产品、截断原始参数或宣称修复完成。

下一步复用真实 provider/Agent 的事件序列量化 reducer 消费，并核对该序列是否抛错或遗漏终态；仍须保持现场主包与诊断包的证据边界。

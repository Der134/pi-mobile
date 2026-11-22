import pathlib
p = pathlib.Path(r'F:\workspace\pi-mobile\pipocket\app\lib\chat_reducer.dart')
t = p.read_text(encoding='utf-8')
miss = 0
def rep(old, new):
    global t, miss
    if old in t:
        t = t.replace(old, new, 1)
    else:
        miss += 1
        print('MISS', old[:60].replace('\n', '\\n'))

# ① import 新模块
rep("import 'chat_models.dart';", "import 'chat_models.dart';\nimport 'usage_metrics.dart';")

# ② message_start：助手消息起点（模型用时/TTFT 计时）
rep("""    if (type == 'message_start') {
      // 用户消息回显（ISSUE-012）：本地已加的跳过；steer/followUp 排队的正式吸收
      final m = (e['message'] as Map?)?.cast<String, dynamic>();""",
    """    if (type == 'message_start') {
      // 用户消息回显（ISSUE-012）：本地已加的跳过；steer/followUp 排队的正式吸收
      final m = (e['message'] as Map?)?.cast<String, dynamic>();
      if (m?['role'] == 'assistant') {
        // 实时统计：记下本轮模型调用的起点（用于模型用时与 TTFT）。
        _assistantStartedAt = DateTime.now();
        _firstDeltaAt = null;
      }""")

# ③ message_update：首个文本增量 ⇒ TTFT 样本
rep("""        case 'text_delta':
          _blockAt(idx).text += (ev['delta'] ?? '') as String;""",
    """        case 'text_delta':
          _blockAt(idx).text += (ev['delta'] ?? '') as String;
          // 实时统计：首个文本增量 = 首 token（TTFT），每条消息只记一次。
          final started = _assistantStartedAt;
          if (started != null && _firstDeltaAt == null) {
            final now = DateTime.now();
            _firstDeltaAt = now;
            usage.addTtft(now.difference(started));
          }""")

# ④ message_end：模型用时
rep("""    if (type == 'message_end') {
      final m = (e['message'] as Map?)?.cast<String, dynamic>();
      if (m?['role'] == 'assistant') {""",
    """    if (type == 'message_end') {
      final m = (e['message'] as Map?)?.cast<String, dynamic>();
      if (m?['role'] == 'assistant') {
        // 实时统计：一条助手消息 = 一次模型调用 ⇒ 计入模型用时。
        final started = _assistantStartedAt;
        if (started != null) {
          usage.addModelDuration(DateTime.now().difference(started));
          _assistantStartedAt = null;
          _firstDeltaAt = null;
        }""")

# ⑤ tool_execution_start：工具计时起点（此前完全忽略该事件）
rep("""    if (type == 'tool_execution_end') {""",
    """    if (type == 'tool_execution_start') {
      // 实时统计：与 tool_execution_end 配对得出工具调用用时（此前该事件被忽略）。
      final id = (e['toolCallId'] as String?) ?? '';
      if (id.isNotEmpty) _toolStartedAt[id] = DateTime.now();
      return o;
    }
    if (type == 'tool_execution_end') {
      // 实时统计：工具用时。
      final tid = (e['toolCallId'] as String?) ?? '';
      final tStarted = _toolStartedAt.remove(tid);
      if (tStarted != null) {
        usage.addToolDuration(DateTime.now().difference(tStarted));
      }""")

p.write_text(t, encoding='utf-8')
print('applied =', 5 - miss, '/ 5')

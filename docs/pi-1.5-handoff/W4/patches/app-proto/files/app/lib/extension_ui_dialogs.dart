/// ISSUE-056 / W4：扩展对话框宿主的生命周期状态机（纯逻辑，无 Flutter 依赖）。
///
/// 为什么需要它：pi 1.5.0 的 RPC 对话框帧可能带 timeout（rpc-mode.js:47-79），到点
/// 引擎自行 resolve 缺省值并从引擎 pending 删除；App 若照旧把弹层留在屏幕上，用户
/// 此后点击会生成**迟到回执**（引擎查不到 id 直接忽略，但宿主状态与日志都会误导）。
/// 引擎停止/重启时同样要关掉旧代弹层。
///
/// 本类只判「弹层是否还该存在 / 还该不该回执」；真实弹层关闭由宿主层执行。
/// 时间统一用毫秒时间戳注入，测试可完全离线、确定性地推进。
library;

class ExtDialogTracker {
  /// id -> 截止时间（null = 协议未给 timeout，永久等待，如 editor 帧）。
  final Map<String, int?> _deadline = {};

  int get openCount => _deadline.length;
  Iterable<String> get openIds => _deadline.keys;
  bool isOpen(String id) => _deadline.containsKey(id);

  /// 登记一个即将弹出的对话框。timeoutMs 为 null/<=0 表示无超时。
  void open(String id, {int? deadlineMs}) {
    _deadline[id] = deadlineMs;
  }

  /// 到点应关闭的对话框 id（升序稳定）；同时从打开表移除 —— 之后 canReply=false。
  List<String> expireAt(int nowMs) {
    final expired = <String>[];
    for (final entry in _deadline.entries.toList()) {
      final d = entry.value;
      if (d != null && d <= nowMs) expired.add(entry.key);
    }
    for (final id in expired) {
      _deadline.remove(id);
    }
    expired.sort();
    return expired;
  }

  /// 用户已答/宿主正常关闭：从打开表移除。
  void close(String id) => _deadline.remove(id);

  /// 引擎停止/重启：所有打开中的对话框都失效，返回给宿主逐个关闭。
  List<String> cancelAll() {
    final ids = _deadline.keys.toList()..sort();
    _deadline.clear();
    return ids;
  }

  /// 是否仍可回执给引擎；true 会同时消费该 id（一帧只回一次）。
  /// 注意不能用 remove(id) != null 判断：无 timeout 的对话框 deadline 值就是 null。
  bool canReply(String id) {
    if (!_deadline.containsKey(id)) return false;
    _deadline.remove(id);
    return true;
  }
}

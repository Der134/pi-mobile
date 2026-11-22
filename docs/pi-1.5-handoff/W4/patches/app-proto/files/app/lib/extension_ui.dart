/// ISSUE-056：RPC extension_ui_request 子协议的纯逻辑桥。
/// 协议依据 pi 1.5.0 包内 dist/modes/rpc/rpc-mode.js（W3 候选资产已核对 1.3.0/1.5.0
/// 的 rpc-mode.js 逐字节相同）：
/// 对话框类（select/confirm/input/editor）发帧后引擎侧阻塞等回执；
/// fire-and-forget 类（notify/setStatus/setWidget/setTitle/set_editor_text）不回。
/// 本文件不 import Flutter，可脱离 App 单测（test/logic/extension_ui_test.dart）。
///
/// W4 适配（pi 1.5.0）：
/// - setWidget 帧同时带 widgetKey + widgetPlacement（rpc-mode.js:123-136）；
///   W1 实测 powerline 启动时 7 个 key 各发一帧清除、placement 均缺省 ⇒ 必须按
///   widgetKey 隔离，不能按 placement 覆盖/误清（不同 key 同 placement 可并存）。
/// - setStatus/setWidget 的文本来自扩展的 theme.fg(...)，含 ANSI 转义（W1 §4.2）；
///   本文件保留原始字符串（原始帧证据由 EngineService 落盘），显示层用 stripAnsi。
/// - set_editor_text 只在帧到达时写一次状态；页面挂载/重挂载必须走一次性消费
///   takeEditorText，否则已消费的旧草稿会覆盖用户新输入（W1 §4.2 / lead R4）。
library;

import 'dart:async';

/// ANSI 转义清理（只用于**显示**，不改协议帧与落盘证据）。
///
/// 覆盖扩展实际产生的两类：CSI（如 ESC[39m、ESC[2m、ESC[22;39m）与 OSC
/// （标题/超链接），以及其余单字符 Fe 转义。非显示路径禁止调用。
final _oscAnsi = RegExp(r'\x1B\][^\x07\x1B]*(?:\x07|\x1B\\)');
final _csiAnsi = RegExp(r'\x1B\[[0-9;?]*[ -/]*[@-~]');
final _singleAnsi = RegExp(r'\x1B[@-Z\\-_]');

String stripAnsi(String text) {
  if (!text.contains('\x1B')) return text;
  return text
      .replaceAll(_oscAnsi, '')
      .replaceAll(_csiAnsi, '')
      .replaceAll(_singleAnsi, '');
}

sealed class ExtUiRequest {
  const ExtUiRequest(this.id, this.frame);
  final String id;

  /// 原始帧，供 EngineLog 落盘排查（ISSUE-034 约定）。
  final Map<String, dynamic> frame;

  String get method;
  bool get needsReply;

  /// 回执 payload 三选一构造：value / confirmed / cancelled。
  Map<String, dynamic> get cancelPayload => {'cancelled': true};
}

/// 对话框可选超时（引擎 rpc-mode.js:47-79：opts.timeout 到点 resolve 缺省值并
/// 从引擎 pending 删除；帧里带 timeout 毫秒数）。缺省 null = 永久等待。
int? _timeoutMs(Map<String, dynamic> obj) {
  final t = obj['timeout'];
  return t is num ? t.toInt() : null;
}

class SelectRequest extends ExtUiRequest {
  SelectRequest(super.id, super.frame, this.title, this.options, [this.timeoutMs]);
  final String? title;
  final List<String> options;
  final int? timeoutMs;
  @override
  String get method => 'select';
  @override
  bool get needsReply => true;
}

class ConfirmRequest extends ExtUiRequest {
  ConfirmRequest(super.id, super.frame, this.title, this.message, [this.timeoutMs]);
  final String? title;
  final String? message;
  final int? timeoutMs;
  @override
  String get method => 'confirm';
  @override
  bool get needsReply => true;
}

class InputRequest extends ExtUiRequest {
  InputRequest(super.id, super.frame, this.title, this.placeholder, [this.timeoutMs]);
  final String? title;
  final String? placeholder;
  final int? timeoutMs;
  @override
  String get method => 'input';
  @override
  bool get needsReply => true;
}

class EditorRequest extends ExtUiRequest {
  EditorRequest(super.id, super.frame, this.title, this.prefill);
  final String? title;
  final String? prefill;
  @override
  String get method => 'editor';
  @override
  bool get needsReply => true;
}

class NotifyRequest extends ExtUiRequest {
  NotifyRequest(super.id, super.frame, this.message, this.notifyType);
  final String message;

  /// info | warning | error，缺省 info。
  final String notifyType;
  @override
  String get method => 'notify';
  @override
  bool get needsReply => false;
}

class SetStatusRequest extends ExtUiRequest {
  SetStatusRequest(super.id, super.frame, this.statusKey, this.statusText);
  final String statusKey;

  /// null = 清除该键（协议：字段缺省即清除）。
  final String? statusText;
  @override
  String get method => 'setStatus';
  @override
  bool get needsReply => false;
}

/// 一个扩展 widget 的落点状态：内容 + placement 一起存，按 widgetKey 索引。
class ExtWidget {
  const ExtWidget(this.lines, this.placement);
  final List<String> lines;

  /// aboveEditor | belowEditor（协议默认 aboveEditor）。
  final String placement;
}

class SetWidgetRequest extends ExtUiRequest {
  SetWidgetRequest(super.id, super.frame, this.widgetKey, this.widgetLines, this.widgetPlacement);
  final String widgetKey;

  /// null = 清除该 key（协议：widgetLines 缺省即清除，rpc-mode.js:123-136）。
  final List<String>? widgetLines;

  /// aboveEditor | belowEditor（协议默认 aboveEditor）。
  final String widgetPlacement;
  @override
  String get method => 'setWidget';
  @override
  bool get needsReply => false;
}

class SetTitleRequest extends ExtUiRequest {
  SetTitleRequest(super.id, super.frame, this.title);
  final String? title;
  @override
  String get method => 'setTitle';
  @override
  bool get needsReply => false;
}

class SetEditorTextRequest extends ExtUiRequest {
  SetEditorTextRequest(super.id, super.frame, this.text);
  final String text;
  @override
  String get method => 'set_editor_text';
  @override
  bool get needsReply => false;
}

class ExtensionUiBridge {
  final _ctrl = StreamController<ExtUiRequest>.broadcast();
  Stream<ExtUiRequest> get stream => _ctrl.stream;

  /// 引擎停止/重启时 cancelAll 会广播一次：宿主据此关掉仍打开的对话框，
  /// 不能把用户点击写到新引擎代上（W1 R4 / W4 对话框重启条件）。
  final _cancelCtrl = StreamController<void>.broadcast();
  Stream<void> get cancelledAll => _cancelCtrl.stream;

  /// 等回执的对话框请求，键 = 引擎侧 UUID。
  final Map<String, ExtUiRequest> pending = {};

  /// fire-and-forget 的落点状态，供引擎页/聊天页稍后呈现。
  final Map<String, String> statusText = {};

  /// 扩展 widget：键 = 帧里的 widgetKey（不是 placement）。
  final Map<String, ExtWidget> widgets = {};
  String? lastTitle;

  /// 最近一次 set_editor_text 的**未消费**文本；只能经 takeEditorText 取走。
  String? _editorText;
  String? get editorText => _editorText;
  bool get hasEditorText => _editorText != null;

  /// 一次性消费：取走即清空，页面重挂载不会再用旧值覆盖新草稿。
  String? takeEditorText() {
    final t = _editorText;
    _editorText = null;
    return t;
  }

  /// 丢弃未消费文本（会话/引擎切换时不得把上一会话的草稿带过去）。
  void discardEditorText() => _editorText = null;

  /// 解析并登记一帧。非本协议帧返回 null（调用方继续走 events 广播）。
  /// 未知 method 返回 null 也吞掉不崩 —— 升级后 pi 加新 method 不能把 App 拖死。
  ExtUiRequest? handle(Map<String, dynamic> obj) {
    if (obj['type'] != 'extension_ui_request') return null;
    final r = parse(obj);
    if (r == null) return null;
    if (r.needsReply) {
      pending[r.id] = r;
    } else {
      _apply(r);
    }
    _ctrl.add(r);
    return r;
  }

  static ExtUiRequest? parse(Map<String, dynamic> obj) {
    final id = obj['id'];
    if (id is! String || id.isEmpty) return null;
    switch (obj['method']) {
      case 'select':
        return SelectRequest(id, obj, obj['title'] as String?,
            (obj['options'] as List?)?.map((e) => e.toString()).toList() ?? const [],
            _timeoutMs(obj));
      case 'confirm':
        return ConfirmRequest(id, obj, obj['title'] as String?, obj['message'] as String?,
            _timeoutMs(obj));
      case 'input':
        return InputRequest(id, obj, obj['title'] as String?, obj['placeholder'] as String?,
            _timeoutMs(obj));
      case 'editor':
        return EditorRequest(id, obj, obj['title'] as String?, obj['prefill'] as String?);
      case 'notify':
        return NotifyRequest(id, obj, obj['message'] as String? ?? '',
            obj['notifyType'] as String? ?? 'info');
      case 'setStatus':
        return SetStatusRequest(id, obj, obj['statusKey'] as String? ?? 'default',
            obj['statusText'] as String?);
      case 'setWidget':
        return SetWidgetRequest(
            id,
            obj,
            obj['widgetKey'] as String? ?? '(no-key)',
            (obj['widgetLines'] as List?)?.map((e) => e.toString()).toList(),
            obj['widgetPlacement'] as String? ?? 'aboveEditor');
      case 'setTitle':
        return SetTitleRequest(id, obj, obj['title'] as String?);
      case 'set_editor_text':
        return SetEditorTextRequest(id, obj, obj['text'] as String? ?? '');
      default:
        return null; // 未知 method：容错吞掉（见文件头注释）
    }
  }

  void _apply(ExtUiRequest r) {
    switch (r) {
      case SetStatusRequest k:
        if (k.statusText == null) {
          statusText.remove(k.statusKey);
        } else {
          statusText[k.statusKey] = k.statusText!;
        }
      case SetWidgetRequest w:
        if (w.widgetLines == null) {
          widgets.remove(w.widgetKey);
        } else {
          widgets[w.widgetKey] = ExtWidget(w.widgetLines!, w.widgetPlacement);
        }
      case SetTitleRequest t:
        lastTitle = t.title;
      case SetEditorTextRequest e:
        _editorText = e.text;
      default:
        break; // notify 无状态，流上呈现即可
    }
  }

  /// 组一帧 extension_ui_response；请求不存在（已答/已取消/已超时）返回 null。
  Map<String, dynamic>? reply(String id, Map<String, dynamic> payload) {
    if (pending.remove(id) == null) return null;
    return {'type': 'extension_ui_response', 'id': id, ...payload};
  }

  Map<String, dynamic>? cancel(String id) =>
      reply(id, {'cancelled': true});

  /// 宿主已本地判定该请求失效（超时/被重启清理），**不发迟到回执**；
  /// 引擎侧 timeout 已自行 resolve 缺省值并从 pending 删除（rpc-mode.js:47-79）。
  void forget(String id) => pending.remove(id);

  /// 引擎停止/崩溃自愈前调用：所有未答对话框统一回 cancelled，
  /// 否则扩展侧的 await 永远挂着（协议文档明示 input/editor 无超时会永久等）。
  /// ISSUE-059 #4：同时清掉落点状态 —— 新引擎还没跑，卡片不能还显示上一轮
  /// 扩展的 setStatus/setWidget/setTitle 回显（会让人以为新引擎里又跑了一次）。
  List<Map<String, dynamic>> cancelAll() {
    final out = pending.values.map((r) => {'type': 'extension_ui_response', 'id': r.id, 'cancelled': true}).toList();
    pending.clear();
    statusText.clear();
    widgets.clear();
    lastTitle = null;
    _editorText = null;
    if (!_cancelCtrl.isClosed) _cancelCtrl.add(null);
    return out;
  }

  void dispose() {
    _ctrl.close();
    _cancelCtrl.close();
  }
}

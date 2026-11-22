/// ISSUE-056：扩展 UI 全局宿主，挂在 MaterialApp.builder 上。
/// 为什么不能挂在页面级订阅：对话框是引擎侧阻塞等待应答的，用户此刻可能停在
/// 会话页/设置页/引擎页 —— 页面没建 → 没人回 → agent 原地挂死。
/// 应答统一走 EngineService.replyExtensionUi（独立 stdin 帧，不套 rpc()）。
///
/// W4（pi 1.5.0）对话框生命周期：
/// - 帧可带 timeout（rpc-mode.js:47-79）；到点引擎自行 resolve 缺省值并删除引擎
///   pending。宿主用 ExtDialogTracker 本地关掉弹层并 forget，**不发迟到回执**。
/// - 引擎停止/重启 → ExtensionUiBridge.cancelAll 广播；宿主关掉所有旧代弹层
///   （App 旧实现会让弹层留在屏幕上，用户之后点击就是发给新代的迟到帧）。
/// - 并发对话框各自计时，互不覆盖；reply 是否真正写出以引擎接收帧为准
///   （见 tools/evidence：replyExtensionUi 只在 pending 仍有该 id 时写 stdin）。
library;

import 'dart:async';

import 'package:flutter/material.dart';

import 'engine_service.dart';
import 'extension_ui.dart';
import 'extension_ui_dialogs.dart';
import 'widgets.dart';

/// 根 Navigator 的 key：宿主与引擎侧事件共用，全 Tab 可达。
final rootNavigatorKey = GlobalKey<NavigatorState>();

class ExtensionUiHost extends StatefulWidget {
  const ExtensionUiHost({super.key, required this.child});
  final Widget child;

  @override
  State<ExtensionUiHost> createState() => _ExtensionUiHostState();
}

class _ExtensionUiHostState extends State<ExtensionUiHost> {
  late final StreamSubscription<ExtUiRequest> _sub;
  late final StreamSubscription<void> _cancelSub;

  /// 对话框是否仍该存在/仍该回执（纯逻辑，可离线测）。
  final _dialogs = ExtDialogTracker();
  final _timers = <String, Timer>{};
  final _closers = <String, StreamController<void>>{};

  @override
  void initState() {
    super.initState();
    _sub = EngineService.instance.extensionUi.listen(_onRequest);
    _cancelSub = EngineService.instance.extUi.cancelledAll.listen((_) => _dismissAll());
  }

  @override
  void dispose() {
    _sub.cancel();
    _cancelSub.cancel();
    for (final t in _timers.values) {
      t.cancel();
    }
    _timers.clear();
    for (final c in _closers.values) {
      unawaited(c.close());
    }
    _closers.clear();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => widget.child;

  void _onRequest(ExtUiRequest r) {
    if (!mounted) return;
    switch (r) {
      case SelectRequest s:
        _select(s);
      case ConfirmRequest c:
        _confirm(c);
      case InputRequest i:
        _input(i, multiline: false);
      case EditorRequest e:
        _editor(e);
      case NotifyRequest n:
        _notify(n);
      // setStatus/setWidget/setTitle/set_editor_text：状态已落 bridge，
      // 上屏呈现按 issue 分期留待下一轮（引擎页「扩展状态」卡）。
      default:
        break;
    }
  }

  NavigatorState? get _nav => rootNavigatorKey.currentState;

  /// 登记对话框并返回关闭信号流；带 timeout 时起本地计时器。
  Stream<void> _arm(String id, int? timeoutMs) {
    final deadline = timeoutMs == null || timeoutMs <= 0
        ? null
        : DateTime.now().millisecondsSinceEpoch + timeoutMs;
    _dialogs.open(id, deadlineMs: deadline);
    final closer = StreamController<void>();
    _closers[id] = closer;
    if (deadline != null) {
      _timers[id] = Timer(Duration(milliseconds: timeoutMs!), _expireDue);
    }
    return closer.stream;
  }

  /// 弹层正常结束：返回它是否仍在打开表中（false = 已超时/已被重启清理）。
  bool _settle(String id) {
    final wasOpen = _dialogs.isOpen(id);
    _dialogs.close(id);
    _timers.remove(id)?.cancel();
    final closer = _closers.remove(id);
    if (closer != null && !closer.isClosed) {
      unawaited(closer.close());
    }
    return wasOpen;
  }

  /// 到点关闭（可能一次关多个并发对话框）。关弹层 + 从 bridge pending 移除，
  /// 但**不写 extension_ui_response** —— 引擎侧 timeout 已 resolve，迟到帧无意义。
  void _expireDue() {
    final now = DateTime.now().millisecondsSinceEpoch;
    for (final id in _dialogs.expireAt(now)) {
      _timers.remove(id)?.cancel();
      final closer = _closers.remove(id);
      if (closer != null && !closer.isClosed) {
        closer.add(null);
        unawaited(closer.close());
      }
      EngineService.instance.extUi.forget(id);
    }
  }

  /// 引擎停止/重启：关掉所有仍打开的旧代弹层（bridge.pending 已由 cancelAll 清）。
  void _dismissAll() {
    for (final id in _dialogs.cancelAll()) {
      _timers.remove(id)?.cancel();
      final closer = _closers.remove(id);
      if (closer != null && !closer.isClosed) {
        closer.add(null);
        unawaited(closer.close());
      }
    }
  }

  Future<void> _select(SelectRequest r) async {
    final nav = _nav;
    if (nav == null) return;
    final stream = _arm(r.id, r.timeoutMs);
    final ctx = nav.context;
    final value = await showModalBottomSheet<String>(
      context: ctx,
      builder: (bc) => _DismissOn(
        stream: stream,
        child: SafeArea(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              if (r.title != null)
                Padding(
                  padding: const EdgeInsets.all(14),
                  child: Text(r.title!, style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w600)),
                ),
              for (final opt in r.options)
                ListTile(
                  title: Text(opt, style: const TextStyle(fontSize: 14)),
                  onTap: () => Navigator.pop(bc, opt),
                ),
              ListTile(
                title: Text('取消', style: TextStyle(fontSize: 14, color: PaletteScope.of(ctx).onSurfaceDim)),
                onTap: () => Navigator.pop(bc),
              ),
            ],
          ),
        ),
      ),
    );
    if (!_settle(r.id)) return; // 已超时/已被重启清理：不回执
    await EngineService.instance
        .replyExtensionUi(r.id, value == null ? r.cancelPayload : {'value': value});
  }

  Future<void> _confirm(ConfirmRequest r) async {
    final nav = _nav;
    if (nav == null) return;
    final stream = _arm(r.id, r.timeoutMs);
    final ok = await showDialog<bool>(
      context: nav.context,
      builder: (bc) => _DismissOn(
        stream: stream,
        child: AlertDialog(
          title: r.title == null ? null : Text(r.title!, style: const TextStyle(fontSize: 15.5)),
          content: r.message == null ? null : Text(r.message!, style: const TextStyle(fontSize: 14)),
          actions: [
            TextButton(onPressed: () => Navigator.pop(bc, false), child: const Text('否')),
            FilledButton(onPressed: () => Navigator.pop(bc, true), child: const Text('是')),
          ],
        ),
      ),
    );
    if (!_settle(r.id)) return;
    await EngineService.instance
        .replyExtensionUi(r.id, {'confirmed': ok == true});
  }

  Future<void> _input(InputRequest r, {bool multiline = false, String? prefill}) async {
    final nav = _nav;
    if (nav == null) return;
    final stream = _arm(r.id, r.timeoutMs);
    final value = await showDialog<String>(
      context: nav.context,
      builder: (bc) => _DismissOn(
        stream: stream,
        child: _InputDialog(
          title: r.title,
          placeholder: r.placeholder,
          multiline: multiline,
          initialText: prefill ?? '',
          onCancel: () => Navigator.pop(bc),
          onSend: (String text) => Navigator.pop(bc, text),
        ),
      ),
    );
    if (!_settle(r.id)) return;
    await EngineService.instance.replyExtensionUi(
        r.id, value == null ? r.cancelPayload : {'value': value});
  }

  Future<void> _editor(EditorRequest r) =>
      _input(InputRequest(r.id, r.frame, r.title, null), multiline: true, prefill: r.prefill);

  void _notify(NotifyRequest r) {
    final nav = _nav;
    if (nav == null) return;
    final p = PaletteScope.of(nav.context);
    final color = switch (r.notifyType) {
      'error' => p.danger,
      'warning' => p.warn,
      _ => null,
    };
    ScaffoldMessenger.of(nav.context).showSnackBar(SnackBar(
      content: Text(r.message, style: TextStyle(fontSize: 13.5, color: color)),
      duration: const Duration(seconds: 3),
    ));
  }
}

/// 输入弹窗：TextEditingController 的生命周期必须跟弹窗路由一致。
/// 若由调用方在 showDialog() 返回后立即 dispose()，退场动画期间 TextField 仍会
/// 重建并访问已释放的 controller（debug 下直接红屏：TextEditingController was
/// used after being disposed），故由本 State 持有并在 dispose() 里释放。
class _InputDialog extends StatefulWidget {
  const _InputDialog({
    required this.title,
    required this.placeholder,
    required this.multiline,
    required this.initialText,
    required this.onCancel,
    required this.onSend,
  });

  final String? title;
  final String? placeholder;
  final bool multiline;
  final String initialText;
  final VoidCallback onCancel;
  final ValueChanged<String> onSend;

  @override
  State<_InputDialog> createState() => _InputDialogState();
}

class _InputDialogState extends State<_InputDialog> {
  late final TextEditingController _ctrl = TextEditingController(text: widget.initialText);

  @override
  void dispose() {
    _ctrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => AlertDialog(
        title: widget.title == null ? null : Text(widget.title!, style: const TextStyle(fontSize: 15.5)),
        content: TextField(
          controller: _ctrl,
          autofocus: true,
          maxLines: widget.multiline ? 8 : 1,
          minLines: widget.multiline ? 4 : 1,
          decoration: InputDecoration(hintText: widget.placeholder),
        ),
        actions: [
          TextButton(onPressed: widget.onCancel, child: const Text('取消')),
          FilledButton(onPressed: () => widget.onSend(_ctrl.text), child: const Text('发送')),
        ],
      );
}

/// 监听宿主关闭信号并关闭自身所在的弹层路由。
/// 用单订阅 StreamController（事件会缓冲）：宿主可能在弹层构建前就判定失效。
class _DismissOn extends StatefulWidget {
  const _DismissOn({required this.stream, required this.child});
  final Stream<void> stream;
  final Widget child;

  @override
  State<_DismissOn> createState() => _DismissOnState();
}

class _DismissOnState extends State<_DismissOn> {
  StreamSubscription<void>? _sub;

  @override
  void initState() {
    super.initState();
    _sub = widget.stream.listen((_) {
      if (!mounted) return;
      final route = ModalRoute.of(context);
      if (route != null && route.isActive) {
        route.navigator?.removeRoute(route);
      }
    });
  }

  @override
  void dispose() {
    _sub?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => widget.child;
}

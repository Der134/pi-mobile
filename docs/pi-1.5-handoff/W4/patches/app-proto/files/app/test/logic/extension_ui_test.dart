// ISSUE-056 / W4 纯逻辑测试：extension_ui 桥
// （帧解析 / widgetKey 隔离 / ANSI 清理 / editorText 一次性消费 / 应答 / 取消 / 状态语义）。
//
// 运行：dart run app/test/logic/extension_ui_test.dart（或 tools/run-logic-tests.ps1）

import 'dart:io' show exit;

import '../../lib/extension_ui.dart';

int failures = 0;
void check(bool ok, String label, [String extra = '']) {
  if (ok) {
    print('  PASS  $label');
  } else {
    failures++;
    print('  FAIL  $label $extra');
  }
}

Map<String, dynamic> frame(String method, [Map<String, dynamic> extra = const {}]) =>
    {'type': 'extension_ui_request', 'id': 'x-$method', 'method': method, ...extra};

Future<void> main() async {
  // ── 9 种 method 全解析 ────────────────────────────────────────────
  final b = ExtensionUiBridge();
  final sel = b.handle(frame('select', {'title': 'T', 'options': ['A', 'B']}));
  check(sel is SelectRequest && sel.options.length == 2 && sel.needsReply, 'select 解析 + 需回执');
  check(b.handle(frame('confirm', {'message': 'M'})) is ConfirmRequest, 'confirm 解析');
  check(b.handle(frame('input', {'placeholder': 'p'})) is InputRequest, 'input 解析');
  check((b.handle(frame('editor', {'prefill': 'l1\nl2'})) as EditorRequest).prefill == 'l1\nl2',
      'editor 带 prefill');
  final n = b.handle(frame('notify', {'message': 'hi'})) as NotifyRequest;
  check(n.notifyType == 'info' && !n.needsReply, 'notify 缺省 info + 免回执');
  check(b.handle(frame('setStatus', {'statusKey': 'k1', 'statusText': 'v1'})) is SetStatusRequest,
      'setStatus 解析');
  check(b.handle(frame('setWidget', {'widgetKey': 'wk', 'widgetLines': ['a', 'b']})) is SetWidgetRequest,
      'setWidget 解析');
  check(b.handle(frame('setTitle', {'title': 'pi - p'})) is SetTitleRequest, 'setTitle 解析');
  check(b.handle(frame('set_editor_text', {'text': 't'})) is SetEditorTextRequest, 'set_editor_text 解析');

  // ── W4：对话框 timeout 字段（rpc-mode.js:47-79 会带 timeout 毫秒数）────
  final selT = ExtensionUiBridge.parse({'type': 'extension_ui_request', 'id': 'sel-t',
      'method': 'select', 'options': <String>[], 'timeout': 500}) as SelectRequest;
  check(selT.timeoutMs == 500, 'select 透传 timeout');
  final inpT = ExtensionUiBridge.parse({'type': 'extension_ui_request', 'id': 'inp-t',
      'method': 'input', 'timeout': 1500}) as InputRequest;
  check(inpT.timeoutMs == 1500, 'input 透传 timeout');
  check(ExtensionUiBridge.parse({'type': 'extension_ui_request', 'id': 'ed-t',
      'method': 'editor', 'prefill': 'p'}) is EditorRequest, 'editor 解析（协议无 timeout）');

  // ── 容错：未知 method / 非本帧 / 无 id ────────────────────────────
  check(b.handle(frame('telepathy')) == null, '未知 method 返回 null 不抛');
  check(b.handle({'type': 'message_update'}) == null, '非 extension_ui 帧返回 null');
  check(ExtensionUiBridge.parse({'type': 'extension_ui_request', 'method': 'confirm'}) == null,
      '缺 id 的帧拒收');

  // ── pending / reply / cancelAll ──────────────────────────────────
  check(b.pending.keys.toSet().containsAll({'x-select', 'x-confirm', 'x-input', 'x-editor'}),
      '4 个对话框请求进 pending');
  check(b.pending['x-notify'] == null, 'fire-and-forget 不进 pending');
  final rep = b.reply('x-select', {'value': 'A'});
  check(rep != null && rep['type'] == 'extension_ui_response' && rep['id'] == 'x-select' &&
      rep['value'] == 'A', 'select 应答组帧正确');
  check(b.reply('x-select', {'value': 'B'}) == null, '重复应答幂等丢弃');
  // W4：宿主本地判定失效（超时）时 forget 只清 pending，不发迟到回执帧。
  check(b.pending.containsKey('x-confirm'), '超时前 pending 存在');
  b.forget('x-confirm');
  check(!b.pending.containsKey('x-confirm') && b.reply('x-confirm', {'confirmed': false}) == null,
      'forget 清 pending 且之后 reply 不再出帧（迟到回执被丢弃）');
  final cancelEvents = <int>[];
  final cancelSub = b.cancelledAll.listen((_) => cancelEvents.add(1));
  final all = b.cancelAll();
  await Future<void>.delayed(Duration.zero);
  // 此时仍 pending：x-input、x-editor（x-select 已答、x-confirm 已 forget）
  check(all.length == 2 && all.every((f) => f['cancelled'] == true) && b.pending.isEmpty,
      'cancelAll 全部回 cancelled 且清表');
  check(cancelEvents.length == 1, 'cancelAll 广播一次（宿主据此关闭旧弹层）');
  await cancelSub.cancel();
  // ISSUE-059 #4：引擎停止/重启 = 新会话，落点状态不能跨会话残留。
  check(b.statusText.isEmpty && b.widgets.isEmpty && b.lastTitle == null && b.editorText == null,
      'cancelAll 同时清落点状态（status/widget/title/editorText）');
  check(b.cancelAll().isEmpty, '二次 cancelAll 空转');

  // ── setStatus 的「缺省 = 清除」语义 ───────────────────────────────
  b.handle(frame('setStatus', {'statusKey': 'k1', 'statusText': 'v1'}));
  check(b.statusText['k1'] == 'v1', 'setStatus 写入');
  b.handle(frame('setStatus', {'statusKey': 'k1'}));
  check(!b.statusText.containsKey('k1'), 'statusText 缺省 = 清除该键');

  // ── W4：setWidget 按 widgetKey 存/清（不是 placement）──────────────
  b.handle(frame('setWidget',
      {'widgetKey': 'web-activity', 'widgetLines': ['\u001b[32msearching\u001b[39m'], 'widgetPlacement': 'aboveEditor'}));
  b.handle(frame('setWidget',
      {'widgetKey': 'powerline-top', 'widgetLines': ['model: x'], 'widgetPlacement': 'aboveEditor'}));
  check(b.widgets['web-activity']!.lines.single == '\u001b[32msearching\u001b[39m',
      'widget 原始文本保留 ANSI（证据不被清）');
  check(b.widgets['web-activity']!.placement == 'aboveEditor', 'widget 记 placement');
  check(b.widgets['powerline-top'] != null && b.widgets.length == 2,
      '不同 key 同 placement 并存，不互相覆盖');
  check(stripAnsi(b.widgets['web-activity']!.lines.single) == 'searching', 'stripAnsi 清 CSI 颜色');
  b.handle(frame('setWidget', {'widgetKey': 'web-activity'}));
  check(!b.widgets.containsKey('web-activity') && b.widgets.containsKey('powerline-top'),
      '清除只清该 key，不误清同 placement 的其他 key');
  check(b.widgets['powerline-top']!.lines.join() == 'model: x', '未清 key 内容不变');
  b.handle(frame('setWidget', {'widgetKey': 'k', 'widgetLines': ['z']}));
  check(b.widgets['k']!.placement == 'aboveEditor', 'widgetPlacement 缺省 aboveEditor');

  // ── W4：ANSI 清理器（显示层专用）──────────────────────────────────
  check(stripAnsi('\u001b[39m\u001b[2mLSP Inactive\u001b[22;39m') == 'LSP Inactive',
      'stripAnsi 清 pi-lens statusText 实测形态');
  check(stripAnsi('a\u001b]0;title\u0007b') == 'ab', 'stripAnsi 清 OSC 标题');
  check(stripAnsi('plain text') == 'plain text', '无转义原样返回');
  check(stripAnsi('\u001b[38;5;196m红\u001b[0m') == '红', 'stripAnsi 清 256 色');

  // ── W4：editorText 一次性消费 ─────────────────────────────────────
  // ① 延迟挂载：页面未挂载时收到 → 挂载时 take 一次拿到。
  b.handle(frame('set_editor_text', {'text': 'delayed'}));
  check(b.hasEditorText && b.editorText == 'delayed', '未消费前可读');
  check(b.takeEditorText() == 'delayed' && !b.hasEditorText, '挂载时一次性消费');
  check(b.takeEditorText() == null, '二次消费为空（重挂载不覆盖新草稿）');
  // ② 已挂载实时接收：监听方取走后同样不留缓存。
  b.handle(frame('set_editor_text', {'text': 'live'}));
  check(b.takeEditorText() == 'live', '实时接收后可消费');
  // ③ 空字符串 = 协议清空，必须与「没有事件」区分。
  b.handle(frame('set_editor_text', {'text': ''}));
  check(b.hasEditorText && b.takeEditorText() == '', '空字符串是一次清空事件，不是无事件');
  // ④ 引擎切换：cancelAll 清未消费文本。
  b.handle(frame('set_editor_text', {'text': 'stale-engine'}));
  b.cancelAll();
  check(b.takeEditorText() == null, '引擎切换清掉未消费的草稿');
  // ⑤ 会话切换：discardEditorText 丢弃，不带给新会话。
  b.handle(frame('set_editor_text', {'text': 'old-session'}));
  b.discardEditorText();
  check(b.takeEditorText() == null, '会话切换丢弃未消费的草稿');

  // ── 落点状态 ─────────────────────────────────────────────────────
  b.handle(frame('setTitle', {'title': 'hello'}));
  check(b.lastTitle == 'hello', 'setTitle 存 lastTitle');

  if (failures > 0) {
    print('\nextension_ui_test: $failures 个失败');
    exit(1);
  }
  print('\nextension_ui_test: 全部通过');
}

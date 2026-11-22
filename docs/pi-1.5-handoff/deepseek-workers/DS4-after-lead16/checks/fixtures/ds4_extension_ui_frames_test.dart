import 'dart:convert';
import 'dart:io';
import 'package:flutter_test/flutter_test.dart';
import 'package:pipocket/extension_ui.dart';

List<Map<String, dynamic>> outUiFrames(String path) {
  final raw = jsonDecode(File(path).readAsStringSync()) as Map<String, dynamic>;
  return (raw['transcript'] as List)
      .where((e) => (e as Map)['dir'] == 'out')
      .map((e) => Map<String, dynamic>.from((e as Map)['obj'] as Map))
      .where((f) => f['type'] == 'extension_ui_request')
      .toList();
}

void main() {
  test('real captured powerline RPC frames map to the App extension-UI bridge', () {
    final costMarker = 'cost ' + String.fromCharCode(36);
    // 1) status widget fields come from the state-widgets scenario transcript
    final stateFrames = outUiFrames(Platform.environment['DS4_STATE_RAW']!);
    final statusFrame = stateFrames.lastWhere((f) => f['method'] == 'setWidget' && f['widgetKey'] == 'powerline-status' && f['widgetLines'] != null);
    final stateBridge = ExtensionUiBridge();
    stateBridge.handle(statusFrame);
    final statusLines = stateBridge.widgets['powerline-status']!.lines;
    expect(statusLines.any((l) => l.contains('w1faux/w1-model')), isTrue);
    expect(statusLines.any((l) => l.contains('128000') && l.contains(costMarker)), isTrue);
    expect(statusLines.any((l) => l.startsWith('cwd ')), isTrue);
    expect(statusLines.any((l) => l.contains('git probe-C4')), isTrue);
    stateBridge.dispose();
    // 2) queue/editor/dialog frames come from the real queue+stash scenario transcript
    final frames = outUiFrames(Platform.environment['DS4_FRAMES_RAW']!);
    final bridge = ExtensionUiBridge();
    final queueFrame = frames.firstWhere((f) => f['method'] == 'setWidget' && f['widgetKey'] == 'powerline-queue-preview' && f['widgetLines'] != null);
    bridge.handle(queueFrame);
    expect(bridge.widgets['powerline-queue-preview']!.lines.any((l) => l.contains('probe-C4-queued-text')), isTrue);
    for (final f in frames.where((f) => f['method'] == 'set_editor_text')) {
      bridge.handle(f);
    }
    expect(bridge.editorText, isNotNull);
    expect(bridge.takeEditorText(), contains('probe-C4-stashed-text'));
    expect(bridge.takeEditorText(), isNull);
    for (final f in frames.where((f) => f['method'] == 'select')) {
      bridge.handle(f);
    }
    expect(bridge.pending.values.where((r) => r.method == 'select').length, 5);
    expect(bridge.pending.values.first.needsReply, isTrue);
    final clearQueue = frames.firstWhere((f) => f['method'] == 'setWidget' && f['widgetKey'] == 'powerline-queue-preview' && f['widgetLines'] == null);
    bridge.handle(clearQueue);
    expect(bridge.widgets.containsKey('powerline-queue-preview'), isFalse);
    final pendingId = bridge.pending.keys.first;
    final response = bridge.reply(pendingId, {'value': 'probe-selection'});
    expect(response, isNotNull);
    expect(response!['type'], 'extension_ui_response');
    expect(response['id'], pendingId);
    bridge.dispose();
  });
}

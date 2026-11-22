import 'dart:convert';
import 'dart:io';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:pipocket/ui/chat.dart';

void main() {
  final result = <String, Object?>{};
  final input = File(Platform.environment['C3_RENDER_INPUT']!);
  final parsed = jsonDecode(input.readAsStringSync()) as Map<String, dynamic>;
  final fullArgs = const JsonEncoder.withIndent('  ').convert(parsed).replaceAll('\n', ' ');
  final output = File(Platform.environment['C3_RENDER_OUTPUT']!);
  TestWidgetsFlutterBinding.ensureInitialized();

  setUpAll(() async {
    for (final item in [('JetBrainsMono', 'assets/fonts/JetBrainsMono-Regular.ttf'), ('NotoSansSC', 'assets/fonts/NotoSansSC-Regular.otf')]) {
      final loader = FontLoader(item.$1)..addFont(rootBundle.load(item.$2));
      await loader.load();
    }
  });

  test('actual large args text layout is finite on host', () {
    final results = <Object?>[];
    for (final length in [1024, 32768, fullArgs.length]) {
      final args = fullArgs.substring(0, length);
      final timer = Stopwatch()..start();
      final painter = TextPainter(text: TextSpan(text: '入参: $args', style: const TextStyle(fontSize: 11, fontFamily: 'JetBrainsMono', height: 1.45)), textDirection: TextDirection.ltr, maxLines: 2, ellipsis: '…');
      painter.layout(maxWidth: 420);
      final layoutUs = timer.elapsedMicroseconds;
      final lines = painter.computeLineMetrics().length;
      painter.dispose();
      results.add({'characters': length, 'layoutUs': layoutUs, 'lines': lines});
      expect(lines, lessThanOrEqualTo(2));
    }
    result['textPainter'] = results;
    output.writeAsStringSync(jsonEncode(result));
    print(jsonEncode({'textPainter': results}));
  });

  testWidgets('large tool card accepts terminal update with semantics', (tester) async {
    tester.view.physicalSize = const Size(1440, 3168);
    tester.view.devicePixelRatio = 3;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    final semantics = tester.ensureSemantics();
    Widget tree(bool running) => MaterialApp(home: Scaffold(body: SingleChildScrollView(child: Column(children: [
      PiToolCallCard(toolName: 'c1_multi', args: fullArgs, output: running ? '' : 'FINAL-A', running: running),
      PiToolCallCard(toolName: 'c1_multi', args: '{"label":"B","mode":"large"}', output: running ? '' : 'FINAL-B', running: running),
      PiToolCallCard(toolName: 'c1_multi', args: '{"label":"C","mode":"large"}', output: running ? '' : 'FINAL-C', running: running),
    ]))));
    final timer = Stopwatch()..start();
    await tester.pumpWidget(tree(true));
    final initialUs = timer.elapsedMicroseconds;
    expect(tester.takeException(), isNull);
    final semanticChars = tester.getSemantics(find.byType(PiToolCallCard).first).getSemanticsData().label.length;
    timer.reset();
    await tester.pumpWidget(tree(false));
    final terminalUs = timer.elapsedMicroseconds;
    expect(tester.takeException(), isNull);
    for (final label in ['A','B','C']) expect(find.text('FINAL-$label'), findsOneWidget);
    final text = tester.getSemantics(find.byType(PiToolCallCard).first).getSemanticsData().label;
    expect(text, contains('执行成功'));
    result['widget'] = {'initialPumpUs': initialUs, 'terminalPumpUs': terminalUs, 'semanticChars': semanticChars, 'terminalSuccess': true};
    output.writeAsStringSync(jsonEncode(result));
    print(jsonEncode({'widget': result['widget']}));
    semantics.dispose();
    await tester.pumpWidget(const SizedBox());
  });
}

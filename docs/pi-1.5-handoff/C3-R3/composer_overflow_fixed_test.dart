import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:pipocket/ui/chat.dart';

void main() {
  testWidgets('composer keeps long runtime statistics within phone width', (tester) async {
    final controller = TextEditingController();
    final focus = FocusNode();
    var clicked = false;
    addTearDown(controller.dispose);
    addTearDown(focus.dispose);
    tester.view.physicalSize = const Size(360, 800);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    await tester.pumpWidget(MaterialApp(home: Scaffold(body: Center(
      child: SizedBox(width: 320, child: PiComposer(
        controller: controller, focusNode: focus,
        onSend: () {}, onStop: () {}, streaming: true, onAttach: () {},
        hintLine: 'Enter 发送 · Shift+Enter 换行',
        statsBar: InkWell(onTap: () => clicked = true, child: Row(mainAxisSize: MainAxisSize.min, children: [
          const Icon(Icons.insights_outlined, size: 12),
          const SizedBox(width: 4),
          const Text('1 轮 · 1 步 · 10000 tok/s', style: TextStyle(fontSize: 10.5)),
          const SizedBox(width: 8),
          const Text('120 tok · 缓存命中 0.0%', style: TextStyle(fontSize: 10.5)),
        ])),
      )),
    ))));
    await tester.pump();
    expect(tester.takeException(), isNull);
    expect(find.text('1 轮 · 1 步 · 10000 tok/s'), findsOneWidget);
    expect(find.text('120 tok · 缓存命中 0.0%'), findsOneWidget);
    await tester.tap(find.text('1 轮 · 1 步 · 10000 tok/s'));
    expect(clicked, isTrue);
  });
}

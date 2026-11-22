import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:pipocket/engine_service.dart';
import 'package:pipocket/extension_ui_host.dart';

void main() {
  testWidgets('lower timeout preserves upper dialog', (tester) async {
    final bridge = EngineService.instance.extUi;
    bridge.cancelAll();
    await tester.pumpWidget(MaterialApp(
      navigatorKey: rootNavigatorKey,
      builder: (context, child) => ExtensionUiHost(child: child!),
      home: const SizedBox(),
    ));
    bridge.handle({'type': 'extension_ui_request', 'id': 'lower',
      'method': 'confirm', 'title': 'lower', 'timeout': 100});
    await tester.pump();
    bridge.handle({'type': 'extension_ui_request', 'id': 'upper',
      'method': 'confirm', 'title': 'upper'});
    await tester.pump();
    await tester.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 130)));
    await tester.pump(const Duration(milliseconds: 130));
    await tester.pumpAndSettle();
    expect(find.text('lower', skipOffstage: false), findsNothing);
    expect(find.text('upper'), findsOneWidget);
    expect(bridge.pending.keys, ['upper']);
    bridge.cancelAll();
    await tester.pumpAndSettle();
    expect(find.text('upper', skipOffstage: false), findsNothing);
    expect(tester.takeException(), isNull);
    await tester.pumpWidget(const SizedBox());
  }, timeout: const Timeout(Duration(seconds: 25)));

  testWidgets('engine cancellation closes both stacked dialogs', (tester) async {
    final bridge = EngineService.instance.extUi;
    bridge.cancelAll();
    await tester.pumpWidget(MaterialApp(
      navigatorKey: rootNavigatorKey,
      builder: (context, child) => ExtensionUiHost(child: child!),
      home: const SizedBox(),
    ));
    for (final id in ['lower', 'upper']) {
      bridge.handle({'type': 'extension_ui_request', 'id': id,
        'method': 'confirm', 'title': id, 'message': id});
      await tester.pumpAndSettle();
    }
    expect(find.text('upper'), findsNWidgets(2));
    bridge.cancelAll();
    await tester.pumpAndSettle();
    expect(find.text('lower', skipOffstage: false), findsNothing);
    expect(find.text('upper', skipOffstage: false), findsNothing);
    expect(bridge.pending, isEmpty);
    expect(tester.takeException(), isNull);
    await tester.pumpWidget(const SizedBox());
  }, timeout: const Timeout(Duration(seconds: 25)));
}

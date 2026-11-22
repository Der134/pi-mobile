import 'dart:convert';
import 'dart:io';
import 'package:pipocket/engine_service.dart';
import 'settings_override.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
// ignore: depend_on_referenced_packages
import 'package:path_provider_platform_interface/path_provider_platform_interface.dart';
import 'package:pipocket/theme.dart';
import 'package:pipocket/ui/providers_page.dart';

class _Paths extends PathProviderPlatform {
  _Paths(this.path);
  final String path;
  @override Future<String?> getApplicationSupportPath() async => path;
}

Future<void> saveThroughSheet(WidgetTester tester, String? url) async {
  await tester.pumpAndSettle();
  for (var i = 0; i < 40 && find.text('更新').evaluate().isEmpty; i++) {
    await tester.runAsync(() async { await Future<void>.delayed(const Duration(milliseconds: 20)); });
    await tester.pump();
  }
  expect(find.text('更新'), findsWidgets);
  await tester.tap(find.text('更新').first);
  await tester.pumpAndSettle();
  final sheet = find.byType(BottomSheet);
  expect(sheet, findsOneWidget);
  await tester.enterText(find.descendant(of: sheet, matching: find.byType(TextField)).first, 'synthetic-ds4-produced-key');
  await tester.tap(find.text('高级设置（Base URL / 供应商参数）'));
  await tester.pumpAndSettle();
  await tester.enterText(find.descendant(of: sheet, matching: find.byType(TextField)).at(1), url ?? '');
  tester.view.viewInsets = const FakeViewPadding(bottom: 280);
  await tester.pumpAndSettle();
  await tester.runAsync(() async {
    await tester.tap(find.text('保存'));
    await Future<void>.delayed(const Duration(milliseconds: 100));
  });
  tester.view.viewInsets = FakeViewPadding.zero;
  await tester.pump();
  await tester.pumpAndSettle();
  expect(tester.takeException(), isNull);
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  late Directory support;
  late PathProviderPlatform original;
  setUp(() {
    final priorTransaction = EngineService.debugSettingsTransactionOverride;
    EngineService.debugSettingsTransactionOverride = passthroughSettingsTransaction;
    addTearDown(() => EngineService.debugSettingsTransactionOverride = priorTransaction);
    final root = Platform.environment['C4_PROVIDER_FIX_ROOT']!;
    support = Directory('$root/fixture-${DateTime.now().microsecondsSinceEpoch}')..createSync();
    original = PathProviderPlatform.instance;
    PathProviderPlatform.instance = _Paths(support.path);
    final home = Directory('${support.path}/pihome')..createSync();
    File('$root/models.seed.json').copySync('${home.path}/models.json');
    File('${home.path}/auth.json').writeAsStringSync(jsonEncode({'openai': {'type': 'api_key', 'key': 'synthetic-ds4-produced'}}));
  });
  tearDown(() { PathProviderPlatform.instance = original; });

  for (final clear in [false, true]) {
    testWidgets('produced fixture provider ${clear ? 'clear' : 'save'} -> disk -> reopen consumer', (tester) async {
      tester.view.physicalSize = const Size(1100, 1200);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);
      addTearDown(tester.view.resetViewInsets);
      await tester.pumpWidget(MaterialApp(theme: buildThemeData(PiTokens.fallback).copyWith(splashFactory: NoSplash.splashFactory), home: const ProviderCatalogPage()));
      final url = clear ? '' : 'http://127.0.0.1:9/ds4-produced-url';
      await saveThroughSheet(tester, url);
      final actual = jsonDecode(File('${support.path}/pihome/models.json').readAsStringSync()) as Map<String, dynamic>;
      final expected = jsonDecode(File('${Platform.environment['C4_PROVIDER_FIX_ROOT']}/models.seed.json').readAsStringSync()) as Map<String, dynamic>;
      final provider = (expected['providers'] as Map)['openai'] as Map;
      if (clear) { provider.remove('baseUrl'); } else { provider['baseUrl'] = url; }
      expect(actual, expected);
      await tester.pumpWidget(const SizedBox.shrink());
      await tester.pumpAndSettle();
      await tester.pumpWidget(MaterialApp(theme: buildThemeData(PiTokens.fallback).copyWith(splashFactory: NoSplash.splashFactory), home: const ProviderCatalogPage()));
      await tester.pumpAndSettle();
      for (var i = 0; i < 40 && find.text('更新').evaluate().isEmpty; i++) {
        await tester.runAsync(() async { await Future<void>.delayed(const Duration(milliseconds: 20)); });
        await tester.pump();
      }
      expect(find.text('更新'), findsWidgets);
      if (clear) {
        expect(find.textContaining('Base URL 已覆盖'), findsNothing);
      } else {
        expect(find.textContaining('Base URL 已覆盖'), findsWidgets);
      }
      await tester.pumpWidget(const SizedBox.shrink());
      await tester.pumpAndSettle();
    });
  }
}

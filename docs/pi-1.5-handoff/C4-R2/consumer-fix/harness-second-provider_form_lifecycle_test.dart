import 'dart:convert';
import 'dart:io';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
// ignore: depend_on_referenced_packages
import 'package:path_provider_platform_interface/path_provider_platform_interface.dart';
import 'package:pipocket/theme.dart';
import 'package:pipocket/settings_manager.dart';
import 'package:pipocket/ui/providers_page.dart';

class _Paths extends PathProviderPlatform {
  _Paths(this.path);
  final String path;
  @override Future<String?> getApplicationSupportPath() async => path;
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  late Directory support;
  late PathProviderPlatform original;
  setUp(() {
    final root = Platform.environment['C4_PROVIDER_FIX_ROOT']!;
    support = Directory('$root/fixture-${DateTime.now().microsecondsSinceEpoch}')..createSync();
    original = PathProviderPlatform.instance;
    PathProviderPlatform.instance = _Paths(support.path);
    final home = Directory('${support.path}/pihome')..createSync();
    File('$root/models.seed.json').copySync('${home.path}/models.json');
    File('${home.path}/auth.json').writeAsStringSync(jsonEncode({'openai': {'type': 'api_key', 'key': 'synthetic-c4-fixture'}}));
  });
  tearDown(() { PathProviderPlatform.instance = original; });

  for (final clear in [false, true]) {
    testWidgets('provider ${clear ? 'clear' : 'save'} survives keyboard and sheet exit', (tester) async {
      tester.view.physicalSize = const Size(1100, 1200);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);
      addTearDown(tester.view.resetViewInsets);
      await tester.pumpWidget(MaterialApp(theme: buildThemeData(PiTokens.fallback), home: const ProviderCatalogPage()));
      await tester.runAsync(() async { await Future<void>.delayed(const Duration(milliseconds: 100)); });
      await tester.pumpAndSettle();
      await tester.runAsync(() async { expect((await SettingsManager.instance.configuredProviders()).keys, contains('openai')); });
      await tester.pumpAndSettle();
      print(tester.widgetList<Text>(find.byType(Text)).map((t) => t.data).toList());
      await tester.ensureVisible(find.text('更新'));
      await tester.tap(find.text('更新'));
      await tester.pumpAndSettle();
      final sheet = find.byType(BottomSheet);
      await tester.enterText(find.descendant(of: sheet, matching: find.byType(TextField)).first, 'synthetic-c4-form-save');
      await tester.tap(find.text('高级设置（Base URL / 供应商参数）'));
      await tester.pumpAndSettle();
      final url = clear ? '' : 'http://127.0.0.1:1/c4-r2-ui';
      await tester.enterText(find.descendant(of: sheet, matching: find.byType(TextField)).at(1), url);
      tester.view.viewInsets = const FakeViewPadding(bottom: 280);
      await tester.pumpAndSettle();
      await tester.tap(find.text('保存'));
      await tester.runAsync(() async { await Future<void>.delayed(const Duration(milliseconds: 100)); });
      tester.view.viewInsets = FakeViewPadding.zero;
      await tester.pump();
      await tester.pumpAndSettle();
      expect(tester.takeException(), isNull);
      expect(sheet, findsNothing);
      final actual = jsonDecode(File('${support.path}/pihome/models.json').readAsStringSync()) as Map<String, dynamic>;
      final expected = jsonDecode(File('${Platform.environment['C4_PROVIDER_FIX_ROOT']}/models.seed.json').readAsStringSync()) as Map<String, dynamic>;
      final provider = (expected['providers'] as Map)['openai'] as Map;
      if (clear) { provider.remove('baseUrl'); } else { provider['baseUrl'] = url; }
      expect(actual, expected);
      await tester.pumpWidget(const SizedBox.shrink());
      await tester.pumpAndSettle();
    });
  }
}

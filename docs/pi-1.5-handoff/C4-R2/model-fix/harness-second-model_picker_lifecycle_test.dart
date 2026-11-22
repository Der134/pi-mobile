import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
// ignore: depend_on_referenced_packages
import 'package:path_provider_platform_interface/path_provider_platform_interface.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:pipocket/chat_page.dart';
import 'package:pipocket/engine_service.dart';
import 'package:pipocket/engine_setup.dart';
import 'package:pipocket/theme.dart';

class _Paths extends PathProviderPlatform {
  _Paths(this.path);
  final String path;
  @override Future<String?> getApplicationSupportPath() async => path;
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  testWidgets('actual chat model search selection survives sheet exit', (tester) async {
    final root = Directory(Platform.environment['C4_MODEL_FIX_ROOT']!);
    final support = Directory('${root.path}/widget-support')..createSync();
    final original = PathProviderPlatform.instance;
    PathProviderPlatform.instance = _Paths(support.path);
    SharedPreferences.setMockInitialValues({});
    addTearDown(() { PathProviderPlatform.instance = original; });
    void put(String relative, String value) {
      final f = File('${support.path}/$relative');
      f.parent.createSync(recursive: true);
      f.writeAsStringSync(value);
    }
    String markerHash(String text) {
      var value = 0xcbf29ce484222325;
      for (final byte in utf8.encode(text)) { value = ((value ^ byte) * 0x100000001b3) & 0xffffffffffffffff; }
      return value.toRadixString(16).padLeft(16, '0');
    }
    final cli = File('${root.path}/fixture-engine.js').readAsStringSync();
    put('pi-apk/dist/bundle/cli.js', cli);
    for (final p in ['pi-apk/dist/core/agent-session.js', 'pi-apk/dist/modes/rpc/rpc-mode.js', 'pi-apk/node_modules/jiti/package.json', 'npm/lib/cli.js']) { put(p, '{}'); }
    put('pi-apk/package.json', '{"version":"1.5.0"}');
    put('npm/package.json', '{"version":"1.0.0"}');
    put('npm/bin/npm-cli.js', '// isolated fake npm');
    put('.engine-assets-active.json', jsonEncode({'assetVersion':13, 'piVersion':'1.5.0', 'npmVersion':'1.0.0',
      'piArchiveHash':'synthetic-model-picker-fixture', 'npmArchiveHash':'synthetic-model-picker-fixture',
      'piCliHash':markerHash(cli), 'npmCliHash':markerHash('// isolated fake npm')}));
    for (final name in EngineSetup.engineAssets) { put('node_libs/$name', 'fixture'); }
    final native = Directory('${support.path}/native')..createSync();
    File('D:/Programs/nodejs/node.EXE').copySync('${native.path}/libnode.so');
    const nativeChannel = MethodChannel('pipocket/native');
    const foreground = MethodChannel('pipocket/engine_fg');
    tester.binding.defaultBinaryMessenger.setMockMethodCallHandler(nativeChannel, (call) async => native.path);
    tester.binding.defaultBinaryMessenger.setMockMethodCallHandler(foreground, (call) async => call.method=='notificationState' ? {'sdkInt':0,'granted':true} : true);
    tester.binding.defaultBinaryMessenger.setMockMessageHandler('flutter/assets', (message) async {
      final key = utf8.decode(message!.buffer.asUint8List(message.offsetInBytes, message.lengthInBytes));
      if (key=='assets/engine/engine_manifest.json') {
        return ByteData.sublistView(Uint8List.fromList(utf8.encode('{"assetVersion":13,"piVersion":"1.5.0"}')));
      }
      return null;
    });
    tester.view.physicalSize = const Size(1100, 1400);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    addTearDown(tester.view.resetViewInsets);
    addTearDown(() async { await EngineService.instance.stop(); });
    await tester.runAsync(() => EngineService.instance.start());
    expect(EngineService.instance.isRunning, isTrue);
    await tester.pumpWidget(MaterialApp(theme: buildThemeData(PiTokens.fallback).copyWith(splashFactory: NoSplash.splashFactory), home: const ChatPage()));
    for (var i=0;i<30 && find.text('openai · gpt-4o-mini').evaluate().isEmpty;i++) {
      await tester.runAsync(() => Future<void>.delayed(const Duration(milliseconds:20)));
      await tester.pump();
    }
    await tester.pumpAndSettle();
    await tester.tap(find.text('openai · gpt-4o-mini').first);
    for (var i=0;i<30 && find.text('选择模型').evaluate().isEmpty;i++) {
      await tester.runAsync(() => Future<void>.delayed(const Duration(milliseconds:20)));
      await tester.pump();
    }
    await tester.pumpAndSettle();
    expect(find.text('C4 R2 preserved override'), findsOneWidget);
    final search=find.descendant(of: find.byType(BottomSheet), matching: find.byType(TextField));
    await tester.enterText(search, 'probe-c4');
    tester.view.viewInsets=const FakeViewPadding(bottom:280);
    await tester.pumpAndSettle();
    expect(find.text('C4 R2 isolated fake model'), findsOneWidget);
    await tester.runAsync(() async {
      await tester.tap(find.text('openai/probe-c4-r2-model'));
      await Future<void>.delayed(const Duration(milliseconds:100));
    });
    tester.view.viewInsets=FakeViewPadding.zero;
    await tester.pump();
    await tester.pumpAndSettle();
    expect(tester.takeException(), isNull);
    expect(find.byType(BottomSheet), findsNothing);
    for (var i=0;i<30;i++) {
      await tester.runAsync(() => Future<void>.delayed(const Duration(milliseconds:20)));
      await tester.pump();
    }
    final settings=jsonDecode(File('${support.path}/pihome/settings.json').readAsStringSync()) as Map;
    expect(settings['defaultProvider'], 'openai');
    expect(settings['defaultModel'], 'probe-c4-r2-model');
    expect(File('${support.path}/commands.jsonl').readAsStringSync(), contains('"type":"set_model"'));
    await tester.pumpWidget(const SizedBox.shrink());
    await tester.pumpAndSettle();
  });
}

import 'dart:convert';
import 'dart:io';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
// ignore: depend_on_referenced_packages
import 'package:path_provider_platform_interface/path_provider_platform_interface.dart';
import 'package:pipocket/engine_setup.dart';

class StackProbePaths extends PathProviderPlatform {
  StackProbePaths(this.path);
  final String path;
  @override Future<String?> getApplicationSupportPath() async => path;
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  test('public ensureLens keeps original asset failure stack with recovery hint', () async {
    final oldPaths = PathProviderPlatform.instance;
    final support = Directory(Platform.environment['R1_STACK_SUPPORT']!)..createSync(recursive: true);
    PathProviderPlatform.instance = StackProbePaths(support.path);
    final messenger = TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger;
    rootBundle.evict('assets/engine/lens-assets-manifest.json');
    messenger.setMockMessageHandler('flutter/assets', (message) async {
      final key = utf8.decode(message!.buffer.asUint8List(message.offsetInBytes, message.lengthInBytes));
      if (key == 'assets/engine/lens-assets-manifest.json') {
        return ByteData.sublistView(Uint8List.fromList(utf8.encode('{}')));
      }
      if (key == 'assets/engine/lens-assets.tgz') {
        return ByteData.sublistView(File(key).readAsBytesSync());
      }
      return null;
    });
    Object? failure;
    StackTrace? trace;
    try {
      await EngineSetup.ensureLens('${support.path}/unused-native');
    } catch (error, stack) {
      failure = error;
      trace = stack;
    } finally {
      PathProviderPlatform.instance = oldPaths;
      messenger.setMockMessageHandler('flutter/assets', null);
      rootBundle.evict('assets/engine/lens-assets-manifest.json');
    }
    expect(failure, isA<StateError>());
    expect('$failure', contains('重置引擎资产'));
    print('ORIGINAL-STACK-FIRST ${trace.toString().split('\n').first}');
    expect(trace.toString().split('\n').first, contains('LensAssets._ensureOnce'));
  });
}

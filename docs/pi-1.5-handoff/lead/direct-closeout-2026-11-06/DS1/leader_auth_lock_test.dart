import 'dart:convert';
import 'dart:io';

import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
// ignore: depend_on_referenced_packages
import 'package:path_provider_platform_interface/path_provider_platform_interface.dart';
import 'package:pipocket/engine_service.dart';
import 'package:pipocket/settings_manager.dart';

class AuthPaths extends PathProviderPlatform {
  AuthPaths(this.path);
  final String path;
  @override Future<String?> getApplicationSupportPath() async => path;
}

void copyTree(Directory from, Directory to) {
  to.createSync(recursive: true);
  for (final entry in from.listSync(recursive: true, followLinks: false)) {
    final path = '${to.path}${entry.path.substring(from.path.length)}';
    if (entry is Directory) Directory(path).createSync(recursive: true);
    if (entry is File) {
      File(path).parent.createSync(recursive: true);
      entry.copySync(path);
    }
  }
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  final root = Directory(Platform.environment['DS1_CLOSEOUT_ROOT']!);
  final phase = Platform.environment['DS1_AUTH_PHASE']!;
  final fixtures = Directory('${root.path}/fixtures');
  final node = Platform.environment['DS1_CLOSEOUT_NODE']!;
  final config = jsonDecode(File('${fixtures.path}/cases.json').readAsStringSync()) as Map;
  final messenger = TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger;
  final originalPaths = PathProviderPlatform.instance;
  messenger.setMockMethodCallHandler(const MethodChannel('pipocket/native'),
      (call) async => '${fixtures.path}/native');
  messenger.setMockMessageHandler('flutter/assets', (data) async {
    final key = utf8.decode(data!.buffer.asUint8List(data.offsetInBytes, data.lengthInBytes));
    if (key != 'assets/engine/engine_manifest.json') return null;
    final bytes = Uint8List.fromList(utf8.encode(jsonEncode({'assetVersion':13,'piVersion':config['piVersion']})));
    return ByteData.view(bytes.buffer);
  });
  tearDownAll(() {
    messenger.setMockMessageHandler('flutter/assets', null);
    messenger.setMockMethodCallHandler(const MethodChannel('pipocket/native'), null);
    PathProviderPlatform.instance = originalPaths;
  });

  for (final action in ['save', 'delete', 'async-stale']) {
    test('auth $action shares the actual FileAuthStorageBackend lock', () async {
      final support = Directory('${root.path}/auth-$phase-$action/support');
      copyTree(Directory('${fixtures.path}/pristine/pi-apk'), Directory('${support.path}/pi-apk'));
      copyTree(Directory('${fixtures.path}/pristine/npm'), Directory('${support.path}/npm'));
      File('${fixtures.path}/pristine/marker-valid.json').copySync('${support.path}/.engine-assets-active.json');
      PathProviderPlatform.instance = AuthPaths(support.path);
      final auth = File('${support.path}/pihome/auth.json')..createSync(recursive: true);
      auth.writeAsStringSync(jsonEncode({'probe-original': {'type':'api_key','key':'LOCAL_FAUX_VALUE'}}));
      final actor = File('${support.parent.path}/auth-holder.mjs')..writeAsStringSync(r'''
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
const [modulePath,target,flag,hold,mode]=process.argv.slice(2);
const {FileAuthStorageBackend}=await import(pathToFileURL(modulePath).href);
const store=new FileAuthStorageBackend(target);
const update=async(text)=>{
  const value=JSON.parse(text); value['probe-real-pi']={type:'api_key',key:'LOCAL_FAUX_PI_VALUE'};
  fs.writeFileSync(flag,'held');
  await new Promise(resolve=>setTimeout(resolve,Number(hold)));
  return {result:null,next:JSON.stringify(value)};
};
if(mode==='async') await store.withLockAsync(update);
else store.withLock(text=>{
  const value=JSON.parse(text);value['probe-real-pi']={type:'api_key',key:'LOCAL_FAUX_PI_VALUE'};
  fs.writeFileSync(flag,'held');
  Atomics.wait(new Int32Array(new SharedArrayBuffer(4)),0,0,Number(hold));
  return {result:null,next:JSON.stringify(value)};
});
''');
      final flag = File('${support.parent.path}/auth-held.flag');
      final holder = await Process.start(node,[actor.path,
        '${support.path}/pi-apk/dist/core/auth-storage.js', auth.path, flag.path,
        action == 'async-stale' ? '14000' : '4000', action == 'async-stale' ? 'async' : 'sync']);
      final outDone = holder.stdout.drain<void>();
      final errDone = holder.stderr.transform(utf8.decoder).join();
      var exited = false;
      final exitFuture = holder.exitCode.then((code) { exited=true;return code; });
      try {
        final limit = DateTime.now().add(const Duration(seconds:8));
        while (!flag.existsSync() && !exited && DateTime.now().isBefore(limit)) {
          await Future<void>.delayed(const Duration(milliseconds:10));
        }
        expect(flag.existsSync(),true);
        if(action=='async-stale') await Future<void>.delayed(const Duration(milliseconds:11200));
        final before = auth.readAsStringSync();
        var completed=false;
        Object? error;
        Future<void> operation;
        if(action=='save') {
          operation=SettingsManager.instance.saveProviderCredential('probe-app','LOCAL_FAUX_APP_VALUE');
        } else if(action=='delete') {
          operation=SettingsManager.instance.deleteProviderCredential('probe-original');
        } else {
          operation=EngineService.instance.settingsTransaction(auth,(text) {
            final value=jsonDecode(text!) as Map<String,dynamic>;
            value['probe-app']={'type':'api_key','key':'LOCAL_FAUX_APP_VALUE'};
            return jsonEncode(value);
          });
        }
        final work=operation.then((_) {completed=true;},onError:(Object e,StackTrace _) {error=e;completed=true;});
        await Future<void>.delayed(const Duration(milliseconds:500));
        final unchanged=auth.readAsStringSync()==before;
        final alive=!exited;
        final locked=Directory('${auth.path}.lock').existsSync();
        final completedDuring=completed;
        await work;
        final exit=await exitFuture;
        await outDone;
        final stderr=await errDone;
        final after=jsonDecode(auth.readAsStringSync()) as Map;
        final proof={
          'action':action,'holderStillAliveDuringObservation':alive,'lockStillExistsDuringObservation':locked,
          'bytesUnchangedDuringLock':unchanged,'completedDuringLock':completedDuring,
          'operationFailed':error!=null,'errorType':error?.runtimeType.toString(),
          'holderExit':exit,'holderStderr':stderr,
          'preservedRealPiEntry':after.containsKey('probe-real-pi'),
          'preservedOriginalEntry':after.containsKey('probe-original'),
          'savedAppEntry':after.containsKey('probe-app'),
          'scope':'Actual FileAuthStorageBackend sync/async holder + actual SettingsManager/EngineService, self-created fake credentials; no credential content logged, no device/model/network',
        };
        File('${root.path}/auth-$phase-$action-proof.json').writeAsStringSync(jsonEncode(proof));
        print('OBSERVATION ${jsonEncode(proof)}');
        expect(exit,0);
        expect(error,null);
        expect(unchanged,true);
        expect(after.containsKey('probe-real-pi'),true);
        expect(after.containsKey('probe-original'),action!='delete');
        if(action!='delete') expect(after.containsKey('probe-app'),true);
      } finally {
        if(!exited) holder.kill();
      }
    }, timeout: const Timeout(Duration(seconds:90)));
  }
}

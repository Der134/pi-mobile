import 'dart:convert';
import 'dart:io';

import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
// ignore: depend_on_referenced_packages
import 'package:path_provider_platform_interface/path_provider_platform_interface.dart';
import 'package:pipocket/engine_runtime_deps.dart';
import 'package:pipocket/engine_service.dart';

class FirstPaths extends PathProviderPlatform {
  FirstPaths(this.path);
  final String path;
  @override Future<String?> getApplicationSupportPath() async => path;
}
class FirstNative extends EnginePlatform {
  FirstNative(this.path);
  final String path;
  @override Future<String> nativeLibraryDir() async => path;
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  test('actual pi first creation locks before reading and applying change', () async {
    final root = Directory(Platform.environment['DS1_CLOSEOUT_ROOT']!);
    final phase = Platform.environment['DS1_CREATE_PHASE']!;
    final support = Directory('${root.path}/engine-create-$phase/support');
    final pristine = Directory('${root.path}/fixtures/pristine');
    support.createSync(recursive:true);
    for(final name in ['pi-apk','npm']) {
      final from=Directory('${pristine.path}/$name');
      for(final entry in from.listSync(recursive:true,followLinks:false)) {
        final path='${support.path}/$name${entry.path.substring(from.path.length)}';
        if(entry is Directory) Directory(path).createSync(recursive:true);
        if(entry is File) { File(path).parent.createSync(recursive:true);entry.copySync(path); }
      }
    }
    File('${pristine.path}/marker-valid.json').copySync('${support.path}/.engine-assets-active.json');
    final home=Directory('${support.path}/pihome')..createSync(recursive:true);
    final settings=File('${home.path}/settings.json');
    expect(settings.existsSync(),false);
    final config=jsonDecode(File('${root.path}/fixtures/cases.json').readAsStringSync()) as Map;
    final messenger=TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger;
    final original=PathProviderPlatform.instance;
    PathProviderPlatform.instance=FirstPaths(support.path);
    messenger.setMockMessageHandler('flutter/assets',(data) async {
      final key=utf8.decode(data!.buffer.asUint8List(data.offsetInBytes,data.lengthInBytes));
      if(key!='assets/engine/engine_manifest.json') return null;
      final bytes=Uint8List.fromList(utf8.encode(jsonEncode({'assetVersion':13,'piVersion':config['piVersion']})));
      return ByteData.view(bytes.buffer);
    });
    final flag=File('${support.parent.path}/first-held.flag');
    final script=File('${support.parent.path}/first-holder.mjs')..writeAsStringSync(r'''
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const [module,target,flag]=process.argv.slice(2);
const {FileSettingsStorage}=await import(pathToFileURL(module).href);
new FileSettingsStorage(path.dirname(target),path.dirname(target)).withLock('global',text=>{
  const value=text===undefined?{}:JSON.parse(text);value.realPiFirst=1;
  fs.writeFileSync(flag,'callback-started');
  Atomics.wait(new Int32Array(new SharedArrayBuffer(4)),0,0,3000);
  return JSON.stringify(value);
});
''');
    final holder=await Process.start(Platform.environment['DS1_CLOSEOUT_NODE']!,[
      script.path,'${root.path}/engine-module/pi-apk/dist/core/settings-manager.js',settings.path,flag.path]);
    final outDone=holder.stdout.drain<void>();final errDone=holder.stderr.transform(utf8.decoder).join();
    var exited=false;
    final exitFuture=holder.exitCode.then((code){exited=true;return code;});
    try {
      final deadline=DateTime.now().add(const Duration(seconds:8));
      while(!flag.existsSync()&&!exited&&DateTime.now().isBefore(deadline)) {
        await Future<void>.delayed(const Duration(milliseconds:10));
      }
      expect(flag.existsSync(),true);
      final lockBefore=Directory('${settings.path}.lock').existsSync();
      final service=EngineService(platform:FirstNative('${root.path}/fixtures/native'));
      var complete=false;Object? error;
      final work=service.settingsTransaction(settings,(text) {
        final value=text==null?<String,dynamic>{}:jsonDecode(text) as Map<String,dynamic>;
        value['appFirst']=1;return jsonEncode(value);
      }).then((_) {complete=true;},onError:(Object e,StackTrace _) {complete=true;error=e;});
      await Future<void>.delayed(const Duration(milliseconds:500));
      final unchanged=!settings.existsSync();final alive=!exited;final completedDuring=complete;
      await work;
      final code=await exitFuture;await outDone;final stderr=await errDone;
      final after=jsonDecode(settings.readAsStringSync()) as Map;
      final proof={
        'fileInitiallyMissing':true,'lockBeforeApp':lockBefore,'holderAliveDuringObservation':alive,
        'bytesUnchangedDuringCallback':unchanged,'appCompletedDuringCallback':completedDuring,
        'holderExit':code,'holderStderr':stderr,'appErrorType':error?.runtimeType.toString(),
        'hasPiField':after['realPiFirst']==1,'hasAppField':after['appFirst']==1,
        'scope':'Actual FileSettingsStorage module first-create path plus actual EngineService/proper-lockfile helper; fake path/native boundary, no device/model/user configuration',
      };
      File('${root.path}/engine-create-$phase-proof.json').writeAsStringSync(jsonEncode(proof));
      print('OBSERVATION ${jsonEncode(proof)}');
      expect(code,0);expect(error,null);expect(lockBefore,true);expect(unchanged,true);
      expect(after['realPiFirst']==1,true);expect(after['appFirst']==1,true);
    } finally {
      if(!exited) holder.kill();
      messenger.setMockMessageHandler('flutter/assets',null);
      PathProviderPlatform.instance=original;
    }
  },timeout:const Timeout(Duration(seconds:90)));
}

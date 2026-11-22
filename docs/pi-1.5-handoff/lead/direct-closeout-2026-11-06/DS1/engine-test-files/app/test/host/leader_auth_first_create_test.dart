import 'dart:convert';
import 'dart:io';

import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
// ignore: depend_on_referenced_packages
import 'package:path_provider_platform_interface/path_provider_platform_interface.dart';
import 'package:pipocket/engine_runtime_deps.dart';
import 'package:pipocket/engine_service.dart';

class InitPaths extends PathProviderPlatform {
  InitPaths(this.path);
  final String path;
  @override Future<String?> getApplicationSupportPath() async => path;
}
class InitNative extends EnginePlatform {
  InitNative(this.path);
  final String path;
  @override Future<String> nativeLibraryDir() async => path;
}

void copyRuntime(Directory from, Directory to) {
  to.createSync(recursive:true);
  for(final entry in from.listSync(recursive:true,followLinks:false)) {
    final path='${to.path}${entry.path.substring(from.path.length)}';
    if(entry is Directory) Directory(path).createSync(recursive:true);
    if(entry is File) {File(path).parent.createSync(recursive:true);entry.copySync(path);}
  }
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  for(final mode in ['sync','async']) {
    test('auth $mode creates missing file only after acquiring its own lock', () async {
      final root=Directory(Platform.environment['DS1_CLOSEOUT_ROOT']!);
      final phase=Platform.environment['DS1_AUTH_CREATE_PHASE']!;
      final base=Directory('${root.path}/auth-init-$phase-$mode')..createSync(recursive:true);
      final support=Directory('${base.path}/runtime-support');
      copyRuntime(Directory('${root.path}/fixtures/pristine/pi-apk'),Directory('${support.path}/pi-apk'));
      copyRuntime(Directory('${root.path}/fixtures/pristine/npm'),Directory('${support.path}/npm'));
      File('${root.path}/fixtures/pristine/marker-valid.json').copySync('${support.path}/.engine-assets-active.json');
      final auth=File('${base.path}/auth.json');
      expect(auth.existsSync(),false);
      final start=File('${base.path}/begin.flag');
      final entered=File('${base.path}/entry-returned.flag');
      final result=File('${base.path}/actor.json');
      final actor=File('${base.path}/actor.mjs')..writeAsStringSync(r'''
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
const [module,target,start,entered,result,mode]=process.argv.slice(2);
const {FileAuthStorageBackend}=await import(pathToFileURL(module).href);
while(!fs.existsSync(start)) await new Promise(resolve=>setTimeout(resolve,10));
const store=new FileAuthStorageBackend(target);
let callbackCalled=false,errorCode=null;
const update=text=>{
  callbackCalled=true;
  const value=text===undefined?{}:JSON.parse(text);value.probePi=1;
  return {result:null,next:JSON.stringify(value)};
};
if(mode==='sync'){
  try{store.withLock(update);}catch(e){errorCode=e.code??e.name;}
  fs.writeFileSync(entered,'sync-entry-returned');
}else{
  const pending=store.withLockAsync(update);
  fs.writeFileSync(entered,'async-entry-returned');
  try{await pending;}catch(e){errorCode=e.code??e.name;}
}
fs.writeFileSync(result,JSON.stringify({callbackCalled,errorCode}));
''');
      final config=jsonDecode(File('${root.path}/fixtures/cases.json').readAsStringSync()) as Map;
      final messenger=TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger;
      final original=PathProviderPlatform.instance;
      PathProviderPlatform.instance=InitPaths(support.path);
      messenger.setMockMessageHandler('flutter/assets',(data) async{
        final key=utf8.decode(data!.buffer.asUint8List(data.offsetInBytes,data.lengthInBytes));
        if(key!='assets/engine/engine_manifest.json')return null;
        final bytes=Uint8List.fromList(utf8.encode(jsonEncode({'assetVersion':13,'piVersion':config['piVersion']})));
        return ByteData.view(bytes.buffer);
      });
      final holder=await Process.start(Platform.environment['DS1_CLOSEOUT_NODE']!,[
        actor.path,'${root.path}/engine-module/pi-apk/dist/core/auth-storage.js',auth.path,
        start.path,entered.path,result.path,mode]);
      final outDone=holder.stdout.drain<void>();final errDone=holder.stderr.transform(utf8.decoder).join();
      var finished=false;final exitFuture=holder.exitCode.then((code){finished=true;return code;});
      var fileAbsentDuringLock=false;var entrySeen=false;
      try{
        final service=EngineService(platform:InitNative('${root.path}/fixtures/native'));
        await service.settingsTransaction(auth,(text){
          expect(text,null);
          start.writeAsStringSync('app-has-actual-common-lock');
          final limit=DateTime.now().add(const Duration(seconds:6));
          while(!entered.existsSync()&&DateTime.now().isBefore(limit)){sleep(const Duration(milliseconds:10));}
          entrySeen=entered.existsSync();
          fileAbsentDuringLock=!auth.existsSync();
          return '{"probeApp":1}';
        });
        final exit=await exitFuture;await outDone;final stderr=await errDone;
        final actorResult=jsonDecode(result.readAsStringSync()) as Map;
        final content=jsonDecode(auth.readAsStringSync()) as Map;
        final proof={
          'mode':mode,'entryReturnedWhileAppHeldLock':entrySeen,
          'fileRemainedMissingBeforeOwnerCommit':fileAbsentDuringLock,
          'actorExit':exit,'actorStderr':stderr,'actorCallbackCalled':actorResult['callbackCalled'],
          'actorErrorCode':actorResult['errorCode'],'appEntryKept':content['probeApp']==1,
          'piEntryPresent':content['probePi']==1,
          'scope':'Actual FileAuthStorageBackend sync/async entry while actual App helper owns missing target lock; self-created fake auth document outside user data, no credential content logged',
        };
        File('${root.path}/auth-init-$phase-$mode-proof.json').writeAsStringSync(jsonEncode(proof));
        print('OBSERVATION ${jsonEncode(proof)}');
        expect(exit,0);expect(entrySeen,true);expect(fileAbsentDuringLock,true);expect(content['probeApp'],1);
        if(mode=='async') expect(content['probePi'],1);
      }finally{
        if(!finished)holder.kill();
        messenger.setMockMessageHandler('flutter/assets',null);
        PathProviderPlatform.instance=original;
      }
    },timeout:const Timeout(Duration(seconds:60)));
  }
}

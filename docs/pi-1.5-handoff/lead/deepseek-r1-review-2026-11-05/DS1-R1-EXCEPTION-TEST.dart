import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
// ignore: depend_on_referenced_packages
import 'package:path_provider_platform_interface/path_provider_platform_interface.dart';
import 'package:pipocket/engine_asset_transaction.dart';
import 'package:pipocket/engine_runtime_deps.dart';
import 'package:pipocket/engine_service.dart';
import 'package:pipocket/engine_setup.dart';

class Paths extends PathProviderPlatform {
 Paths(this.path); final String path;
 @override Future<String?> getApplicationSupportPath() async => path;
}
class Native extends EnginePlatform {
 Native(this.path); final String path;
 @override Future<String> nativeLibraryDir() async => path;
}
String hash(List<int> bytes) {
 var value=0xcbf29ce484222325;
 for(final byte in bytes) {value=((value^byte)*0x100000001b3)&0xffffffffffffffff;}
 return value.toRadixString(16).padLeft(16,'0');
}
void main() {
 TestWidgetsFlutterBinding.ensureInitialized();
 test('version-mismatched existing bundle cannot justify unlocked settings write', () async {
  final root=Directory(Platform.environment['DS1_EXCEPTION_ROOT']!);
  final support=Directory('${root.path}/case/support');
  final native=Directory('${root.path}/case/native')..createSync(recursive:true);
  File(Platform.environment['DS1_EXCEPTION_NODE']!).copySync('${native.path}/libnode.so');
  final pi=Directory('${support.path}/pi-apk');
  final npm=Directory('${support.path}/npm');
  final piVersion=jsonDecode(File('${pi.path}/package.json').readAsStringSync())['version'];
  final npmVersion=jsonDecode(File('${npm.path}/package.json').readAsStringSync())['version'];
  final settings=File('${support.path}/pihome/settings.json')..createSync(recursive:true);
  settings.writeAsStringSync('{"sentinel":42}');
  File('${support.path}/.engine-assets-active.json').writeAsStringSync(jsonEncode({
    'assetVersion':13,'piVersion':piVersion,'npmVersion':npmVersion,
    'piArchiveHash':'real-W3-runtime-used-for-holder','npmArchiveHash':'archived-npm-required-entry-fixture',
    'piCliHash':hash(File('${pi.path}/dist/bundle/cli.js').readAsBytesSync()),
    'npmCliHash':hash(File('${npm.path}/bin/npm-cli.js').readAsBytesSync()),
  }));
  final installer=EngineAssetTransaction();
  final oldInstalled=installer.isBundleInstalled(support,13,piVersion as String,
   ['dist/bundle/cli.js','dist/core/agent-session.js','dist/modes/rpc/rpc-mode.js','package.json','node_modules/jiti/package.json'],
   ['bin/npm-cli.js','lib/cli.js','package.json']);
  expect(oldInstalled,true);
  final original=PathProviderPlatform.instance;
  PathProviderPlatform.instance=Paths(support.path);
  final messenger=TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger;
  messenger.setMockMessageHandler('flutter/assets',(data) async {
   final key=utf8.decode(data!.buffer.asUint8List(data.offsetInBytes,data.lengthInBytes));
   if(key!='assets/engine/engine_manifest.json') return null;
   final bytes=Uint8List.fromList(utf8.encode(jsonEncode({'assetVersion':14,'piVersion':piVersion})));
   return ByteData.view(bytes.buffer);
  });
  final holderScript=File('${root.path}/case/holder.mjs')..writeAsStringSync(r"""
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const [modulePath,target,flag]=process.argv.slice(2);
const {FileSettingsStorage}=await import(pathToFileURL(modulePath).href);
new FileSettingsStorage(path.dirname(target),path.dirname(target)).withLock('global',(text)=>{
 const settings=JSON.parse(text); settings.realPiWriter=1;
 fs.writeFileSync(flag,'held');
 Atomics.wait(new Int32Array(new SharedArrayBuffer(4)),0,0,3500);
 return JSON.stringify(settings);
});
""");
  final flag=File('${root.path}/case/held');
  final holder=await Process.start(Platform.environment['DS1_EXCEPTION_NODE']!,
    [holderScript.path,'${pi.path}/dist/core/settings-manager.js',settings.path,flag.path]);
  final holderOut=holder.stdout.drain<void>(); final holderErr=holder.stderr.transform(utf8.decoder).join();
  try {
   final deadline=DateTime.now().add(const Duration(seconds:5));
   while(!flag.existsSync()&&DateTime.now().isBefore(deadline)) {await Future<void>.delayed(const Duration(milliseconds:10));}
   expect(flag.existsSync(),true);
   Object? piCliError;
   try {await EngineSetup.piCli();} catch(e) {piCliError=e;}
   expect(piCliError,isA<EngineAssetsNotInstalledException>());
   final before=settings.readAsStringSync();
   final service=EngineService(platform:Native(native.path));
   Object? saveError;
   try {await service.settingsTransaction(settings,(text) {
     final value=jsonDecode(text!) as Map<String,dynamic>; value['appProbe']=1;return jsonEncode(value);
   });} catch(e) {saveError=e;}
   final lockStillExists=Directory('${settings.path}.lock').existsSync();
   final during=settings.readAsStringSync();
   final exit=await holder.exitCode.timeout(const Duration(seconds:6));
   await holderOut;final stderr=await holderErr;
   final after=settings.readAsStringSync();
   final result={'validOldBundleBefore':oldInstalled,'oldVersion':13,'apkWantsVersion':14,
     'actualPiCliException':piCliError.toString(),'saveError':saveError?.toString(),
     'lockStillExists':lockStillExists,'before':before,'duringLock':during,'afterPiCommit':after,
     'oldPiExit':exit,'oldPiStderr':stderr,
     'unlockedWriteObserved':lockStillExists&&jsonDecode(during)['appProbe']==1,
     'appFieldLost':jsonDecode(after)['appProbe']==null,
     'scope':'Actual archived EngineSetup.piCli + actual EngineService.settingsTransaction; fake path/native/asset-manifest boundary, real old pi FileSettingsStorage actor; no device/user data'};
   File(Platform.environment['DS1_EXCEPTION_RESULT']!).writeAsStringSync(jsonEncode(result));
   print('OBSERVATION ${jsonEncode(result)}');
   expect(result['unlockedWriteObserved'],false,reason:'Invalid version does not prove an old real pi writer absent');
  } finally {
   holder.kill();
   messenger.setMockMessageHandler('flutter/assets',null);
   PathProviderPlatform.instance=original;
  }
 });
}

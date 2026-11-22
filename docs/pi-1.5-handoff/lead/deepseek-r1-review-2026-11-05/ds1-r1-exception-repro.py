from pathlib import Path
import hashlib,json,os,subprocess,tarfile,tempfile,urllib.parse,zipfile
out=Path(__file__).resolve().parent;project=out.parents[3]
work=Path(tempfile.mkdtemp(prefix='pipocket-ds1r1-exception-review-'));repo=work/'repo'
source=project/'docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c'
with zipfile.ZipFile(source) as z:
    assert z.testzip() is None
    assert all(not Path(n).is_absolute() and '..' not in Path(n).parts and not n.endswith('.keystore') and Path(n).name!='auth.json' for n in z.namelist())
    z.extractall(repo)
ds=project/'docs/pi-1.5-handoff/deepseek-workers/DS1-R1/files'
for name in ['config_store.dart','engine_service.dart','engine_setup.dart','settings_file_lock.dart','settings_manager.dart']:
    (repo/'app/lib'/name).write_bytes((ds/'app/lib'/name).read_bytes())
runtime=work/'runtime';runtime.mkdir()
with tarfile.open(project/'docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz') as t:t.extractall(runtime,filter='data')
support=work/'case/support';support.mkdir(parents=True)
(runtime/'pi-apk').rename(support/'pi-apk')
with zipfile.ZipFile(source) as z:
    data=z.read('app/assets/engine/npm.tgz')
import io
with tarfile.open(fileobj=io.BytesIO(data)) as t:
    for rel in ['package.json','bin/npm-cli.js','lib/cli.js']:
        member=next(m for m in t.getmembers() if m.isfile() and m.name.split('/',1)[-1]==rel)
        f=support/'npm'/rel;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(t.extractfile(member).read())
pc=project/'pipocket/app/.dart_tool/package_config.json';config=json.loads(pc.read_text(encoding='utf8'))
for p in config['packages']:
    p['rootUri']=(repo/'app').as_uri()+'/' if p['name']=='pipocket' else urllib.parse.urljoin(pc.as_uri(),p['rootUri'])
(repo/'app/.dart_tool').mkdir(exist_ok=True)
(repo/'app/.dart_tool/package_config.json').write_text(json.dumps(config),encoding='utf8')
test=repo/'app/test/host/ds1_r1_exception_domain_test.dart';test.parent.mkdir(parents=True,exist_ok=True)
code=r'''import 'dart:convert';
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
'''
test.write_text(code,encoding='utf8')
(out/'DS1-R1-EXCEPTION-TEST.dart').write_text(code,encoding='utf8')
env={k:v for k,v in os.environ.items() if not any(s in k.upper() for s in ['API_KEY','TOKEN','SECRET','CREDENTIAL'])}
env.update(DS1_EXCEPTION_ROOT=str(work),DS1_EXCEPTION_NODE='D:/Programs/nodejs/node.exe',DS1_EXCEPTION_RESULT=str(out/'DS1-R1-EXCEPTION-PROOF.json'))
cmd=['F:/flutter-sdk/bin/flutter.bat','test','--no-pub','--reporter','expanded','--concurrency=1','test/host/ds1_r1_exception_domain_test.dart']
p=subprocess.run(cmd,cwd=repo/'app',env=env,capture_output=True,timeout=75)
(out/'DS1-R1-EXCEPTION.stdout').write_bytes(p.stdout);(out/'DS1-R1-EXCEPTION.stderr').write_bytes(p.stderr)
(out/'DS1-R1-EXCEPTION-COMMAND.json').write_text(json.dumps({'command':cmd,'cwd':str(repo/'app'),'root':str(work),'exit':p.returncode,'testSha256':hashlib.sha256(test.read_bytes()).hexdigest()},indent=2),encoding='utf8')
print(json.dumps({'exit':p.returncode,'proofExists':(out/'DS1-R1-EXCEPTION-PROOF.json').exists(),'work':str(work)}))

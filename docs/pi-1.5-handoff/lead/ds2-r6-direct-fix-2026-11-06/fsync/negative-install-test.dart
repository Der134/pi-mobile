import 'dart:convert';
import 'dart:io';
import 'entry-fix.dart' as r1;
import 'entry-fix-r2.dart' as r2;

Future<void> main(List<String> args) async {
  final support=Directory(args[0]);
  if(support.existsSync()) throw StateError('support already exists');
  await support.create(recursive:true);
  const p=['dist/bundle/cli.js','dist/core/agent-session.js','dist/modes/rpc/rpc-mode.js','package.json','node_modules/jiti/package.json'];
  const n=['bin/npm-cli.js','lib/cli.js','package.json'];
  final pi=await File('assets/engine/pi.tgz').readAsBytes();
  final dup=await File(args[1]).readAsBytes();
  final missing=await File(args[2]).readAsBytes();
  final before=r1.EngineAssetTransaction(), after=r2.EngineAssetTransaction();
  final watch=Stopwatch()..start();
  await before.installBundle(support,piTgz:pi,npmTgz:dup,assetVersion:16,piVersion:'1.5.0',piRequired:p,npmRequired:n);
  if(!before.isBundleInstalled(support,16,'1.5.0',p,n)) throw StateError('R1 duplicated archive unexpectedly rejected');
  final r1Ms=watch.elapsedMilliseconds;
  final marker=File('${support.path}/.engine-assets-active.json');
  final entry=File('${support.path}/npm/lib/cli.js');
  final piCli=File('${support.path}/pi-apk/dist/bundle/cli.js');
  final captured=[base64Encode(await marker.readAsBytes()),base64Encode(await entry.readAsBytes()),base64Encode(await piCli.readAsBytes())];
  Future<bool> preserved() async =>
    base64Encode(await marker.readAsBytes())==captured[0] &&
    base64Encode(await entry.readAsBytes())==captured[1] &&
    base64Encode(await piCli.readAsBytes())==captured[2] &&
    !File('${support.path}/.engine-assets-journal.json').existsSync();
  Future<Map<String,dynamic>> rejects(String name,List<int> npm) async {
    watch.reset();
    Object? error;
    try { await after.installBundle(support,piTgz:pi,npmTgz:npm,assetVersion:16,piVersion:'1.5.0',piRequired:p,npmRequired:n); }
    catch(e) { error=e; }
    final expected=name=='duplicate' ? 'npm 入口重复' : '资产缺少 lib/cli.js';
    if(error==null || !error.toString().contains(expected) || !await preserved()) {
      throw StateError('$name: wrong error or old state not preserved: $error');
    }
    return {'error':error.toString(),'oldStatePreserved':true,'elapsedMs':watch.elapsedMilliseconds};
  }
  final dupResult=await rejects('duplicate',dup);
  final missingResult=await rejects('missing',missing);
  print(jsonEncode({'r1AcceptedDuplicate':true,'r1ElapsedMs':r1Ms,
    'duplicateR2':dupResult,'missingR2':missingResult,
    'limitation':'npm archive modified only for negative test; original fixed archive untouched'}));
}

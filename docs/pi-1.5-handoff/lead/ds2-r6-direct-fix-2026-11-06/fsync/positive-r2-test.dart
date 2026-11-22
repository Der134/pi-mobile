import 'dart:convert';
import 'dart:io';
import 'entry-fix-r2.dart';
import 'package:pipocket/engine_asset_transaction.dart' as old;

Future<void> main(List<String> args) async {
  final root=Directory(args[0]);
  const p=['dist/bundle/cli.js','dist/core/agent-session.js','dist/modes/rpc/rpc-mode.js','package.json','node_modules/jiti/package.json'];
  const n=['bin/npm-cli.js','lib/cli.js','package.json'];
  final pi=await File('assets/engine/pi.tgz').readAsBytes();
  final npm=await File('assets/engine/npm.tgz').readAsBytes();
  final tx=EngineAssetTransaction();
  Future<void> install({void Function()? beforeSecondSwap})=>tx.installBundle(root,piTgz:pi,npmTgz:npm,assetVersion:16,piVersion:'1.5.0',piRequired:p,npmRequired:n,beforeSecondSwap:beforeSecondSwap);
  bool valid()=>tx.isBundleInstalled(root,16,'1.5.0',p,n);
  final legacy=Directory(args[1]);
  final marker=File('${root.path}/.engine-assets-active.json');
  final entry=File('${root.path}/npm/lib/cli.js');
  await File('${legacy.path}/.engine-assets-active.json').copy(marker.path);
  await File('${legacy.path}/npm/lib/cli.js').copy(entry.path);
  if(!old.EngineAssetTransaction().isBundleInstalled(root,16,'1.5.0',p,n) || valid()) throw StateError('legacy classification wrong');
  final oldMarker=await marker.readAsBytes();
  final oldEntry=await entry.readAsBytes();
  try {
    await install(beforeSecondSwap:()=>throw StateError('intentional swap failure'));
    throw StateError('swap failure not triggered');
  } on StateError catch(e) { if(!e.toString().contains('intentional swap failure')) rethrow; }
  if(base64Encode(await marker.readAsBytes())!=base64Encode(oldMarker) ||
     base64Encode(await entry.readAsBytes())!=base64Encode(oldEntry) ||
     !old.EngineAssetTransaction().isBundleInstalled(root,16,'1.5.0',p,n) || valid()) {
    throw StateError('legacy recovery changed old state');
  }
  var w=Stopwatch()..start();
  await install();
  final installMs=w.elapsedMilliseconds;
  if(!valid()) throw StateError('valid R2 install rejected');
  final data=await entry.readAsBytes();
  if(data.length!=419) throw StateError('unexpected actual npm entry');
  await entry.writeAsBytes([],flush:true);
  if(valid()) throw StateError('corruption accepted');
  await tx.recoverBundle(root);
  if(valid()) throw StateError('journal-free recovery masked corruption');
  w=Stopwatch()..start();
  await install();
  if(!valid() || base64Encode(await entry.readAsBytes())!=base64Encode(data)) throw StateError('reinstall failed');
  print(jsonEncode({'legacyOldAccepted':true,'legacyNewRejected':true,'failedSwapPreservedLegacy':true,
    'validInstall':true,'installMs':installMs,'corruptionRejected':true,
    'recoveryDidNotMask':true,'reinstallMs':w.elapsedMilliseconds,'restoredBytes':data.length,'validReinstall':true}));
}

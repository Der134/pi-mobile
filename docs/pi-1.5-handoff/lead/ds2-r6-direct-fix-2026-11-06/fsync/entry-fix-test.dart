import 'dart:convert';
import 'dart:io';
import 'package:pipocket/engine_asset_transaction.dart' as old;
import 'entry-fix.dart' as candidate;

Future<void> main(List<String> args) async {
  final support = Directory(args.single);
  const piRequired = ['dist/bundle/cli.js','dist/core/agent-session.js',
    'dist/modes/rpc/rpc-mode.js','package.json','node_modules/jiti/package.json'];
  const npmRequired = ['bin/npm-cli.js','lib/cli.js','package.json'];
  final pi = await File('assets/engine/pi.tgz').readAsBytes();
  final npm = await File('assets/engine/npm.tgz').readAsBytes();
  final before = old.EngineAssetTransaction();
  final tx = candidate.EngineAssetTransaction();
  bool valid() => tx.isBundleInstalled(support, 16, '1.5.0', piRequired, npmRequired);
  if (!before.isBundleInstalled(support,16,'1.5.0',piRequired,npmRequired)) throw StateError('legacy bundle must initially be accepted by old code');
  if (valid()) throw StateError('legacy marker must fail candidate check');
  final marker = File('${support.path}/.engine-assets-active.json');
  final legacyMarker = await marker.readAsBytes();
  final piFile = File('${support.path}/pi-apk/dist/bundle/cli.js');
  final npmFile = File('${support.path}/npm/lib/cli.js');
  final piBefore = await piFile.readAsBytes();
  final npmBefore = await npmFile.readAsBytes();
  Future<void> install({void Function()? beforeSecondSwap}) => tx.installBundle(support,
    piTgz:pi,npmTgz:npm,assetVersion:16,piVersion:'1.5.0',
    piRequired:piRequired,npmRequired:npmRequired,beforeSecondSwap:beforeSecondSwap);
  final watch = Stopwatch()..start();
  try {
    await install(beforeSecondSwap: () => throw StateError('intentional swap failure'));
    throw StateError('failed swap unexpectedly succeeded');
  } on StateError catch (e) {
    if (!e.toString().contains('intentional swap failure')) rethrow;
  }
  final preserved = base64Encode(await marker.readAsBytes()) == base64Encode(legacyMarker) &&
    base64Encode(await piFile.readAsBytes()) == base64Encode(piBefore) &&
    base64Encode(await npmFile.readAsBytes()) == base64Encode(npmBefore);
  if (!preserved || !before.isBundleInstalled(support,16,'1.5.0',piRequired,npmRequired)) throw StateError('legacy preservation failed');
  final failureMs = watch.elapsedMilliseconds;
  watch.reset();
  await install();
  if (!valid()) throw StateError('reinstallation rejected');
  final newMarker = jsonDecode(await marker.readAsString()) as Map<String,dynamic>;
  if (newMarker['npmEntryHash'] is! String) throw StateError('new marker missing entry hash');
  final firstInstallMs = watch.elapsedMilliseconds;
  final saved = await npmFile.readAsBytes();
  await npmFile.writeAsBytes([],flush:true);
  if (valid()) throw StateError('changed npm entry accepted');
  await tx.recoverBundle(support);
  if (valid()) throw StateError('journal-free recovery masked corruption');
  watch.reset();
  await install();
  if (!valid() || base64Encode(await npmFile.readAsBytes()) != base64Encode(saved)) throw StateError('repair failed');
  print(jsonEncode({'legacyOldAccepted':true,'legacyNewRejected':true,
    'failedSwapPreservesLegacy':preserved,'failedSwapMs':failureMs,
    'newInstallMs':firstInstallMs,'newMarkerHasEntryHash':true,
    'damagedEntryRejected':true,'journalFreeRecoveryDidNotMaskDamage':true,
    'repairMs':watch.elapsedMilliseconds,'repairedAccepted':true}));
}

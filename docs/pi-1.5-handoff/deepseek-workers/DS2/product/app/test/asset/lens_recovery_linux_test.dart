import 'dart:convert';
import 'dart:io';

import 'package:crypto/crypto.dart';

import '../lib/engine_asset_transaction.dart';
import '../lib/lens_assets.dart';

/// DS2 Linux-only extended recovery probe for the managed lens asset tree.
/// Args: lens-assets.tgz, lens-assets-manifest.json, libast_grep.so
void check(bool value, String message) {
  if (!value) throw StateError('CHECK FAILED: ' + message);
  stdout.writeln('PASS ' + message);
}

Future<void> refuses(Future<Object?> Function() action, String message) async {
  var failed = false;
  try {
    await action();
  } catch (_) {
    failed = true;
  }
  check(failed, message);
}

Future<void> main(List<String> args) async {
  if (!Platform.isLinux) throw StateError('Linux-only recovery probe');
  if (args.length != 3) throw ArgumentError('archive, manifest, native lib required');
  final archive = File(args[0]).readAsBytesSync();
  final manifestText = File(args[1]).readAsStringSync();
  final files = ((jsonDecode(manifestText) as Map<String, dynamic>)['files'] as Map)
      .cast<String, String>();
  final root = Directory.systemTemp.createTempSync('ds2-lens-recovery-');
  final nativeDir = Directory(root.path + '/native')..createSync();
  final native = File(args[2]).copySync(nativeDir.path + '/libast_grep.so');
  final support = Directory(root.path + '/support')..createSync();
  final canaryA = File(support.path + '/pihome/settings.json')
    ..parent.createSync(recursive: true)
    ..writeAsStringSync('{"user":true}');
  final assetRoot = Directory(support.path + '/' + LensAssets.name);
  final binRoot = Directory(support.path + '/pipocket-lens-bin');
  final assets = LensAssets(EngineAssetTransaction());
  try {
    await assets.ensure(support, archive, manifestText, nativeDir.path);
    check(Directory(assetRoot.path).existsSync(), 'fresh install creates managed asset dir');
    check(File(assetRoot.path + '/.installed').existsSync(), 'fresh install writes marker');
    check(Link(binRoot.path + '/ast-grep').targetSync() == native.path,
        'fresh install links ast-grep to nativeLibraryDir path');
    var sw = Stopwatch()..start();
    await assets.ensure(support, archive, manifestText, nativeDir.path);
    stdout.writeln('MEASURE warm ensure (hash native+archive+1678 files): ' +
        sw.elapsedMilliseconds.toString() + ' ms');

    // 1. post-commit crash residuals must not accumulate
    final oldLeft = Directory(support.path + '/.' + LensAssets.name + '-old-999-1')
      ..createSync(recursive: true);
    File(oldLeft.path + '/leftover.txt').writeAsStringSync('residual');
    final stageLeft = Directory(support.path + '/.' + LensAssets.name + '-staging-999-1')
      ..createSync(recursive: true);
    File(stageLeft.path + '/partial.txt').writeAsStringSync('partial');
    await assets.ensure(support, archive, manifestText, nativeDir.path);
    check(!oldLeft.existsSync(), 'stale committed backup dir is reclaimed on ensure');
    check(!stageLeft.existsSync(), 'stale staging dir is reclaimed on ensure');

    // 2. crash window: old tree moved aside, new tree not committed yet
    final crashBackup = Directory(support.path + '/.' + LensAssets.name + '-old-777-1');
    assetRoot.renameSync(crashBackup.path);
    await assets.ensure(support, archive, manifestText, nativeDir.path);
    check(Directory(assetRoot.path).existsSync(), 'crash window with one backup recovers managed dir');
    check(File(assetRoot.path + '/.installed').existsSync(), 'crash window recovery restores marker');
    check(!crashBackup.existsSync(), 'crash window leftover backup is removed after recovery');

    // 3. damaged managed tree is repaired from packaged archive, not from network
    File(assetRoot.path + '/' + files.keys.first).writeAsStringSync('damaged');
    File(assetRoot.path + '/tools/node_modules/.bin/typescript-language-server').deleteSync();
    await assets.ensure(support, archive, manifestText, nativeDir.path);
    check(sha256.convert(File(assetRoot.path + '/' + files.keys.first).readAsBytesSync()).toString() ==
        files[files.keys.first], 'damaged manifest file restored byte-exact');
    check(File(assetRoot.path + '/tools/node_modules/.bin/typescript-language-server').existsSync(),
        'missing LSP entry restored');

    // 4. ambiguous residuals are a documented hard stop, never guessed away
    final b1 = Directory(support.path + '/.' + LensAssets.name + '-old-888-1')
      ..createSync(recursive: true);
    final b2 = Directory(support.path + '/.' + LensAssets.name + '-old-888-2')
      ..createSync(recursive: true);
    File(b1.path + '/x').writeAsStringSync('a');
    File(b2.path + '/x').writeAsStringSync('b');
    assetRoot.deleteSync(recursive: true);
    await refuses(() => assets.ensure(support, archive, manifestText, nativeDir.path),
        'ambiguous double-backup with missing tree refuses instead of guessing');
    stdout.writeln('KNOWN LIMITATION ambiguous double-backup requires explicit reset; left untouched');

    // 5. managed dir replaced by symlink is refused
    b1.deleteSync(recursive: true);
    b2.deleteSync(recursive: true);
    await assets.ensure(support, archive, manifestText, nativeDir.path);
    assetRoot.deleteSync(recursive: true);
    Link(assetRoot.path).createSync(support.path);
    await refuses(() => assets.ensure(support, archive, manifestText, nativeDir.path),
        'managed dir symlink is refused');
    Link(assetRoot.path).deleteSync();
    await assets.ensure(support, archive, manifestText, nativeDir.path);

    // 6. hijacked tool link is rebuilt to the verified native binary
    final link = Link(binRoot.path + '/sg');
    link.deleteSync();
    link.createSync('/bin/sh');
    await assets.ensure(support, archive, manifestText, nativeDir.path);
    check(Link(binRoot.path + '/sg').targetSync() == native.path,
        'hijacked tool link rebuilt to verified native path');

    // 7. missing native binary is a hard failure before install
    native.deleteSync();
    await refuses(() => assets.ensure(support, archive, manifestText, nativeDir.path),
        'missing native binary refuses');
    check(sha256.convert(File(assetRoot.path + '/' + files.keys.first).readAsBytesSync()).toString() ==
        files[files.keys.first], 'failed native verification leaves managed tree untouched');
    File(args[2]).copySync(native.path);

    check(canaryA.readAsStringSync() == '{"user":true}', 'user canary preserved');
    stdout.writeln('DONE linux recovery probe');
  } finally {
    root.deleteSync(recursive: true);
  }
}

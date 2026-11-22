import 'dart:convert';
import 'dart:io';

import 'package:crypto/crypto.dart';

import '../../lib/engine_asset_transaction.dart';
import '../../lib/lens_assets.dart';

void check(bool value, String message) {
  if (!value) throw StateError(message);
}

Future<void> refuses(Future<Object?> Function() action, String message) async {
  var failed = false;
  try { await action(); } catch (_) { failed = true; }
  check(failed, message);
}

class AbortCommit extends EngineAssetTransaction {
  @override
  Future<void> install(Directory support, String name, List<int> tgz, int version,
      List<String> requiredPaths, {void Function(int)? onProgress,
      void Function()? beforeMarker, void Function()? beforeCommit,
      void Function(Directory)? validateStage}) =>
    super.install(support, name, tgz, version, requiredPaths,
      validateStage: validateStage, beforeCommit: () => throw StateError('commit fault'));
}

Future<void> main(List<String> args) async {
  if (args.length != 3) throw ArgumentError('previous tgz, previous manifest, native lib required');
  final previous = File(args[0]).readAsBytesSync();
  final previousManifest = File(args[1]).readAsStringSync();
  final archive = File('assets/engine/lens-assets.tgz').readAsBytesSync();
  final manifestText = File('assets/engine/lens-assets-manifest.json').readAsStringSync();
  final manifest = jsonDecode(manifestText) as Map<String, dynamic>;
  check(jsonDecode(previousManifest)['version'] != manifest['version'], 'two real versions required');
  check(sha256.convert(previous) != sha256.convert(archive), 'two distinct archives required');
  final root = Directory.systemTemp.createTempSync('pipocket-lens-assets-test-');
  final nativeDir = Directory('${root.path}/native')..createSync();
  final native = File(args[2]).copySync('${nativeDir.path}/libast_grep.so');
  final support = Directory('${root.path}/support')..createSync();
  final canaries = <File, String>{};
  for (final path in ['pihome/settings.json', 'pihome/npm/node_modules/rpiv-todo/canary',
      'pihome/extensions/local.ts', '.pi-lens/state/canary']) {
    final file = File('${support.path}/$path')..parent.createSync(recursive: true);
    file.writeAsStringSync('preserve:$path');
    canaries[file] = file.readAsStringSync();
  }
  final assets = LensAssets(EngineAssetTransaction());
  final marker = File('${support.path}/${LensAssets.name}/.installed');
  final assetRoot = '${support.path}/${LensAssets.name}';
  final binRoot = '${support.path}/pipocket-lens-bin';
  var windowsLinkDenied = false;
  Future<void> apply(List<int> bytes, String text) async {
    try { await assets.ensure(support, bytes, text, nativeDir.path); }
    on FileSystemException catch (error) {
      if (!Platform.isWindows || error.osError?.errorCode != 1314) rethrow;
      windowsLinkDenied = true;
    }
  }
  try {
    await apply(previous, previousManifest);
    final firstMarker = marker.readAsStringSync();
    final firstIndex = File('$assetRoot/npm/node_modules/pi-lens/dist/index.js').readAsBytesSync();
    await apply(previous, previousManifest);
    check(marker.readAsStringSync() == firstMarker, 'repeat install changed marker');
    if (!windowsLinkDenied) check(Link('$binRoot/ast-grep').targetSync() == native.path, 'native executable link');
    stdout.writeln('FACT initial real v1 / repeat asset bytes verified');

    await refuses(() => LensAssets(AbortCommit()).ensure(support, archive, manifestText, nativeDir.path), 'commit must fail');
    check(marker.readAsStringSync() == firstMarker, 'failed commit changed previous marker');
    check(sha256.convert(File('$assetRoot/npm/node_modules/pi-lens/dist/index.js').readAsBytesSync()) ==
        sha256.convert(firstIndex), 'failed commit changed previous source');
    stdout.writeln('FACT real v2 failed commit preserved real v1');

    await apply(archive, manifestText);
    check(jsonDecode(marker.readAsStringSync())['assetVersion'] == manifest['version'], 'upgrade marker');
    check(sha256.convert(File('$assetRoot/npm/node_modules/pi-lens/dist/index.js').readAsBytesSync()) !=
        sha256.convert(firstIndex), 'real source upgrade missing');
    final lsp = File('$assetRoot/tools/node_modules/.bin/typescript-language-server');
    check(lsp.readAsStringSync().contains('cli.mjs'), 'LSP entry missing');
    stdout.writeln('FACT real v1 to v2 upgraded changed source and LSP entry');

    final files = (manifest['files'] as Map).cast<String, String>();
    final wasmPath = files.keys.firstWhere((p) => p.endsWith('.wasm'));
    final grammar = File('$assetRoot/$wasmPath');
    grammar.writeAsStringSync('corrupt grammar');
    lsp.deleteSync();
    await apply(archive, manifestText);
    check(sha256.convert(grammar.readAsBytesSync()).toString() == files[wasmPath], 'grammar not repaired');
    check(lsp.existsSync(), 'missing entry not repaired');
    stdout.writeln('FACT corrupt grammar and missing LSP entry repaired');

    final beforeReject = marker.readAsStringSync();
    final corrupt = List<int>.of(archive)..[10] ^= 1;
    await refuses(() => assets.ensure(support, corrupt, manifestText, nativeDir.path), 'corrupt archive accepted');
    final wrongAbi = native.readAsBytesSync()..[18] = 62;
    native.writeAsBytesSync(wrongAbi, flush: true);
    await refuses(() => assets.ensure(support, archive, manifestText, nativeDir.path), 'wrong native ABI accepted');
    File(args[2]).copySync(native.path);
    final badManifest = Map<String, dynamic>.of(manifest)..['nativeSha256'] = '0' * 64;
    await refuses(() => assets.ensure(support, archive, jsonEncode(badManifest), nativeDir.path), 'wrong native hash accepted');
    check(marker.readAsStringSync() == beforeReject, 'rejected input changed active assets');
    stdout.writeln('FACT archive digest / native ABI / native digest rejection preserved active assets');

    final link = Link('$binRoot/ast-grep');
    if (FileSystemEntity.typeSync(link.path, followLinks: false) == FileSystemEntityType.link) link.deleteSync();
    final occupied = File(link.path)..writeAsStringSync('occupied');
    await refuses(() => assets.ensure(support, archive, manifestText, nativeDir.path), 'occupied executable accepted');
    check(occupied.readAsStringSync() == 'occupied', 'occupied file overwritten');
    occupied.deleteSync();
    await apply(archive, manifestText);
    if (!windowsLinkDenied) {
      check(Link(link.path).targetSync() == native.path, 'native link not restored');
      grammar.deleteSync();
      Link(grammar.path).createSync(canaries.keys.first.path);
      await assets.ensure(support, archive, manifestText, nativeDir.path);
      check(FileSystemEntity.typeSync(grammar.path, followLinks: false) == FileSystemEntityType.file,
          'linked asset not replaced by owned regular file');
      stdout.writeln('FACT native links / linked asset repair verified');
    } else {
      stdout.writeln('UNKNOWN Windows errno1314: successful native links and linked asset repair require a symlink-capable environment; complete ensure is not passed');
    }
    for (final entry in canaries.entries) {
      check(entry.key.readAsStringSync() == entry.value, 'user canary changed: ${entry.key.path}');
    }
    stdout.writeln('FACT executable collision refused / all user canaries preserved');
  } finally {
    root.deleteSync(recursive: true);
    check(!root.existsSync(), 'test root cleanup');
  }
  stdout.writeln('FACT real asset transaction checks completed; native link result is stated separately');
}

import 'dart:convert';
import 'dart:io';

import 'package:archive/archive.dart';
import 'package:crypto/crypto.dart';

import '../../lib/engine_asset_transaction.dart';
import '../../lib/lens_assets.dart';

/// DS2-R4 P3/P4 evidence probe: real EngineAssetTransaction/LensAssets against the
/// candidate lens asset. Args: lens-assets.tgz, lens-assets-manifest.json, libast_grep.so
///
/// Scope:
///  * red: the flat top-level layout (R3 generator output) is rejected by the real
///    extraction contract;
///  * green: the unified package/ archive is accepted through the real install entry,
///    members are extracted under the expected paths and the marker records version 3;
///  * damage repair, repeat-ensure non-reinstall (marker installedAt unchanged),
///    public reset + reinstall, and user canary preservation.
/// Link creation is attempted by LensAssets.ensure; on hosts without symlink privilege
/// (Windows errno 1314) that step is recorded separately and the test continues with the
/// asset-transaction evidence. On Android the same entry completes the managed links.
void check(bool value, String message) {
  if (!value) throw StateError('CHECK FAILED: $message');
  stdout.writeln('PASS $message');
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

String sha(List<int> bytes) => sha256.convert(bytes).toString();

List<int> flatten(List<int> tgz) {
  final tar = TarDecoder().decodeBytes(GZipDecoder().decodeBytes(tgz));
  final out = Archive();
  for (final file in tar.files) {
    if (!file.isFile) continue;
    final name = file.name.split('/').skip(1).join('/');
    out.addFile(ArchiveFile(name, file.size, file.content as List<int>));
  }
  return GZipEncoder().encode(TarEncoder().encode(out));
}

Future<void> main(List<String> args) async {
  if (args.length != 3) {
    throw ArgumentError('candidate tgz, candidate manifest, native lib required');
  }
  final archive = File(args[0]).readAsBytesSync();
  final manifestText = File(args[1]).readAsStringSync();
  final manifest = jsonDecode(manifestText) as Map<String, dynamic>;
  final files = (manifest['files'] as Map).cast<String, String>();
  final root = Directory.systemTemp.createTempSync('ds2r4-lens-install-');
  final nativeDir = Directory('${root.path}/native')..createSync();
  final native = File(args[2]).copySync('${nativeDir.path}/libast_grep.so');
  final support = Directory('${root.path}/support')..createSync();
  final assetRoot = Directory('${support.path}/${LensAssets.name}');
  final marker = File('${assetRoot.path}/.installed');
  final canaries = <File, List<int>>{};
  for (final path in [
    'pihome/settings.json',
    'pihome/extensions/local.ts',
    'pihome/npm/node_modules/example/canary',
    '.pi-lens/state/canary',
  ]) {
    final file = File('${support.path}/$path')..parent.createSync(recursive: true);
    file.writeAsBytesSync(utf8.encode('preserve:$path'));
    canaries[file] = file.readAsBytesSync();
  }
  var linkDenied = false;
  Future<void> ensure(String label) async {
    try {
      await LensAssets(EngineAssetTransaction())
          .ensure(support, archive, manifestText, nativeDir.path);
      stdout.writeln('PASS ensure($label) completed including managed links');
    } on FileSystemException catch (error) {
      if (!Platform.isWindows || error.osError?.errorCode != 1314) rethrow;
      linkDenied = true;
      stdout.writeln('UNKNOWN ensure($label): symlink privilege unavailable on this host '
          '(errno 1314); asset transaction steps already executed and were verified below');
    }
  }

  try {
    // 0. fixed candidate preconditions
    check(manifest['version'] == 3, 'candidate lens manifest version is 3');
    check(sha(archive) == manifest['archiveSha256'], 'candidate archive matches manifest archiveSha256');
    check(files.length == 1691, 'candidate manifest lists 1691 members');
    check(sha(native.readAsBytesSync()) == manifest['nativeSha256'], 'native fixture matches manifest nativeSha256');
    final tar = TarDecoder().decodeBytes(GZipDecoder().decodeBytes(archive));
    final tops = tar.files.where((f) => f.isFile).map((f) => f.name.split('/').first).toSet();
    check(tops.length == 1 && tops.single == 'package', 'candidate archive has the single package/ top level');

    // 1. red: the real extraction contract rejects the flat R3-style layout.
    final flat = flatten(archive);
    await refuses(
        () => EngineAssetTransaction().install(support, 'ds2r4-flat', flat, 3, const []),
        'flat top-level archive refused by real EngineAssetTransaction');
    check(!Directory('${support.path}/ds2r4-flat').existsSync(), 'refused flat install left no committed dir');

    // 2. green: the real transaction installs the candidate archive.
    await EngineAssetTransaction().install(
        support, LensAssets.name, archive, 3, const [
      'npm/node_modules/pi-lens/dist/index.js',
      'notices/tree-sitter-css.wasm.LICENSE',
      'tools/node_modules/.bin/typescript-language-server',
    ]);
    final markerText = marker.readAsStringSync();
    final markerJson = jsonDecode(markerText) as Map<String, dynamic>;
    check(markerJson['assetVersion'] == 3, 'real transaction marker records assetVersion 3');
    check(markerJson['files'] == 1691, 'real transaction extracted 1691 files');
    check(!Directory('${assetRoot.path}/package').existsSync(),
        'single top-level segment is stripped by the real extractor');
    check(sha(File('${assetRoot.path}/notices/tree-sitter-css.wasm.LICENSE').readAsBytesSync()) ==
        files['notices/tree-sitter-css.wasm.LICENSE'], 'added notice extracted byte-exact');
    check(File('${assetRoot.path}/npm/node_modules/pi-lens/dist/index.js')
        .readAsStringSync()
        .contains('found in managed tools dir'), 'patched pi-lens SgRunner extracted');
    for (final entry in canaries.entries) {
      check(entry.key.readAsBytesSync().toString() == entry.value.toString(),
          'user canary preserved: ${entry.key.path}');
    }
    stdout.writeln('FACT real transaction accepted the same unified tgz');

    // 3. ensure on an intact tree must not reinstall (marker bytes unchanged), then
    //    damage repair must go through the same real entry.
    final intactMarker = marker.readAsStringSync();
    await ensure('intact-tree');
    check(marker.readAsStringSync() == intactMarker,
        'repeat ensure on intact tree did not reinstall (marker installedAt unchanged)');
    File('${assetRoot.path}/notices/tree-sitter-css.wasm.LICENSE').writeAsStringSync('damaged');
    File('${assetRoot.path}/tools/node_modules/.bin/typescript-language-server').deleteSync();
    await ensure('repair');
    check(sha(File('${assetRoot.path}/notices/tree-sitter-css.wasm.LICENSE').readAsBytesSync()) ==
        files['notices/tree-sitter-css.wasm.LICENSE'], 'damaged notice repaired byte-exact');
    check(File('${assetRoot.path}/tools/node_modules/.bin/typescript-language-server').existsSync(),
        'missing LSP entry repaired through real ensure');
    final repairedMarker = marker.readAsStringSync();
    await ensure('intact-after-repair');
    check(marker.readAsStringSync() == repairedMarker,
        'second ensure after repair did not reinstall again (marker unchanged)');

    // 4. public reset + reinstall keeps user canaries.
    final quarantine = await LensAssets(EngineAssetTransaction()).reset(support);
    check(!assetRoot.existsSync(), 'reset moved the managed lens tree into quarantine');
    check(Directory('${quarantine.path}/${LensAssets.name}').existsSync(),
        'quarantine contains the managed lens tree');
    await ensure('after-reset');
    check(marker.existsSync(), 'ensure after reset reinstalled the lens tree');
    final resetMarker = jsonDecode(marker.readAsStringSync()) as Map<String, dynamic>;
    check(resetMarker['assetVersion'] == 3, 'reinstall marker records assetVersion 3');
    for (final entry in canaries.entries) {
      check(entry.key.readAsBytesSync().toString() == entry.value.toString(),
          'user canary preserved after reset/reinstall: ${entry.key.path}');
    }
    stdout.writeln('FACT cold install / damage repair / reset+reinstall / canaries verified');
    stdout.writeln('LINK_PRIVILEGE ${linkDeprivation(linkDenied)}');
  } finally {
    root.deleteSync(recursive: true);
    check(!root.existsSync(), 'test root cleanup');
  }
}

String linkDeprivation(bool denied) =>
    denied ? 'UNKNOWN-windows-1314' : 'COMPLETED';

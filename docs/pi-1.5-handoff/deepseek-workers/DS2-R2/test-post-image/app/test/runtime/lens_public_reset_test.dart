import 'dart:convert';
import 'dart:io';
import 'package:archive/archive.dart';
import 'package:crypto/crypto.dart' as crypto;
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
// ignore: depend_on_referenced_packages
import 'package:path_provider_platform_interface/path_provider_platform_interface.dart';
import 'package:pipocket/engine_setup.dart';

/// DS2-R2: public EngineSetup.resetEngineAssets combination test.
///
/// Exercises the *actual public entry* (not LensAssets.reset directly):
/// bad lens residue -> resetEngineAssets -> real ensureLens -> final quarantine contents,
/// with a fake pihome canary and a concurrent ensure/reset boundary.
///
/// It also records the real retainLatestAssetQuarantine scope: reset creates two
/// quarantines (engine bundle first, lens second) and retainLatest keeps only the newest,
/// i.e. the lens one; the pi/npm rollback material is trimmed. No retention policy is
/// changed here - this is documented evidence for the leader.
class _PublicResetPaths extends PathProviderPlatform {
  _PublicResetPaths(this.path);
  final String path;
  @override
  Future<String?> getApplicationSupportPath() async => path;
}

String _sha(List<int> bytes) => crypto.sha256.convert(bytes).toString();

List<int> _tgz(Map<String, String> files, String top) {
  final archive = Archive();
  files.forEach((relative, content) {
    final bytes = utf8.encode(content);
    archive.addFile(ArchiveFile('$top/$relative', bytes.length, bytes));
  });
  final tar = TarEncoder().encode(archive);
  return GZipEncoder().encode(tar);
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  final oldPaths = PathProviderPlatform.instance;
  final messenger = TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger;

  test('public resetEngineAssets + real ensureLens keeps the documented quarantine scope',
      () async {
    final base = Directory.systemTemp.createTempSync('ds2r2-public-reset-');
    final support = Directory('${base.path}/support')..createSync();
    final nativeDir = Directory('${base.path}/native')..createSync();
    final nativeBytes = Uint8List(64)..fillRange(0, 64, 0x41);
    nativeBytes[0] = 0x7f;
    nativeBytes[1] = 0x45;
    nativeBytes[2] = 0x4c;
    nativeBytes[3] = 0x46;
    nativeBytes[4] = 2;
    nativeBytes[5] = 1;
    nativeBytes[18] = 183;
    nativeBytes[19] = 0;
    File('${nativeDir.path}/libast_grep.so').writeAsBytesSync(nativeBytes);

    final lensFiles = <String, String>{
      'package.json': '{"name":"pi-lens","version":"4.4.8"}',
      'index.js': 'export default 1;',
      'tools/node_modules/typescript/lib/tsserver.js': '// controlled tsserver stand-in',
    };
    final lensTgz = _tgz(lensFiles, 'pipocket-lens-assets');
    final lensManifest = jsonEncode({
      'version': 2,
      'piLensVersion': '4.4.8',
      'archiveSha256': _sha(lensTgz),
      'nativeSha256': _sha(nativeBytes),
      'files': {
        for (final entry in lensFiles.entries) entry.key: _sha(utf8.encode(entry.value)),
      },
    });
    final piTgz = _tgz({
      'dist/bundle/cli.js': '// controlled cli',
      'dist/core/agent-session.js': '// controlled session',
      'dist/modes/rpc/rpc-mode.js': '// controlled rpc',
      'package.json': '{"name":"pi","version":"1.0.4"}',
      'node_modules/jiti/package.json': '{"name":"jiti","version":"0.0.0"}',
    }, 'pi');
    final npmTgz = _tgz({
      'bin/npm-cli.js': '// controlled npm-cli',
      'lib/cli.js': '// controlled npm lib',
      'package.json': '{"name":"npm","version":"11.0.0"}',
    }, 'npm');
    final assets = <String, List<int>>{
      'assets/engine/lens-assets.tgz': lensTgz,
      'assets/engine/lens-assets-manifest.json': utf8.encode(lensManifest),
      'assets/engine/engine_manifest.json': utf8.encode('{"assetVersion":2,"piVersion":"1.0.4"}'),
      'assets/engine/pi.tgz': piTgz,
      'assets/engine/npm.tgz': npmTgz,
      'assets/engine/models-store.json': utf8.encode('{}'),
      'assets/engine/settings.json': utf8.encode('{}'),
    };
    for (final key in assets.keys) {
      rootBundle.evict(key);
    }
    PathProviderPlatform.instance = _PublicResetPaths(support.path);
    messenger.setMockMessageHandler('flutter/assets', (message) async {
      final key = utf8.decode(
          message!.buffer.asUint8List(message.offsetInBytes, message.lengthInBytes));
      final data = assets[key];
      if (data == null) return null;
      return ByteData.sublistView(Uint8List.fromList(data));
    });

    // Bad lens residue: no usable dest, two old backups, one staging dir, occupied tool dir.
    Directory('${support.path}/pipocket-lens-assets').createSync();
    File('${support.path}/pipocket-lens-assets/broken.js').writeAsStringSync('corrupt');
    for (final name in ['.pipocket-lens-assets-old-111-1', '.pipocket-lens-assets-old-222-1',
      '.pipocket-lens-assets-staging-333-1']) {
      Directory('${support.path}/$name').createSync();
      File('${support.path}/$name/left.txt').writeAsStringSync('residue:$name');
    }
    Directory('${support.path}/pipocket-lens-bin').createSync();
    File('${support.path}/pipocket-lens-bin/ast-grep').writeAsStringSync('occupied');
    // Engine bundle junk so forceResetBundle really creates the first quarantine.
    Directory('${support.path}/pi-apk').createSync();
    File('${support.path}/pi-apk/package.json').writeAsStringSync('{"version":"0.9.0"}');
    Directory('${support.path}/npm').createSync();
    File('${support.path}/npm/package.json').writeAsStringSync('{"version":"1.0.0"}');
    File('${support.path}/.engine-assets-active.json')
        .writeAsStringSync('{"assetVersion":1,"piVersion":"0.9.0"}');
    // Fake user pihome canary: content must survive reset+ensure untouched.
    final canaries = <String, List<int>>{
      'pihome/settings.json': utf8.encode('{"userSetting":"canary-value"}'),
      'pihome/sessions/s1.jsonl': utf8.encode('session-canary-line\n'),
      'pihome/extensions/local.ts': utf8.encode('// user extension canary\n'),
      'pihome/pi-lens-state/state.bin': [1, 2, 3, 4, 5],
    };
    canaries.forEach((relative, bytes) {
      final file = File('${support.path}/$relative')..parent.createSync(recursive: true);
      file.writeAsBytesSync(bytes);
    });
    void expectCanaries() {
      for (final entry in canaries.entries) {
        expect(File('${support.path}/${entry.key}').readAsBytesSync(), entry.value,
            reason: 'fake pihome canary must be untouched: ${entry.key}');
      }
    }

    try {
      final quarantinesBefore = support
          .listSync()
          .whereType<Directory>()
          .map((d) => d.path.split(Platform.pathSeparator).last)
          .where((n) => n.startsWith('asset-quarantine-'))
          .toList();
      expect(quarantinesBefore, isEmpty);

      // 1) Public reset entry (not LensAssets.reset).
      final bytes = await EngineSetup.resetEngineAssets();
      expect(bytes, isA<int>());
      final quarantines = support
          .listSync()
          .whereType<Directory>()
          .map((d) => d.path.split(Platform.pathSeparator).last)
          .where((n) => n.startsWith('asset-quarantine-'))
          .toList();
      expect(quarantines.length, 1,
          reason: 'retainLatestAssetQuarantine keeps exactly the newest quarantine');
      final kept = Directory('${support.path}/${quarantines.single}');
      final keptNames = kept.listSync().map((e) => e.path.split(Platform.pathSeparator).last).toList()
        ..sort();
      // Documented evidence: the lens quarantine is retained; the engine pi/npm quarantine
      // (created moments earlier by forceResetBundle) is trimmed by retainLatestAssetQuarantine.
      expect(keptNames.contains('pipocket-lens-assets'), isTrue);
      expect(keptNames.contains('pipocket-lens-bin'), isTrue);
      expect(keptNames.any((n) => n.startsWith('.pipocket-lens-assets-old-')), isTrue);
      expect(keptNames.any((n) => n.startsWith('.pipocket-lens-assets-staging-')), isTrue);
      expect(keptNames.contains('pi-apk'), isFalse,
          reason: 'older engine quarantine is NOT retained as rollback material');
      expect(keptNames.contains('npm'), isFalse);
      print('R2-QUARANTINE-SCOPE kept=${keptNames.join(",")} trimmed=engine-pi-npm');
      expect(File('${support.path}/pi-apk/dist/bundle/cli.js').existsSync(), isTrue);
      expect(File('${support.path}/npm/bin/npm-cli.js').existsSync(), isTrue);
      final marker = jsonDecode(File('${support.path}/.engine-assets-active.json').readAsStringSync())
          as Map<String, dynamic>;
      expect(marker['assetVersion'], 2);
      expect(Directory('${support.path}/pipocket-lens-assets').existsSync(), isFalse,
          reason: 'reset only quarantines lens assets; ensureLens reinstalls them');
      expectCanaries();

      // 2) Real public ensure entry reinstalls the lens assets from the mocked archive.
      final runtime = await EngineSetup.ensureLens(nativeDir.path);
      expect(runtime.root, '${support.path}/pipocket-lens-assets');
      for (final entry in lensFiles.entries) {
        expect(File('${runtime.root}/${entry.key}').readAsStringSync(), entry.value);
      }
      final lensMarker = jsonDecode(
              File('${runtime.root}/.installed').readAsStringSync()) as Map<String, dynamic>;
      expect(lensMarker['assetVersion'], 2);
      expect(Link('${runtime.bin}/ast-grep').targetSync(), '${nativeDir.path}/libast_grep.so');
      expect(Link('${runtime.bin}/sg').targetSync(), '${nativeDir.path}/libast_grep.so');
      expectCanaries();

      // 3) Concurrency boundary: ensure and reset share the LensAssets serial queue.
      final ensureFuture = EngineSetup.ensureLens(nativeDir.path);
      final resetFuture = EngineSetup.resetEngineAssets();
      await Future.wait([ensureFuture, resetFuture]);
      await EngineSetup.ensureLens(nativeDir.path);
      expect(File('${support.path}/pipocket-lens-assets/package.json').existsSync(), isTrue);
      final leftovers = support
          .listSync()
          .map((e) => e.path.split(Platform.pathSeparator).last)
          .where((n) => n.startsWith('.pipocket-lens-assets-staging-'))
          .toList();
      expect(leftovers, isEmpty, reason: 'no in-flight lens stage was left behind');
      expectCanaries();
      print('R2-PUBLIC-RESET green: reset->ensure, quarantine scope recorded, canaries intact');
    } finally {
      messenger.setMockMessageHandler('flutter/assets', null);
      PathProviderPlatform.instance = oldPaths;
      for (final key in assets.keys) {
        rootBundle.evict(key);
      }
      base.deleteSync(recursive: true);
    }
  }, timeout: const Timeout(Duration(minutes: 3)));
}

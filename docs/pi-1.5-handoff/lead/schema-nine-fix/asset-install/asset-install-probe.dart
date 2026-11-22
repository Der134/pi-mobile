import 'dart:convert';
import 'dart:io';

import 'file:///F:/workspace/pi-mobile/pipocket/app/lib/engine_asset_transaction.dart';

const work = r'C:/Users/12648/AppData/Local/Temp/pipocket-schema-nine-fix-3krrxj6c/asset-install-vocabulary';
const beforeAsset = r'F:/workspace/pi-mobile/docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz';
const afterAsset = r'F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/schema-nine-fix/candidate/app/assets/engine/pi.tgz';
const npmAsset = r'F:/workspace/pi-mobile/pipocket/app/assets/engine/npm.tgz';
const piRequired = [
  'dist/bundle/cli.js', 'dist/core/agent-session.js',
  'dist/modes/rpc/rpc-mode.js', 'package.json',
  'node_modules/jiti/package.json',
];
const npmRequired = ['bin/npm-cli.js', 'lib/cli.js', 'package.json'];

void require(bool condition, String message) {
  if (!condition) throw StateError(message);
}

Future<void> main() async {
  final support = Directory('$work/support');
  require(!support.existsSync(), 'Support fixture must be fresh');
  await support.create(recursive: true);
  final canaries = <String, List<int>>{
    'pi-home/agent/settings.json': utf8.encode('{"probe":"schema-nine-install-canary","synthetic":true}\n'),
    'pi-home/agent/sessions/canary.jsonl': utf8.encode('{"type":"probe-canary","synthetic":true}\n'),
  };
  for (final entry in canaries.entries) {
    final file = File('${support.path}/${entry.key}');
    await file.parent.create(recursive: true);
    await file.writeAsBytes(entry.value, flush: true);
  }
  void checkCanaries() {
    for (final entry in canaries.entries) {
      require(File('${support.path}/${entry.key}').readAsBytesSync().toString() == entry.value.toString(), 'Canary changed: ${entry.key}');
    }
  }
  final installer = EngineAssetTransaction();
  final stages = <Map<String, dynamic>>[];
  bool installed(int version) => installer.isBundleInstalled(support, version, '1.5.0', piRequired, npmRequired);
  require(!installed(13) && !installed(14), 'Fresh fixture unexpectedly reports installed bundle');
  final npm = await File(npmAsset).readAsBytes();
  for (final entry in {13: beforeAsset, 14: afterAsset}.entries) {
    final timer = Stopwatch()..start();
    await installer.installBundle(support,
      piTgz: await File(entry.value).readAsBytes(), npmTgz: npm,
      assetVersion: entry.key, piVersion: '1.5.0',
      piRequired: piRequired, npmRequired: npmRequired);
    timer.stop();
    require(installed(entry.key), 'Installed bundle ${entry.key} not recognized');
    require(!installed(entry.key == 13 ? 14 : 13), 'Wrong bundle version accepted');
    checkCanaries();
    final active = jsonDecode(File('${support.path}/.engine-assets-active.json').readAsStringSync());
    final pi = jsonDecode(File('${support.path}/pi-apk/package.json').readAsStringSync());
    final schema = jsonDecode(File('${support.path}/pi-apk/node_modules/@earendil-works/pi-schema/package.json').readAsStringSync());
    require(pi['version'] == '1.5.0' && schema['version'] == '1.5.0', 'Unexpected installed package version');
    final leftovers = support.listSync(followLinks: false).where((entry) => entry.path.split(Platform.pathSeparator).last.startsWith('.engine-assets-') && !entry.path.endsWith('.engine-assets-active.json')).map((entry) => entry.path).toList();
    require(leftovers.isEmpty, 'Transaction leftovers: $leftovers');
    stages.add({
      'assetVersion': entry.key, 'piVersion': pi['version'], 'schemaVersion': schema['version'],
      'isBundleInstalled': installed(entry.key), 'otherVersionRejected': !installed(entry.key == 13 ? 14 : 13),
      'canariesUnchanged': true, 'leftovers': leftovers, 'elapsedMs': timer.elapsedMilliseconds,
      'activeMarker': active,
    });
    stdout.writeln('installed assetVersion=${entry.key}; piVersion=${pi['version']}; canary unchanged');
  }
  for (final name in ['content.js', 'policies.js']) {
    require(File('${support.path}/pi-apk/node_modules/@earendil-works/pi-schema/dist/$name').existsSync(), 'Missing new runtime file $name');
  }
  final patch = jsonDecode(File('${support.path}/pi-apk/node_modules/@earendil-works/pi-schema/pipocket-patch.json').readAsStringSync());
  require(patch['id'] == 'pipocket-schema-nine-20261105', 'Unexpected patch identity');
  final result = {
    'scope': 'Windows host execution of the real Dart installer on real W3 and candidate archives; synthetic pi-home; no Android or user-home operation',
    'dartVersion': Platform.version, 'support': support.path, 'stages': stages,
    'canaries': canaries.keys.toList(), 'patchId': patch['id'],
    'newRuntimeFilesPresent': true,
  };
  await File('$work/dart-install-result.json').writeAsString('${const JsonEncoder.withIndent('  ').convert(result)}\n', flush: true);
  stdout.writeln(jsonEncode({'success': true, 'stages': stages.length, 'patchId': patch['id']}));
}

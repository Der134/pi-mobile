import 'dart:io';
import 'package:pipocket/engine_asset_transaction.dart';

Future<void> main(List<String> args) async {
  if (args.length != 2) throw ArgumentError('expected isolated root and app root');
  final root = Directory(args[0]);
  if (root.existsSync()) throw StateError('must be a new isolated root');
  await root.create(recursive: true);
  final pi = File('${args[1]}/assets/engine/pi.tgz').readAsBytesSync();
  final npm = File('${args[1]}/assets/engine/npm.tgz').readAsBytesSync();
  final pihome = Directory('${root.path}/pihome/sessions')..createSync(recursive: true);
  final session = File('${pihome.path}/keep.jsonl')..writeAsStringSync('session-canary');
  final auth = File('${root.path}/pihome/auth.json')..writeAsStringSync('auth-canary');
  final settings = File('${root.path}/pihome/settings.json')..writeAsStringSync('settings-canary');
  final installer = EngineAssetTransaction();
  Future<void> install() => installer.installBundle(root, piTgz: pi, npmTgz: npm, assetVersion: 13, piVersion:'1.5.0',
    piRequired: ['dist/bundle/cli.js','dist/core/agent-session.js','dist/modes/rpc/rpc-mode.js','package.json','node_modules/jiti/package.json'],
    npmRequired: ['bin/npm-cli.js','lib/cli.js','package.json']);
  void check() {
    if (session.readAsStringSync() != 'session-canary' || auth.readAsStringSync() != 'auth-canary' || settings.readAsStringSync() != 'settings-canary') {
      throw StateError('synthetic user data changed');
    }
  }
  await install(); check(); print('PASS canaries preserved after install');
  final quarantine = await installer.forceResetBundle(root); check();
  if (Directory('${quarantine.path}/pihome').existsSync()) throw StateError('quarantine contains pihome');
  print('PASS canaries preserved after reset');
  await install(); check(); print('PASS canaries preserved after reinstall');
}

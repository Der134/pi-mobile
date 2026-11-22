import 'dart:io';
import '../../lib/engine_asset_transaction.dart';

Future<void> main(List<String> args) async {
  final installer = EngineAssetTransaction();
  final old = File(args[0]).readAsBytesSync();
  final next = File(args[1]).readAsBytesSync();
  final npm = File(args[2]).readAsBytesSync();
  final root = await Directory.systemTemp.createTemp('w3-upgrade-');
  const required = ['dist/bundle/cli.js', 'package.json', 'node_modules/jiti/package.json'];
  const npmRequired = ['bin/npm-cli.js', 'lib/cli.js', 'package.json'];
  Future<void> install(List<int> bytes, int version, String pi, {bool fail = false}) =>
      installer.installBundle(root, piTgz: bytes, npmTgz: npm,
          assetVersion: version, piVersion: pi, piRequired: required,
          npmRequired: npmRequired,
          beforeSecondSwap: fail ? () => throw StateError('W3 injected second swap failure') : null);
  void active(int version, String pi) {
    if (!installer.isBundleInstalled(root, version, pi, required, npmRequired)) {
      throw StateError('wrong active bundle $version/$pi');
    }
  }
  try {
    final session = File('${root.path}/pihome/sessions/old.jsonl');
    session.parent.createSync(recursive: true);
    session.writeAsBytesSync(File(args[3]).readAsBytesSync());
    final settings = File('${root.path}/pihome/settings.json');
    settings.writeAsBytesSync(File(args[4]).readAsBytesSync());
    final beforeSession = session.readAsBytesSync().toString();
    final beforeSettings = settings.readAsBytesSync().toString();
    await install(old, 12, '1.3.0'); active(12, '1.3.0');
    var rejected = false;
    try { await install(next, 13, '1.5.0', fail: true); }
    catch (e) { rejected = e.toString().contains('W3 injected'); print(e); }
    if (!rejected) throw StateError('fault seam not reached');
    active(12, '1.3.0'); print('FACT old 12/1.3.0 preserved after failed 13/1.5.0 swap');
    await install(next, 13, '1.5.0'); active(13, '1.5.0');
    print('FACT real asset upgrade 12/1.3.0 to 13/1.5.0');
    await install(old, 14, '1.3.0'); active(14, '1.3.0');
    if (session.readAsBytesSync().toString() != beforeSession ||
        settings.readAsBytesSync().toString() != beforeSettings) {
      throw StateError('pihome session/settings changed');
    }
    print('FACT old asset reinstall at assetVersion 14; real probe session/settings bytes preserved');
    print('UNKNOWN signed recovery APK, Android execution, auth migration and arbitrary user session migration');
  } finally { await root.delete(recursive: true); }
}

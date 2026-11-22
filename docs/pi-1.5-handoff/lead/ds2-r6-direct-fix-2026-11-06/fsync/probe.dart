import 'dart:convert';
import 'dart:io';
import 'package:pipocket/engine_asset_transaction.dart';

Future<void> main(List<String> args) async {
  final root = Directory(args.single);
  if (root.existsSync()) throw StateError('Probe root must not already exist');
  await root.create(recursive: true);
  final support = Directory('${root.path}/support')..createSync();
  final fakeHome = Directory('${root.path}/home')..createSync();
  final tx = EngineAssetTransaction();
  const piRequired = ['dist/bundle/cli.js', 'dist/core/agent-session.js',
    'dist/modes/rpc/rpc-mode.js', 'package.json', 'node_modules/jiti/package.json'];
  const npmRequired = ['bin/npm-cli.js', 'lib/cli.js', 'package.json'];
  final clock = Stopwatch()..start();
  await tx.installBundle(support,
    piTgz: await File('assets/engine/pi.tgz').readAsBytes(),
    npmTgz: await File('assets/engine/npm.tgz').readAsBytes(),
    assetVersion: 16, piVersion: '1.5.0',
    piRequired: piRequired, npmRequired: npmRequired);
  final installationMs = clock.elapsedMilliseconds;
  final before = tx.isBundleInstalled(support, 16, '1.5.0', piRequired, npmRequired);
  Future<ProcessResult> npm() => Process.run('D:/Programs/nodejs/node.exe',
    ['${support.path}/npm/bin/npm-cli.js', '--version'],
    workingDirectory: fakeHome.path,
    environment: {'HOME': fakeHome.path, 'USERPROFILE': fakeHome.path,
      'SystemRoot': Platform.environment['SystemRoot'] ?? r'C:\Windows',
      'PATH': r'D:\Programs\nodejs;C:\Windows\System32'},
    includeParentEnvironment: false);
  final good = await npm();
  final target = File('${support.path}/npm/lib/cli.js');
  final originalLength = await target.length();
  await target.writeAsBytes([], flush: true);
  final after = tx.isBundleInstalled(support, 16, '1.5.0', piRequired, npmRequired);
  final corrupted = await npm();
  print(jsonEncode({'installMs': installationMs, 'beforeAccepted': before,
    'npmBeforeExit': good.exitCode, 'npmBeforeOutput': good.stdout.toString().trim(),
    'damagedRelativePath': 'npm/lib/cli.js', 'originalBytes': originalLength,
    'afterBytes': await target.length(), 'afterAccepted': after,
    'npmAfterExit': corrupted.exitCode, 'npmAfterStderr': corrupted.stderr.toString(),
    'method': 'controlled post-install truncation; not a power-loss test'}));
  if (!before || good.exitCode != 0 || !after || corrupted.exitCode == 0) exitCode = 1;
}

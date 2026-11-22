import 'dart:convert';
import 'dart:io';

import 'src_patched/config_store.dart';
import 'src_patched/settings_file_lock.dart';

// DS1 受控并发夹具：用生产同样的三块（ConfigStore.update transaction + settingsLockProgram +
// runLockedSettingsTransaction）复现 App 的持锁读改写；EngineService 的启动/环境装配由主机测试覆盖。
// Args: <settingsFile> <node> <piCli> <patchJson> [holdMs] [flagDir] [tag]
Future<void> main(List<String> args) async {
  final file = File(args[0]);
  final node = args[1];
  final cli = args[2];
  final patch = jsonDecode(args[3]) as Map<String, dynamic>;
  final holdMs = args.length > 4 ? int.parse(args[4]) : 0;
  final flagDir = args.length > 5 ? args[5] : '';
  final tag = args.length > 6 ? args[6] : 'app';
  final started = DateTime.now().toIso8601String();
  String? before;
  String? after;
  var helperMs = -1;
  Future<void> transaction(File f, String? Function(String?) change) async {
    final helperStart = DateTime.now();
    final helper = await Process.start(
        node, ['-e', settingsLockProgram, cli, f.absolute.path],
        workingDirectory: Directory.current.path,
        environment: Platform.environment);
    try {
      await runLockedSettingsTransaction(helper, change);
    } on SettingsFileInvalidUtf8Exception {
      ConfigStore.rejectCorrupt(f);
    } finally {
      helperMs = DateTime.now().difference(helperStart).inMilliseconds;
    }
  }
  try {
    before = file.existsSync() ? base64Encode(file.readAsBytesSync()) : null;
    await ConfigStore.update(file, (text) {
      final cur = ConfigStore.decode(file, text);
      cur.addAll(patch);
      if (holdMs > 0 || flagDir.isNotEmpty) {
        if (flagDir.isNotEmpty) {
          final holdFlag = File('$flagDir/holding-$tag.flag');
          holdFlag.writeAsStringSync(DateTime.now().toIso8601String());
        }
        final deadline = DateTime.now().add(Duration(milliseconds: holdMs > 0 ? holdMs : 10000));
        while (DateTime.now().isBefore(deadline)) {
          if (flagDir.isNotEmpty) {
            final release = File('$flagDir/release-$tag.flag');
            final releaseAll = File('$flagDir/release-all.flag');
            if (release.existsSync() || releaseAll.existsSync()) break;
          }
        }
      }
      return jsonEncode(cur);
    }, transaction: transaction);
    after = file.existsSync() ? base64Encode(file.readAsBytesSync()) : null;
    stdout.writeln(jsonEncode({'mode': 'app-write', 'tag': tag, 'started': started,
      'finished': DateTime.now().toIso8601String(), 'beforeBase64': before,
      'afterBase64': after, 'helperMs': helperMs, 'patch': patch}));
  } catch (error) {
    stderr.writeln(jsonEncode({'mode': 'app-write', 'tag': tag, 'started': started,
      'finished': DateTime.now().toIso8601String(), 'error': error.toString(),
      'type': error.runtimeType.toString()}));
    exitCode = 1;
  }
}

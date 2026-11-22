import 'dart:convert';
import 'dart:io';

import 'src_patched/config_store.dart';
import 'src_patched/settings_file_lock.dart';

// DS1 协议失败用例夹具：把“已启动的辅助进程 + 一次读改写”交给真实 runLockedSettingsTransaction。
// 每个用例记录是否抛出错误、锁目录是否释放、目标文件是否被改写。
Future<void> main(List<String> args) async {
  final outDir = Directory(args[0]);
  outDir.createSync(recursive: true);
  final base = outDir.path;
  final node = args[1];
  final cli = args[2];
  final cases = <String, dynamic>{};

  Future<void> attempt(String name, String program, int timeoutMs) async {
    final file = File('$base/$name/settings.json');
    file.parent.createSync(recursive: true);
    file.writeAsStringSync('{"sentinel":1}');
    final before = file.readAsStringSync();
    Object? error;
    final started = DateTime.now();
    try {
      final helper = await Process.start(node, ['-e', program, cli, file.absolute.path],
          workingDirectory: outDir.path, environment: Platform.environment);
      await runLockedSettingsTransaction(helper, (text) {
        return jsonEncode({'sentinel': 1, 'changedBy': name});
      }, timeout: Duration(milliseconds: timeoutMs));
    } catch (e) {
      error = e;
    }
    final after = file.readAsStringSync();
    final lockDir = Directory('${file.path}.lock');
    cases[name] = <String, dynamic>{
      'case': name,
      'errorType': error == null ? null : error.runtimeType.toString(),
      'errorText': error == null ? null : error.toString(),
      'fileChanged': before != after,
      'lockDirLeftBehind': lockDir.existsSync(),
      'seconds': DateTime.now().difference(started).inMilliseconds / 1000,
    };
  }

  await attempt('helper-exits-before-frame', 'process.exit(0);', 5000);
  await attempt('helper-outputs-garbage',
      "process.stdout.write('not-json' + String.fromCharCode(10)); process.exit(0);", 5000);
  await attempt('helper-sends-text-then-exits',
      "process.stdout.write(JSON.stringify({text: null}) + String.fromCharCode(10));"
      "setTimeout(function(){ process.exit(0); }, 50);", 5000);
  await attempt('helper-spawn-crash', 'throw new Error("fixture crash");', 5000);
  await attempt('helper-hangs-watchdog',
      "process.stdout.write(JSON.stringify({text: null}) + String.fromCharCode(10));"
      'setTimeout(function(){}, 60000);', 1200);

  stdout.writeln(const JsonEncoder.withIndent('  ').convert(cases));
}

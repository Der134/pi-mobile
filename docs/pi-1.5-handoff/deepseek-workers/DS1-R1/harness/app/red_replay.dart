import 'dart:convert';
import 'dart:io';

import 'baseline_src/config_store.dart';
import 'baseline_src/settings_merge.dart';

// DS1 红例复跑：基线 App 委托机制（C4-R1 同条件）——App 先读，真实 powerline 落盘 above，
// 随后 App 用旧快照原子提交，把扩展刚写的 placement 覆回 below。
Future<void> main(List<String> args) async {
  final caseDir = args[0];
  final node = args[1];
  final writer = args[2];
  final cli = args[3];
  final harnessDir = args[4];
  final file = File('$caseDir/agent/settings.json');
  final before = file.existsSync() ? file.readAsStringSync() : null;
  Map<String, dynamic>? extensionAfter;
  await ConfigStore.update(file, (text) {
    final current = ConfigStore.decode(file, text);
    final child = Process.runSync(node, [writer, 'above'], workingDirectory: harnessDir,
        environment: {
          ...Platform.environment,
          'HARNESS_ROOT': caseDir,
          'W4_ROOT': caseDir,
          'W4_NODE': node,
          'W4_CLI': cli,
        });
    if (child.exitCode != 0) {
      throw StateError('real powerline writer failed: ' + child.stdout.toString() + ' ' + child.stderr.toString());
    }
    extensionAfter = jsonDecode(file.readAsStringSync()) as Map<String, dynamic>;
    mergeSettingsPatch(current, {'defaultProvider': 'probe-DS1-app'});
    return jsonEncode(current);
  });
  final after = jsonDecode(file.readAsStringSync()) as Map<String, dynamic>;
  final extensionPlacement = (extensionAfter?['powerline'] as Map?)?['placement'];
  final finalPlacement = (after['powerline'] as Map?)?['placement'];
  final lost = extensionPlacement == 'above' && finalPlacement == 'below';
  final appFieldPresent = after['defaultProvider'] == 'probe-DS1-app';
  final result = <String, dynamic>{
    'scheduling': 'baseline App read -> real powerline command write -> App atomic commit (no cross-process lock)',
    'before': before == null ? null : jsonDecode(before),
    'extensionAfter': extensionAfter,
    'after': after,
    'extensionUpdateLost': lost,
    'appFieldPresent': appFieldPresent,
  };
  Directory('$caseDir/logs').createSync(recursive: true);
  File('$caseDir/logs/red-result.json')
      .writeAsStringSync(const JsonEncoder.withIndent('  ').convert(result));
  stdout.writeln(jsonEncode(result));
  if (!lost || !appFieldPresent) exitCode = 1;
}

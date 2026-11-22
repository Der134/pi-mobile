import 'dart:convert';
import 'dart:io';
import 'sources/config_store.dart';
import 'sources/settings_merge.dart';

Future<void> main(List<String> args) async {
  final file = File('${args[0]}/agent/settings.json');
  final settingsBefore = await file.readAsString();
  late Map<String,dynamic> extensionAfter;
  await ConfigStore.update(file, (text) {
    final current = ConfigStore.decode(file, text);
    // Controlled OS scheduling boundary after the App read, before its commit.
    final extension = Process.runSync(args[1], [args[2]], workingDirectory: args[0]);
    if (extension.exitCode != 0) throw StateError('${extension.stdout}\n${extension.stderr}');
    extensionAfter = jsonDecode(file.readAsStringSync()) as Map<String,dynamic>;
    mergeSettingsPatch(current, {'defaultProvider':'probe-C4-app'});
    return jsonEncode(current);
  });
  final after = await ConfigStore.read(file);
  final result = {'scheduling':'App read -> real powerline command read/write -> App atomic commit',
    'before':jsonDecode(settingsBefore),'extensionAfter':extensionAfter,'after':after,
    'extensionUpdateLost':extensionAfter['powerline']['placement']=='above' && after['powerline']['placement']=='below'};
  File('${args[0]}/logs/race-result.json').writeAsStringSync(const JsonEncoder.withIndent('  ').convert(result));
  print(jsonEncode(result));
  if (after['powerline']['placement'] != 'above') throw StateError('App commit lost the concurrent extension update');
}

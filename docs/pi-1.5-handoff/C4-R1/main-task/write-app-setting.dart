import 'dart:convert';
import 'dart:io';
import 'sources/config_store.dart';
import 'sources/settings_merge.dart';
Future<void> main(List<String> args) async {
  await ConfigStore.update(File(args[0]), (text) {
    final current = ConfigStore.decode(File(args[0]), text);
    mergeSettingsPatch(current, jsonDecode(args[1]) as Map<String,dynamic>);
    return jsonEncode(current);
  });
}

import 'dart:async';
class SharedPreferences {
  static final instance = SharedPreferences();
  final data = <String, Object>{};
  static Future<SharedPreferences> getInstance() async => instance;
  String? getString(String k) => data[k] as String?;
  List<String>? getStringList(String k) => data[k] as List<String>?;
  Future<bool> setString(String k, String v) { data[k] = v; return Future.value(true); }
  Future<bool> setStringList(String k, List<String> v) async { data[k] = v; return true; }
  Future<bool> remove(String k) async { data.remove(k); return true; }
}

import 'dart:io';
import 'dart:async';
class EngineSetup {
  static late String root;
  static Completer<void>? supportGate;
  static Future<Directory> supportDir() async { final g = supportGate; supportGate = null; if (g != null) await g.future; return Directory(root); }
  static Future<Directory> piHome() async => Directory('$root/pihome');
  static Future<File> piCli() async => File('$root/cli.js');
  static Future<File> npmCli() async => File('$root/npm-cli.js');
  static Future<void> ensureLibs() async {}
  static Future<void> extractNpm() async {}
  static Future<({bool installed, bool needsUpdate, int markerVersion, String piVersion})> assetsStatus() async => (installed:true, needsUpdate:false, markerVersion:12, piVersion:'1.3.0');
}

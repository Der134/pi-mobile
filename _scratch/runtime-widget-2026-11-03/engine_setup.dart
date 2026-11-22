import 'dart:io';
class EngineSetup {
 static late String root;
 static Future<Directory> supportDir() async=>Directory(root);
 static Future<Directory> piHome() async=>Directory('$root/pihome');
 static Future<File> piCli() async=>File('$root/cli.js');
 static Future<File> npmCli() async=>File('$root/npm-cli.js');
 static Future<void> ensureLibs() async{}
 static Future<void> extractNpm() async{}
 static Future<void> extractPi({bool force=false,void Function(int)? onProgress}) async{}
 static Future<ProcessResult> runPiVersion(String node) async=>ProcessResult(0,0,'1.3.0','');
 static Future<({bool installed,bool needsUpdate,int markerVersion,String piVersion})> assetsStatus() async=>(installed:true,needsUpdate:false,markerVersion:12,piVersion:'1.3.0');
}

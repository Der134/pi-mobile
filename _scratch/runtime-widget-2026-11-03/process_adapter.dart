import 'dart:io' as io;
import 'dart:async';
class Process implements io.Process {
 Process(this.raw,this.cwd){raw.exitCode.then((c){alive=false;print('EXIT pid=$pid code=$c');});}
 final io.Process raw;final String? cwd;bool alive=true;
 int get pid=>raw.pid;
 io.IOSink get stdin=>raw.stdin;
 Stream<List<int>> get stdout=>raw.stdout;
 Stream<List<int>> get stderr=>raw.stderr;
 Future<int> get exitCode=>raw.exitCode;
 bool kill([io.ProcessSignal signal=io.ProcessSignal.sigterm]){killed.add(pid);print('KILL pid=$pid');return raw.kill(signal);}
 static final all=<Process>[];
 static final killed=<int>[];
 static Future<Process> start(String exe,List<String> args,{String? workingDirectory,Map<String,String>? environment}) async {
  final rpc=args.contains('--mode');
  print('SPAWN requested rpc=$rpc');
  final p=await io.Process.start('F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe',['${io.Directory.current.path}/child.dart',if(!rpc)'once'],workingDirectory:workingDirectory);
  final wrapped=Process(p,workingDirectory);if(rpc)all.add(wrapped); print('CHILD rpc=$rpc pid=${p.pid} cwd=$workingDirectory');return wrapped;
 }
 static Future<io.ProcessResult> run(String exe,List<String> args,{String? workingDirectory,Map<String,String>? environment})async=>io.ProcessResult(0,0,'1.3.0','');
}

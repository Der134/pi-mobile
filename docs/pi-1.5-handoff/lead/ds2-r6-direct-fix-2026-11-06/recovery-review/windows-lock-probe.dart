import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'dart:isolate';

Future<String> attempt(String path) async {
  final f=await File(path).open(mode:FileMode.append);
  try {
    await f.lock(FileLock.exclusive);
    await f.unlock();
    return 'acquired';
  } on FileSystemException catch(e) {
    return 'error:${e.osError?.errorCode}:${e.osError?.message}';
  } finally { await f.close(); }
}

Future<void> main(List<String> args) async {
  if(args.isNotEmpty && args.first=='holder'){
    final file=await File(args[1]).open(mode:FileMode.append);
    await file.lock(FileLock.exclusive);
    stdout.writeln('READY');
    await Future<void>.delayed(const Duration(minutes:2));
    await file.unlock();await file.close();return;
  }
  final dir=await Directory.systemTemp.createTemp('pipocket-win-lock-');
  try {
    final path='${dir.path}${Platform.pathSeparator}guard.lock';
    final a=await File(path).open(mode:FileMode.append);
    await a.lock(FileLock.exclusive);
    final same=await attempt(path);
    final isolate=await Isolate.run(()=>attempt(path));
    await a.unlock();await a.close();
    final after=await attempt(path);
    final child=await Process.start(Platform.resolvedExecutable,[Platform.script.toFilePath(),'holder',path]);
    final lines=StreamIterator(child.stdout.transform(utf8.decoder).transform(const LineSplitter()));
    if(!await lines.moveNext() || lines.current!='READY')throw StateError('holder not ready');
    final held=await attempt(path);
    final killed=child.kill();
    final exit=await child.exitCode.timeout(const Duration(seconds:5));
    await lines.cancel();
    final afterKill=await attempt(path);
    final result={'sameProcess':same,'otherIsolate':isolate,'afterRelease':after,
      'otherProcessHeld':held,'killRequested':killed,'holderExit':exit,'afterKill':afterKill};
    print(jsonEncode(result));
    if(!same.startsWith('error:')||!isolate.startsWith('error:')||after!='acquired'||!held.startsWith('error:')||afterKill!='acquired')exitCode=1;
  } finally {if(dir.existsSync())await dir.delete(recursive:true);}
}

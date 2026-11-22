import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'package:pipocket/asset_transaction_lock.dart';
import 'package:pipocket/engine_asset_transaction.dart';

const p=['dist/bundle/cli.js','dist/core/agent-session.js','dist/modes/rpc/rpc-mode.js','package.json','node_modules/jiti/package.json'];
const n=['bin/npm-cli.js','lib/cli.js','package.json'];
Future<void> main(List<String> args) async {
  if(args.isNotEmpty && args.first=='worker'){
    await EngineAssetTransaction().recoverBundle(Directory(args[1]));
    stdout.writeln('ok');return;
  }
  if(args.isNotEmpty && args.first=='holder'){
    await AssetTransactionLock.run(Directory(args[1]),() async {
      stdout.writeln('READY');await Future<void>.delayed(const Duration(minutes:2));
    });return;
  }
  final packageConfig=File('.dart_tool/package_config.json').absolute.path;
  final source=Directory('D:/PiAndroidTemp/workspaces/lifecycle-400147f3f34e448d8175b9ea29fa2484/ds1-fsync-rfc/support');
  final results=<Map<String,dynamic>>[];
  for(var iteration=0;iteration<3;iteration++){
    final root=await Directory.systemTemp.createTemp('pipocket-lock-transaction-');
    try {
      final id='999999-${111111+iteration}';final backup=Directory('${root.path}/.engine-assets-old-$id');
      for(final rel in <String>[for(final x in p)'pi-apk/$x',for(final x in n)'npm/$x']){
        for(final parent in [root,backup]){
          final f=File('${parent.path}/$rel');await f.parent.create(recursive:true);
          await File('${source.path}/$rel').copy(f.path);
        }
      }
      final marker=await File('${source.path}/.engine-assets-active.json').readAsBytes();
      await File('${root.path}/.engine-assets-active.json').writeAsBytes(marker);
      await File('${backup.path}/active.json').writeAsBytes(marker);
      final journal=File('${root.path}/.engine-assets-journal.json');
      final record=jsonEncode({'id':id,'hadPi':true,'hadNpm':true,'hadMarker':true});
      await journal.writeAsString(record);
      Future<ProcessResult> worker()=>Process.run(Platform.resolvedExecutable,
        ['--packages=$packageConfig',Platform.script.toFilePath(),'worker',root.path]);
      final both=await Future.wait([worker(),worker()]);
      final valid=EngineAssetTransaction().isBundleInstalled(root,16,'1.5.0',p,n);
      if(both.any((x)=>x.exitCode!=0)||!valid||journal.existsSync()) throw StateError('cross-process recovery failed: $both');
      results.add({'workersExit':both.map((x)=>x.exitCode).toList(),'valid':valid});
    }finally{if(root.existsSync())await root.delete(recursive:true);}
  }
  final root=await Directory.systemTemp.createTemp('pipocket-lock-holder-');
  Process? holder;
  try {
    final journal=File('${root.path}/.engine-assets-journal.json');
    await journal.writeAsString('{invalid');
    holder=await Process.start(Platform.resolvedExecutable,
      ['--packages=$packageConfig',Platform.script.toFilePath(),'holder',root.path]);
    final lines=StreamIterator(holder.stdout.transform(utf8.decoder).transform(const LineSplitter()));
    if(!await lines.moveNext()||lines.current!='READY')throw StateError('holder did not start');
    final watch=Stopwatch()..start();Object? failure;
    try{await EngineAssetTransaction().recoverBundle(root);}catch(e){failure=e;}
    final elapsed=watch.elapsedMilliseconds;
    if(failure==null||!failure.toString().contains('资产锁超时')||elapsed<4800||await journal.readAsString()!='{invalid'){
      throw StateError('timeout failure wrong: $failure $elapsed');
    }
    final holderExited=await Future.any<bool>([
      holder.exitCode.then((_)=>true),Future<bool>.delayed(Duration.zero,()=>false)]);
    if(holderExited)throw StateError('holder exited before timeout');
    final killed=holder.kill();final exit=await holder.exitCode.timeout(const Duration(seconds:5));
    await lines.cancel();holder=null;
    await journal.delete();
    await EngineAssetTransaction().recoverBundle(root);
    final lock=File('${root.path}/${AssetTransactionLock.fileName}');
    if(!lock.existsSync())throw StateError('stable lock file disappeared');
    var resetBlocked=false;
    try{await EngineAssetTransaction().forceResetEntries(root,names:[AssetTransactionLock.fileName]);}
    catch(_){resetBlocked=true;}
    if(!resetBlocked)throw StateError('reset accepted lock path');
    var operationFailed=false;
    try{await AssetTransactionLock.run(root,() async {throw StateError('controlled failure');});}
    catch(e){operationFailed=e.toString().contains('controlled failure');}
    final afterException=await AssetTransactionLock.run(root,() async=>'acquired');
    if(!operationFailed||afterException!='acquired')throw StateError('exception did not release lock');
    print(jsonEncode({'crossProcess':results,'timeoutMs':elapsed,'holderKillRequested':killed,
      'holderAliveAtTimeout':!holderExited,'holderExit':exit,'reacquireAfterKill':true,'journalPreservedOnTimeout':true,
      'stableLockPreserved':true,'lockResetRejected':true,'exceptionReleasesLock':true}));
  }finally{
    if(holder!=null){holder.kill();await holder.exitCode;}
    if(root.existsSync())await root.delete(recursive:true);
  }
}

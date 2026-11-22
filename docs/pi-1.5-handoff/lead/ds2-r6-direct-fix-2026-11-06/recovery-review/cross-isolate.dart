import 'dart:convert';
import 'dart:io';
import 'dart:isolate';
import 'package:pipocket/engine_asset_transaction.dart';

const p=['dist/bundle/cli.js','dist/core/agent-session.js','dist/modes/rpc/rpc-mode.js','package.json','node_modules/jiti/package.json'];
const n=['bin/npm-cli.js','lib/cli.js','package.json'];
Future<void> main() async {
  final source=Directory('D:/PiAndroidTemp/workspaces/lifecycle-400147f3f34e448d8175b9ea29fa2484/ds1-fsync-rfc/support');
  final results=<Map<String,dynamic>>[];
  for(var i=0;i<3;i++){
    final root=await Directory.systemTemp.createTemp('pipocket-cross-isolate-');
    try {
      final id='777777-${888888+i}';final backup=Directory('${root.path}/.engine-assets-old-$id');
      for(final rel in <String>[for(final x in p)'pi-apk/$x',for(final x in n)'npm/$x']) {
        for(final parent in [root,backup]) {
          final f=File('${parent.path}/$rel');await f.parent.create(recursive:true);
          await File('${source.path}/$rel').copy(f.path);
        }
      }
      final marker=await File('${source.path}/.engine-assets-active.json').readAsBytes();
      await File('${root.path}/.engine-assets-active.json').writeAsBytes(marker);
      await File('${backup.path}/active.json').writeAsBytes(marker);
      await File('${root.path}/.engine-assets-journal.json').writeAsString(jsonEncode({'id':id,'hadPi':true,'hadNpm':true,'hadMarker':true}));
      final path=root.path;
      Future<String> invoke()=>Isolate.run(() async {
        try{await EngineAssetTransaction().recoverBundle(Directory(path));return 'ok';}
        catch(e){return e.toString();}
      });
      final both=await Future.wait([invoke(),invoke()]);
      results.add({'outcomes':both,'validAfter':EngineAssetTransaction().isBundleInstalled(root,16,'1.5.0',p,n),
        'journalAfter':File('${root.path}/.engine-assets-journal.json').existsSync()});
    }finally{if(root.existsSync())await root.delete(recursive:true);}
  }
  print(jsonEncode({'results':results,'limitation':'controlled Dart isolates on Windows, not Android or separate-process proof'}));
}

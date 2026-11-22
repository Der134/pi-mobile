import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'package:pipocket/engine_asset_transaction.dart';

Future<void> main(List<String> args) async {
  final root = Directory(args.single);
  root.createSync(recursive: false);
  final results = <Map<String, Object?>>[];
  for (var i=0; i<40; i++) {
    final trial = Directory('${root.path}/case-$i')..createSync();
    final backup = Directory('${trial.path}/.engine-assets-old-1-1')..createSync();
    Directory('${trial.path}/.engine-assets-staging-1-1').createSync();
    for (final name in ['pi-apk', 'npm']) {
      Directory('${trial.path}/$name').createSync();
      File('${trial.path}/$name/canary').writeAsStringSync('new');
      Directory('${backup.path}/$name').createSync();
      File('${backup.path}/$name/canary').writeAsStringSync('old');
    }
    File('${trial.path}/.engine-assets-journal.json').writeAsStringSync(jsonEncode({'id':'1-1','hadPi':true,'hadNpm':true,'hadMarker':false}));
    final tx = EngineAssetTransaction();
    Future<String> run() async { try {await tx.recoverBundle(trial);return 'success';} catch (e) {return '$e';} }
    final outcomes = i < 20 ? await Future.wait([run(),run()]) : [await run(),await run()];
    results.add({'mode':i < 20 ? 'concurrent' : 'sequential','outcomes':outcomes,'pi':File('${trial.path}/pi-apk/canary').existsSync()?File('${trial.path}/pi-apk/canary').readAsStringSync():null,'npm':File('${trial.path}/npm/canary').existsSync()?File('${trial.path}/npm/canary').readAsStringSync():null,'journal':File('${trial.path}/.engine-assets-journal.json').existsSync()});
  }
  final data = jsonEncode({'root':root.path,'results':results});
  File('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/heartbeat-diagnostic/ASSETGATE-RECOVERY-RED.json').writeAsStringSync(data);
  print(data);
}

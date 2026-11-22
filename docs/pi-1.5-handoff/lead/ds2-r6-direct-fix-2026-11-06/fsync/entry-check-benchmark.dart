import 'dart:convert';
import 'dart:io';
import 'package:pipocket/engine_asset_transaction.dart' as old;
import 'entry-fix.dart' as candidate;

void main(List<String> args) {
  final root = Directory(args.single);
  const p = ['dist/bundle/cli.js','dist/core/agent-session.js','dist/modes/rpc/rpc-mode.js','package.json','node_modules/jiti/package.json'];
  const n = ['bin/npm-cli.js','lib/cli.js','package.json'];
  final a = old.EngineAssetTransaction();
  final b = candidate.EngineAssetTransaction();
  final aTimes = <int>[], bTimes = <int>[];
  for (var i = 0; i < 20; i++) {
    var w = Stopwatch()..start();
    if (!a.isBundleInstalled(root,16,'1.5.0',p,n)) throw StateError('old failed');
    aTimes.add(w.elapsedMicroseconds);
    w = Stopwatch()..start();
    if (!b.isBundleInstalled(root,16,'1.5.0',p,n)) throw StateError('candidate failed');
    bTimes.add(w.elapsedMicroseconds);
  }
  print(jsonEncode({'iterations':20,'old_us':aTimes,'candidate_us':bTimes,'scope':'alternating host warm cache, not Android'}));
}

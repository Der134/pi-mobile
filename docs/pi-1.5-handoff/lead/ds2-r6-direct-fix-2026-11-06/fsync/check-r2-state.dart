import 'dart:convert';
import 'dart:io';
import 'entry-fix-r2.dart';

void main(List<String> args) {
  final root=Directory(args.single);
  const p=['dist/bundle/cli.js','dist/core/agent-session.js','dist/modes/rpc/rpc-mode.js','package.json','node_modules/jiti/package.json'];
  const n=['bin/npm-cli.js','lib/cli.js','package.json'];
  print(jsonEncode({'installed':EngineAssetTransaction().isBundleInstalled(root,16,'1.5.0',p,n)}));
}

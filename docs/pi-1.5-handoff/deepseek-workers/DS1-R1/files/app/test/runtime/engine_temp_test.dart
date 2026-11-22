import 'dart:convert';
import 'dart:io';
import 'package:flutter_test/flutter_test.dart';
import 'package:pipocket/engine_service.dart';
import 'engine_lifecycle_test.dart' as helpers;
import 'settings_override.dart';

class TempProbeLauncher extends helpers.Launcher {
  Map<String, dynamic>? observed;
  @override
  Future<Process> start(String executable, List<String> arguments,
      {required String workingDirectory, required Map<String, String> environment}) async {
    final result = await Process.run('D:/Programs/nodejs/node.exe', ['-e',
      "const fs=require('fs'),os=require('os'),path=require('path');const root=os.tmpdir();const p=fs.mkdtempSync(path.join(root,'probe-'));fs.writeFileSync(path.join(p,'ok'),'ok');console.log(JSON.stringify({root,content:fs.readFileSync(path.join(p,'ok'),'utf8')}));fs.rmSync(p,{recursive:true});"],
      environment: {...environment, 'TEMP': environment['TMPDIR']!, 'TMP': environment['TMPDIR']!});
    expect(result.exitCode, 0, reason: result.stderr.toString());
    observed = jsonDecode(result.stdout as String) as Map<String, dynamic>;
    return super.start(executable, arguments, workingDirectory: workingDirectory, environment: environment);
  }
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  test('engine supplies writable private temporary directory to child process', () async {
    final base = Directory.systemTemp.createTempSync('pi-temp-env-');
    final support = Directory('${base.path}/files')..createSync();
    File('${support.path}/cli.js').writeAsStringSync('// test process boundary');
    File('${support.path}/libnode.so').writeAsStringSync('test process boundary');
    final launcher = TempProbeLauncher();
    final service = EngineService(settingsTransactionOverride: skipSettingsTransaction, launcher: launcher, startupIo: helpers.Startup(support), platform: helpers.Native(support));
    try {
      await service.start();
      expect(Directory(launcher.observed!['root'] as String).resolveSymbolicLinksSync(),
          Directory('${base.path}/cache').resolveSymbolicLinksSync());
      expect(launcher.observed!['content'], 'ok');
    } finally {
      await service.stop();
      for (final process in launcher.processes) { await process.dispose(); }
      base.deleteSync(recursive: true);
    }
  });
}

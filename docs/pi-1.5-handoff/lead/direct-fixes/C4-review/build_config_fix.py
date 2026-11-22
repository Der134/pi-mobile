import difflib
import hashlib
import json
import pathlib
import tempfile
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[5]
OUT = pathlib.Path(__file__).resolve().parent
T = pathlib.Path(tempfile.mkdtemp(prefix='pipocket-C4-config-fix-'))
S = T / 'candidate'
SOURCE = ROOT / 'docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip'
FILES = OUT / 'files'
FILES.mkdir(exist_ok=True)
original = {}
with zipfile.ZipFile(SOURCE) as z:
    for n in ['app/lib/engine_service.dart', 'app/lib/settings_manager.dart', 'app/lib/config_store.dart',
              'app/lib/settings_merge.dart']:
        original[n] = z.read(n).decode('utf-8')
        p = S / n
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(z.read(n))

helper = r'''import 'dart:async';
import 'dart:convert';
import 'dart:io';

// The engine already ships this dependency; resolve from its actual CLI path.
const settingsLockProgram = r"""
const fs = require('node:fs');
const path = require('node:path');
const readline = require('node:readline');
const lockfile = require('node:module').createRequire(process.argv[1])('proper-lockfile');
(async () => {
  const file = process.argv[2];
  const input = readline.createInterface({ input: process.stdin });
  const messages = input[Symbol.asyncIterator]();
  fs.mkdirSync(path.dirname(file), { recursive: true });
  const release = await lockfile.lock(file, {
    realpath: false, retries: { retries: 250, minTimeout: 20, maxTimeout: 20, randomize: false }
  });
  let temp;
  try {
    const text = fs.existsSync(file) ? new TextDecoder('utf-8', { fatal: true }).decode(fs.readFileSync(file)) : null;
    process.stdout.write(JSON.stringify({ text }) + '\n');
    const message = await messages.next();
    if (message.done) return;
    const { next } = JSON.parse(message.value);
    if (typeof next !== 'string') throw new Error('Invalid settings transaction');
    const decoded = JSON.parse(next);
    if (!decoded || typeof decoded !== 'object' || Array.isArray(decoded)) throw new Error('Settings must be an object');
    temp = `${file}.tmp-${process.pid}-${Date.now()}`;
    const mode = fs.existsSync(file) ? fs.statSync(file).mode : 0o600;
    fs.writeFileSync(temp, next, { flag: 'wx', mode });
    fs.renameSync(temp, file);
    process.stdout.write('{"committed":true}\n');
  } finally {
    if (temp && fs.existsSync(temp)) fs.unlinkSync(temp);
    await release();
    input.close();
  }
})().catch(error => { console.error(error.stack || String(error)); process.exitCode = 1; });
""";

Future<void> commitSettingsProcess(Process locker, String Function(String?) change) async {
  final errors = locker.stderr.transform(utf8.decoder).join();
  final output = StreamIterator(locker.stdout.transform(utf8.decoder).transform(const LineSplitter()));
  Object? failure;
  try {
    if (!await output.moveNext()) throw StateError('Settings transaction exited before reading');
    final frame = jsonDecode(output.current) as Map<String, dynamic>;
    final next = change(frame['text'] as String?);
    locker.stdin.writeln(jsonEncode({'next': next}));
    await locker.stdin.close();
    if (!await output.moveNext() || jsonDecode(output.current)['committed'] != true) {
      throw StateError('Settings transaction exited before commit acknowledgement');
    }
  } catch (error) {
    failure = error;
    rethrow;
  } finally {
    try { await locker.stdin.close(); } on StateError { /* already closed */ }
    final exit = await locker.exitCode;
    final errorText = await errors;
    await output.cancel();
    if (failure == null && exit != 0) throw StateError('Settings lock helper failed ($exit): $errorText');
  }
}
'''
hp = S / 'app/lib/settings_file_lock.dart'
hp.write_text(helper, encoding='utf-8', newline='\n')

settings = original['app/lib/settings_manager.dart']
settings = settings.replace('    await ConfigStore.update(f, (text) {\n      final cur = ConfigStore.decode(f, text);\n      change(cur);\n      return jsonEncode(cur);\n    });',
                            '    await ConfigStore.update(f, (text) {\n      final cur = ConfigStore.decode(f, text);\n      change(cur);\n      return jsonEncode(cur);\n    }, transaction: _svc.settingsTransaction);', 1)
(S/'app/lib/settings_manager.dart').write_text(settings, encoding='utf-8', newline='\n')

service = original['app/lib/engine_service.dart']
service = service.replace("import 'context_stats.dart';", "import 'context_stats.dart';\nimport 'config_store.dart';\nimport 'settings_file_lock.dart';", 1)
start = service.index('    Map<String, dynamic> conf = {};', service.index('Future<void> _ensureShellPath'))
end = service.index('\n  }', start)
service = service[:start] + '''    await ConfigStore.update(f, (text) {
      final conf = ConfigStore.decode(f, text);
      final cur = conf['shellPath'] as String?;
      if (cur == null || cur.isEmpty || cur.endsWith('libbash.so')) {
        conf['shellPath'] = '$nativeDir/libbash.so';
      }
      return jsonEncode(conf);
    }, transaction: settingsTransaction);''' + service[end:]
start = service.index('    Map<String, dynamic> conf = {};', service.index('Future<void> _injectNpmCommand'))
end = service.index('\n  }', start)
service = service[:start] + '''    await ConfigStore.update(f, (text) {
      final conf = ConfigStore.decode(f, text);
      final cur = conf['npmCommand'];
      final ours = cur is List && cur.isNotEmpty && '${cur.last}'.endsWith('npm-cli.js');
      if (!File(cli).existsSync()) {
        if (ours) conf.remove('npmCommand');
      } else if (!(cur is List && cur.isNotEmpty && !ours)) {
        conf['npmCommand'] = ['$nativeDir/libnode.so', cli];
      }
      return jsonEncode(conf);
    }, transaction: settingsTransaction);''' + service[end:]
service = service.replace("'PIPOCKET_NODE_BIN': nodeBin.path,", "'PIPOCKET_NODE_BIN': nodeBin.path,\n          'PIPOCKET_PI_CLI': cliPath,", 1)
service = service.replace("          'PI_CODING_AGENT_DIR': home,", "          'PI_CODING_AGENT_DIR': home,\n          'PIPOCKET_PI_CLI': cli.path,", 1)
at = service.index('  /// 沙盒内一次性执行 pi CLI')
service = service[:at] + '''  Future<void> settingsTransaction(File file, String Function(String?) change) async {
    final ctx = await _cliContext();
    final locker = await Process.start(ctx.node,
      ['-e', settingsLockProgram, ctx.cli, file.absolute.path],
      workingDirectory: ctx.cwd, environment: ctx.env);
    await commitSettingsProcess(locker, change);
  }

''' + service[at:]
(S/'app/lib/engine_service.dart').write_text(service, encoding='utf-8', newline='\n')

config = original['app/lib/config_store.dart']
config = config.replace('static Future<void> update(File file, String Function(String? text) change) {',
                        'static Future<void> update(File file, String Function(String? text) change,\n      {Future<void> Function(File, String Function(String?))? transaction}) {', 1)
config = config.replace('      final text = await readText(file);\n      decode(file, text);\n      final next = change(text);\n      await atomicWrite(file, next);',
'''      if (transaction != null) {
        await transaction(file, (text) { decode(file, text); return change(text); });
      } else {
        final text = await readText(file);
        decode(file, text);
        final next = change(text);
        await atomicWrite(file, next);
      }''', 1)
(S/'app/lib/config_store.dart').write_text(config, encoding='utf-8', newline='\n')

powerline_path = 'packages/pi-powerline-footer/index.ts'
powerline_before = (ROOT/'docs/pi-1.5-handoff/C4-R1/main-task/powerline-index.ts').read_text(encoding='utf-8')
powerline = powerline_before.replace('import { join, dirname } from "node:path";',
                                     'import { join, dirname } from "node:path";\nimport { createRequire } from "node:module";', 1)
start = powerline.index('function writePowerlineSetting(cwd:')
end = powerline.index('\nfunction writePowerlinePresetSetting', start)
old = powerline[start:end]
new = '''function writePowerlineSetting(cwd: string, update: (existingPowerlineSetting: unknown) => unknown): boolean {
  const globalSettingsPath = getSettingsPath();
  const projectSettingsPath = getProjectSettingsPath(cwd);
  const projectExisted = existsSync(projectSettingsPath);
  const releases: Array<() => void> = [];
  try {
    const hostCli = process.env.PIPOCKET_PI_CLI;
    if (hostCli) {
      const lockfile = createRequire(hostCli)("proper-lockfile");
      for (const path of [globalSettingsPath, ...(projectExisted ? [projectSettingsPath] : [])]) {
        mkdirSync(dirname(path), { recursive: true });
        for (let attempt = 0; ; attempt++) {
          try {
            releases.push(lockfile.lockSync(path, { realpath: false }));
            break;
          } catch (error) {
            if ((error as NodeJS.ErrnoException).code !== "ELOCKED" || attempt === 249) throw error;
            Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 20);
          }
        }
      }
    }
    const globalSettings = readWritableSettingsFile(globalSettingsPath);
    const projectSettings = projectExisted ? readWritableSettingsFile(projectSettingsPath) : {};
    if (globalSettings === null || projectSettings === null) return false;
    const writeToProject = Object.prototype.hasOwnProperty.call(projectSettings, "powerline");
    const settingsPath = writeToProject ? projectSettingsPath : globalSettingsPath;
    const settings = writeToProject ? projectSettings : globalSettings;
    settings.powerline = update(settings.powerline);
    mkdirSync(dirname(settingsPath), { recursive: true });
    writeFileSync(settingsPath, JSON.stringify(settings, null, 2) + "\\n");
    return true;
  } catch (error) {
    console.debug(`[powerline-footer] Failed to persist powerline setting:`, error);
    return false;
  } finally {
    for (const release of releases.reverse()) release();
  }
}
'''
assert old != new
powerline = powerline[:start] + new + powerline[end:]
pp = S/powerline_path
pp.parent.mkdir(parents=True, exist_ok=True)
pp.write_text(powerline, encoding='utf-8', newline='\n')
original[powerline_path] = powerline_before
original['app/lib/settings_file_lock.dart'] = ''

patch = []
for rel in ['app/lib/engine_service.dart','app/lib/settings_manager.dart','app/lib/config_store.dart','app/lib/settings_file_lock.dart',powerline_path]:
    before = original[rel]
    after = (S/rel).read_text(encoding='utf-8')
    patch.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True),
                                   fromfile='a/'+rel if before else '/dev/null',tofile='b/'+rel))
    p = FILES/rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes((S/rel).read_bytes())
(OUT/'config-settings-common-lock.patch').write_text(''.join(patch),encoding='utf-8',newline='\n')
(OUT/'CONFIG-TEMP.json').write_text(json.dumps({'root':str(T),'candidate':str(S),'source':str(SOURCE),
    'sourceSha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'retainedForRootCleanup':True},indent=2)+'\n',encoding='utf-8')
print(str(T))

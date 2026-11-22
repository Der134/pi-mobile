import hashlib
import json
from pathlib import Path
import shutil
import subprocess

out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))
good=root/'assetgate/app'
bad=root/'assetgate-spawn-red-c/app'
bad.mkdir(parents=True)
for name in ('lib','assets','test'):shutil.copytree(good/name,bad/name)
for name in ('pubspec.yaml','pubspec.lock','analysis_options.yaml'):shutil.copyfile(good/name,bad/name)
(bad/'.dart_tool').mkdir()
for name in ('package_config.json','package_graph.json'):shutil.copyfile(good/'.dart_tool'/name,bad/'.dart_tool'/name)
engine=bad/'lib/engine_service.dart'
b=engine.read_bytes(); eol=b'\r\n' if b'\r\n' in b else b'\n'; s=b.replace(b'\r\n',b'\n')
new=b"""      final process = await Process.start(
        ctx.node,
        [ctx.cli, '--version'],
        workingDirectory: ctx.cwd,
        environment: {...ctx.env, 'NODE_OPTIONS': ?heapNodeOptions},
      );
      _trackAssetProcess(process.exitCode);
      final result = await Future.wait<dynamic>([
        process.exitCode,
        process.stdout.transform(systemEncoding.decoder).join(),
        process.stderr.transform(systemEncoding.decoder).join(),
      ]).timeout(const Duration(seconds: 20));
      final code = result[0] as int;
      final out = (result[1] as String).trim();
      if (code != 0 || out.isEmpty) {
        final err = (result[2] as String).trim();
        return {'version': null, 'error': '""" + '退出码'.encode() + b""" $code${err.isEmpty ? '' : ' """ + '·'.encode() + b""" $err'}'};"""
old=b"""      final process = Process.run(
        ctx.node,
        [ctx.cli, '--version'],
        workingDirectory: ctx.cwd,
        environment: {...ctx.env, 'NODE_OPTIONS': ?heapNodeOptions},
      );
      _trackAssetProcess(process);
      final r = await process.timeout(const Duration(seconds: 20));
      final out = '${r.stdout}'.trim();
      if (r.exitCode != 0 || out.isEmpty) {
        final err = '${r.stderr}'.trim();
        return {'version': null, 'error': '""" + '退出码'.encode() + b""" ${r.exitCode}${err.isEmpty ? '' : ' """ + '·'.encode() + b""" $err'}'};"""
if s.count(new)!=1:
    pos=s.find(b'      final process = await Process.start(')
    raise AssertionError((repr(new),repr(s[pos:pos+len(new)+80])))
prior=s.replace(new,old).replace(b'\n',eol)
assert hashlib.sha256(prior).hexdigest()=='c9a820075f3ee8dcc4228f54f31b7507d08608bebffa7b61d4d08886fd1ab89b'
engine.write_bytes(prior)
cmd=['F:/flutter-sdk/bin/flutter.bat','--suppress-analytics','test','--no-pub','test/runtime/engine_lifecycle_test.dart','--plain-name','asset_gate_failed_version_spawn_releases_asset_access']
results={}
for name,work in [('red',bad),('green',good)]:
    p=subprocess.run(cmd,cwd=work,capture_output=True)
    (out/f'spawn-{name}.stdout.log').write_bytes(p.stdout)
    (out/f'spawn-{name}.stderr.log').write_bytes(p.stderr)
    results[name]={'exit':p.returncode,'engine_sha256':hashlib.sha256((work/'lib/engine_service.dart').read_bytes()).hexdigest(),'test_sha256':hashlib.sha256((work/'test/runtime/engine_lifecycle_test.dart').read_bytes()).hexdigest()}
assert results['red']['exit']==1 and results['green']['exit']==0
assert results['red']['test_sha256']==results['green']['test_sha256']
(out/'SPAWN-RED-GREEN.json').write_text(json.dumps({'argv':cmd,'results':results},indent=2),encoding='utf-8')
print(json.dumps(results,indent=2))

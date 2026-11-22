from pathlib import Path
import hashlib,json,subprocess,tempfile
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[3]
product=ROOT/'docs/pi-1.5-handoff/deepseek-workers/DS2/product/app/lib/engine_asset_transaction.dart'
work=Path(tempfile.mkdtemp(prefix='ds2-reset-audit-'))
probe=work/'reset.dart'
probe.write_text("""import 'dart:io';
import 'dart:convert';
import '%s';
Future<void> main(List<String> args) async {
 final support=Directory('${args.single}/support')..createSync();
 final installer=EngineAssetTransaction();
 for(final name in ['.pipocket-lens-assets-old-A','.pipocket-lens-assets-old-B']) {
   final d=Directory('${support.path}/$name')..createSync();
   File('${d.path}/owned-canary').writeAsStringSync(name);
 }
 final attempts=<String>[];
 for(var i=0;i<2;i++) {
   try { await installer.install(support,'pipocket-lens-assets',[],2,[]); attempts.add('unexpected success'); }
   catch(e) { attempts.add(e.toString()); }
   if(i==0) await installer.forceResetBundle(support);
 }
 final residual=support.listSync().map((e)=>e.path.split(Platform.pathSeparator).last).toList();
 if(attempts.any((s)=>!s.contains('旧资产恢复状态不明')) ||
    !residual.contains('.pipocket-lens-assets-old-A') ||
    !residual.contains('.pipocket-lens-assets-old-B')) throw StateError('Counterexample changed');
 print(jsonEncode({'attempts':attempts,'resetDidNotRecoverLens':true,'residuals':residual}));
}
"""%product.as_uri(),encoding='utf8')
cmd=['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','--packages='+str(ROOT/'pipocket/app/.dart_tool/package_config.json'),str(probe),str(work)]
r=subprocess.run(cmd,capture_output=True,timeout=60)
(OUT/'DS2-RESET-PROOF.stdout').write_bytes(r.stdout)
(OUT/'DS2-RESET-PROOF.stderr').write_bytes(r.stderr)
(OUT/'DS2-RESET-PROOF.json').write_text(json.dumps({'command':cmd,'exit':r.returncode,'temp':str(work),'productFile':str(product),'productSha256':hashlib.sha256(product.read_bytes()).hexdigest(),'scope':'Real exact installer install/forceResetBundle methods; fresh owned synthetic directory; no device/App/real user data'},indent=2),encoding='utf8')
assert r.returncode==0,r.stderr.decode('utf8',errors='replace')
print(r.stdout.decode('utf8'))

from pathlib import Path
import hashlib,json
OUT=Path(__file__).resolve().parent
text=(OUT/'leader_settings_closeout_test.dart').read_text(encoding='utf8')
text=text.replace("import 'package:pipocket/settings_manager.dart';\n",'')
text=text.replace("  final validManifest = jsonEncode({'assetVersion': 13, 'piVersion': config['piVersion']});\n  var manifest = validManifest;", "  final manifest = jsonEncode({'assetVersion': 13, 'piVersion': config['piVersion']});")
start=text.index("    if (key == 'assets/engine/pi.tgz'")
end=text.index('    final value = switch (key)',start)
text=text[:start]+text[end:]
text=text[:text.index("  test('initial settings")].rstrip()+'\n}\n'
target=OUT/'leader_settings_closeout_red_test.dart';target.write_text(text,encoding='utf8',newline='')
(OUT/'RED-TEST-SOURCE.json').write_text(json.dumps({'path':target.name,'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'scope':'Two-test source reconstructed from this task recorded edits; later three first-save/initialization tests are green-only added coverage; no lock/byte assertions in the original two bodies changed'},indent=2),encoding='utf8')
print(json.dumps({'redTestSource':target.name,'sha256':hashlib.sha256(target.read_bytes()).hexdigest()}))

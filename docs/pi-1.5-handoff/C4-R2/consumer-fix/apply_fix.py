from pathlib import Path
import difflib,hashlib,json

OUT=Path(__file__).resolve().parent
meta=json.loads((OUT/'OWNERSHIP.json').read_text(encoding='utf8'))
source=Path(meta['app'])/'lib/ui/providers_page.dart'
raw=source.read_bytes()
assert hashlib.sha256(raw).hexdigest()==meta['baselineProviderSha256']=='c56ae7562b11758dd6d6b6d85d623801f074ffbb8bbacc298bb96a1ae36115c1'
before=raw.decode('utf8');eol='\r\n' if b'\r\n' in raw else '\n'
def lines(text):return text.replace('\n',eol)
after=before.replace(lines('    var obscure = true;\n\n    await showModalBottomSheet<void>('),lines('    var obscure = true;\n    ModalRoute<void>? sheetRoute;\n\n    await showModalBottomSheet<void>('),1)
after=after.replace('      builder: (ctx) => StatefulBuilder(builder: (ctx, setSt) {',lines('      builder: (ctx) {\n        sheetRoute = ModalRoute.of<void>(ctx);\n        return StatefulBuilder(builder: (ctx, setSt) {'),1)
after=after.replace(lines('      }),\n    );\n    keyCtrl.dispose();'),lines('        });\n      },\n    );\n    await sheetRoute?.completed;\n    keyCtrl.dispose();'),1)
assert after!=before and 'await sheetRoute?.completed;' in after
(OUT/'providers_page.before.dart').write_bytes(raw)
source.write_bytes(after.encode('utf8'))
(OUT/'providers_page.dart').write_bytes(source.read_bytes())
patch=''.join(difflib.unified_diff(before.splitlines(keepends=True),after.splitlines(keepends=True),fromfile='a/app/lib/ui/providers_page.dart',tofile='b/app/lib/ui/providers_page.dart'))
(OUT/'provider-form-lifecycle.patch').write_bytes(patch.encode('utf8'))
(OUT/'SOURCE-CHANGE.json').write_text(json.dumps({'classification':'FACT','productChanged':['app/lib/ui/providers_page.dart'],'baselineSha256':hashlib.sha256(raw).hexdigest(),'afterSha256':hashlib.sha256(source.read_bytes()).hexdigest(),'patchSha256':hashlib.sha256(patch.encode('utf8')).hexdigest(),'eolPreserved':True,'settingsManagerChanged':False,'assetsChanged':False,'versionChanged':False},indent=2)+'\n',encoding='utf8')
print((OUT/'provider-form-lifecycle.patch').resolve())

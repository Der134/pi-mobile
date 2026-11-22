from pathlib import Path
import difflib,hashlib,json
OUT=Path(__file__).resolve().parent
meta=json.loads((OUT/'OWNERSHIP.json').read_text())
path=Path(meta['app'])/'lib/chat_page.dart'
before=path.read_bytes()
assert hashlib.sha256(before).hexdigest()==meta['baselineChatSha256']
text=before.decode('utf8');start=text.index('  Future<void> _pickModel() async {');end=text.index('  /// 思考档位选择',start)
body=text[start:end]
replacements=[
 ('    final searchCtrl = TextEditingController();\r\n    try {','    final searchCtrl = TextEditingController();\r\n    ModalRoute<void>? sheetRoute;\r\n    try {'),
 ('        builder: (ctx) => StatefulBuilder(','        builder: (ctx) {\r\n          sheetRoute = ModalRoute.of<void>(ctx);\r\n          return StatefulBuilder('),
 ('          },\r\n        ),\r\n      );\r\n    } finally {','          },\r\n          );\r\n        },\r\n      );\r\n      await sheetRoute?.completed;\r\n    } finally {')]
for old,new in replacements:
 assert body.count(old)==1,old
 body=body.replace(old,new,1)
after=(text[:start]+body+text[end:]).encode('utf8')
path.write_bytes(after);(OUT/'chat_page.dart').write_bytes(after)
patch=''.join(difflib.unified_diff(before.decode('utf8').splitlines(keepends=True),after.decode('utf8').splitlines(keepends=True),fromfile='a/app/lib/chat_page.dart',tofile='b/app/lib/chat_page.dart'))
(OUT/'model-picker-lifecycle.patch').write_bytes(patch.encode('utf8'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
(OUT/'SOURCE-CHANGE.json').write_text(json.dumps({'classification':'FACT','productChangedFromProviderCandidate':['app/lib/chat_page.dart'],
 'aggregateProductChangedFromC3':['app/lib/ui/providers_page.dart','app/lib/chat_page.dart'],'beforeSha256':hashlib.sha256(before).hexdigest(),
 'afterSha256':sha(path),'patchSha256':sha(OUT/'model-picker-lifecycle.patch'),'settingsManagerChanged':False,'assetsChanged':False,'versionChanged':False},indent=2)+'\n',encoding='utf8')
print(sha(path))

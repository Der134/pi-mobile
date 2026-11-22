from pathlib import Path
import hashlib, json
work=Path(r"C:/Users/12648/AppData/Local/Temp/pipocket-schema-nine-fix-3krrxj6c/asset-install-vocabulary")
lead=Path(r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/schema-nine-fix")
out=lead/'asset-install'
asset=json.loads((lead/'asset-verification.json').read_text())
result=json.loads((out/'INSTALLED-VERIFICATION.json').read_text())
prefix='pi-apk/node_modules/@earendil-works/pi-schema/'
rows=[]
for relative,expected in asset['files'].items():
 if relative.startswith(prefix):
  p=work/'support'/relative
  actual=hashlib.sha256(p.read_bytes()).hexdigest()
  assert actual==expected,(relative,actual,expected)
  rows.append({'path':relative,'sha256':actual})
result['allSchemaPackageFilesVerified']=len(rows)
result['allSchemaPackageFiles']=rows
(out/'INSTALLED-VERIFICATION.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
for relative in ['dist/content.js','dist/policies.js','pipocket-patch.json']:
 p=work/'support'/prefix/relative
 target=out/'installed-files'/relative
 target.parent.mkdir(exist_ok=True,parents=True)
 target.write_bytes(p.read_bytes())
print(json.dumps({'allSchemaPackageFilesVerified':len(rows),'copiedInstalledCriticalFiles':3},indent=2))

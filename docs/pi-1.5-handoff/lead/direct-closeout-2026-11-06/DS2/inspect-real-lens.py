from pathlib import Path
import hashlib, io, json, tarfile, zipfile
out=Path(__file__).resolve().parent
project=out.parents[4]
overlay=project/'docs/pi-1.5-handoff/deepseek-dispatch-2026-11-05/C2-INCOMPLETE-OVERLAY.zip'
assert hashlib.sha256(overlay.read_bytes()).hexdigest()=='0b77e0e403257d46e31c5be4b9c99057e0b790a3616a2224524bfc598cfc5301'
with zipfile.ZipFile(overlay) as z:
    data=z.read('app/assets/engine/lens-assets.tgz')
assert hashlib.sha256(data).hexdigest()=='de3ce94678b18f97894de14c14681f32f2df848175ce8134c47344e46349a563'
with tarfile.open(fileobj=io.BytesIO(data)) as t:
    package_member=next(m for m in t if m.isfile() and m.name.endswith('npm/node_modules/pi-lens/package.json'))
    package=json.loads(t.extractfile(package_member).read())
    index_member=next(m for m in t.getmembers() if m.isfile() and m.name.endswith('npm/node_modules/pi-lens/dist/index.js'))
    index=t.extractfile(index_member).read()
text=index.decode('utf8')
contexts={}
for token in ['lspFilesConfirmed','blockingCount','advisoryCount','function machineStateDir()']:
    pos=text.find(token)
    contexts[token]={'present':pos>=0,'firstOffset':pos,'context':text[max(0,pos-100):pos+180] if pos>=0 else None}
archive=project/'docs/pi-1.5-handoff/C2-R5/device-lsp-events.jsonl'
found=[]
for line in archive.read_text(encoding='utf8').splitlines():
    if not line.strip():continue
    row=json.loads(line)
    e=(row.get('data') or {}).get('event') or {}
    if e.get('toolName')!='lens_diagnostics':continue
    content='\n'.join(c.get('text','') for c in e.get('content',[]) if isinstance(c,dict))
    found.append({'lspFilesConfirmed':(e.get('details') or {}).get('lspFilesConfirmed'),'has2322':'[typescript:2322]' in content,'has6133':'[typescript:6133]' in content,'diagnosticTextBytes':len(content.encode('utf8')),'contentSha256':hashlib.sha256(content.encode('utf8')).hexdigest()})
result={'scope':'Read-only exact shipped lens 4.4.8 package plus archived controlled Android output; NOT new device evidence','overlaySha256':hashlib.sha256(overlay.read_bytes()).hexdigest(),'assetSha256':hashlib.sha256(data).hexdigest(),'piLensVersion':package['version'],'indexSha256':hashlib.sha256(index).hexdigest(),'fieldsInFixedSource':contexts,'archivedOutputSha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'archivedLensDiagnostics':found}
assert package['version']=='4.4.8' and contexts['lspFilesConfirmed']['present'] and any(r['has2322'] and r['has6133'] and r['lspFilesConfirmed'] for r in found)
(out/'REAL-LENS-SHAPE.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'piLensVersion':package['version'],'fields':{k:v['present'] for k,v in contexts.items()},'archivedDiagnostics':len(found),'confirmedBothRules':any(r['has2322'] and r['has6133'] and r['lspFilesConfirmed'] for r in found)}))

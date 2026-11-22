import hashlib, json, tarfile, zipfile
from pathlib import Path
OUT=Path(__file__).resolve().parent
BASE=OUT.parent
items=[]
with tarfile.open(BASE/'C1-R4/archives/pi-official.tgz') as t:
    for m in t.getmembers():
        p=m.name.split('/',1)[-1]
        selected=(p.startswith('packages/ai/src/auth/oauth/') and p.endswith('.ts')) or (p.startswith('packages/mcp/src/oauth/') and p.endswith('.ts')) or (p.startswith('packages/coding-agent/') and '/mcp/' in p and p.endswith('.ts') and any(s in p for s in ['oauth','cli.ts'])) or p in ['packages/ai/src/cli.ts','packages/mcp/src/auth-provider.ts','packages/coding-agent/src/cli.ts','packages/coding-agent/src/cli/mcp-cli.ts','packages/coding-agent/src/extensions/mcp/cli.ts','packages/coding-agent/src/core/model-registry.ts','packages/coding-agent/src/core/settings-manager.ts']
        if m.isfile() and selected:
            data=t.extractfile(m).read(); dest=OUT/'oauth/sources'/p; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_bytes(data)
            items.append({'archive':'C1-R4/archives/pi-official.tgz','member':m.name,'path':dest.relative_to(OUT).as_posix(),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
with zipfile.ZipFile(BASE/'C3-R3/final-ui/candidate-source.zip') as z:
    for n in z.namelist():
        target=next((p for p in ['app/lib/settings_manager.dart','app/lib/providers.dart','app/lib/ui/providers_page.dart','app/lib/settings_page.dart','app/lib/model_picker.dart','app/lib/ui/mcp_page.dart','app/lib/mcp_manager.dart','app/lib/engine_service.dart'] if n==p or n.endswith('/'+p)),None)
        if target:
            data=z.read(n); dest=OUT/'consumers/sources'/target; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_bytes(data)
            items.append({'archive':'C3-R3/final-ui/candidate-source.zip','member':n,'path':dest.relative_to(OUT).as_posix(),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
(OUT/'CONSUMER-SOURCES.json').write_text(json.dumps(items,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(len(items))

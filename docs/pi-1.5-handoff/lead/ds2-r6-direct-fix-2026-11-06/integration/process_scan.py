import json, pathlib, tarfile
p=pathlib.Path('D:/PiAndroidTemp/workspaces/codex-integration-58e79cf5bd8447fa/source/app/assets/engine/npm.tgz')
out=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/integration/PROCESS-SCAN.json')
with tarfile.open(p) as tar:
    members=[i for i in tar if i.isfile() and 'pi-subagents' in i.name and i.name.endswith(('.js','.ts'))]
    hits=[]
    for m in members:
        lines=tar.extractfile(m).read().decode('utf-8','replace').splitlines()
        for n,line in enumerate(lines):
            if 'detached:' in line or 'detached =' in line or 'process.kill' in line:
                hits.append({'file':m.name,'line':n+1,'lines':lines[max(0,n-3):min(len(lines),n+5)]})
out.write_text(json.dumps({'source':str(p),'files':len(members),'hits':hits},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'files':len(members),'hits':len(hits),'details':str(out)}))

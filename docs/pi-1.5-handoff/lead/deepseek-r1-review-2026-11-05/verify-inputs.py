from pathlib import Path
import datetime,hashlib,json,subprocess,tempfile
out=Path(__file__).resolve().parent;project=out.parents[3]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
results=[]
for name in ['DS2-R1','DS3-R1']:
    root=project/'docs/pi-1.5-handoff/deepseek-workers'/name
    mf=root/'SHA256.json';data=json.loads(mf.read_text(encoding='utf-8-sig'));rows=data.get('files',data.get('rows'))
    names=[];errors=[]
    for repeat in range(2):
        for r in rows:
            rel=r['path'];p=root/rel;assert p.resolve().is_relative_to(root.resolve())
            if repeat==0:names.append(rel.replace('\\','/'))
            if not p.is_file() or sha(p)!=r['sha256'].lower() or p.stat().st_size!=r['bytes']:errors.append({'repeat':repeat,'path':rel})
    actual={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() and p!=mf}
    results.append({'name':name,'manifestSha256':sha(mf),'rows':len(rows),'treeWithoutManifest':len(actual),'duplicates':len(names)-len(set(names)),'errors':errors,'unlisted':sorted(actual-set(names)),'missingListed':sorted(set(names)-actual)})
work=Path(tempfile.mkdtemp(prefix='pipocket-r1-review-'))
(out/'TEMP.json').write_text(json.dumps({'root':str(work),'at':datetime.datetime.now().astimezone().isoformat(),'purpose':'R1 independent review, no devices, no old retained roots'},indent=2),encoding='utf8')
for label,path in [('root',project),('app',project/'pipocket')]:
    p=subprocess.run(['git','-C',str(path),'status','--porcelain=v1','-uno'],capture_output=True);assert p.returncode==0
    (out/(label+'-status-before.txt')).write_bytes(p.stdout)
(out/'INPUT-VERIFICATION.json').write_text(json.dumps({'checks':results},ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'inputs':[{'worker':r['name'],'rows':r['rows'],'mismatch':len(r['errors']),'unlisted':len(r['unlisted']),'missing':len(r['missingListed'])} for r in results],'newTemp':str(work)},ensure_ascii=False))

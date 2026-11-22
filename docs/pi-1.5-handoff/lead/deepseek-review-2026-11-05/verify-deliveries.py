from pathlib import Path
import argparse,datetime,hashlib,json,subprocess,tempfile

project=Path(__file__).resolve().parents[4]
out=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
parser=argparse.ArgumentParser();parser.add_argument('--final',action='store_true');args=parser.parse_args()
result={'at':datetime.datetime.now().astimezone().isoformat(),'checks':[]}
for name in ['DS1','DS2','DS3','DS4']:
    root=project/'docs/pi-1.5-handoff/deepseek-workers'/name
    mf=root/'SHA256.json';data=json.loads(mf.read_text(encoding='utf-8-sig'))
    rows=data.get('files',data.get('rows'));assert isinstance(rows,list)
    errors=[];names=[]
    for turn in range(2):
        for r in rows:
            rel=r['path'];p=root/rel
            if not p.resolve().is_relative_to(root.resolve()):raise RuntimeError('unsafe manifest path '+rel)
            if turn==0:names.append(rel.replace('\\','/'))
            if not p.is_file():errors.append({'turn':turn,'path':rel,'error':'missing'});continue
            if sha(p)!=r['sha256'].lower() or p.stat().st_size!=r['bytes']:errors.append({'turn':turn,'path':rel,'error':'mismatch'})
    actual=sorted(p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() and p!=mf)
    missing=sorted(set(actual)-set(names));extra=sorted(set(names)-set(actual))
    result['checks'].append({'worker':name,'manifestSha256':sha(mf),'rows':len(rows),'actualMembersExcludingManifest':len(actual),'duplicateManifestPaths':len(names)-len(set(names)),'twoReads':True,'errors':errors,'unlisted':missing,'missingListed':extra})
work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf8'))['root']) if args.final else Path(tempfile.mkdtemp(prefix='pipocket-ds-review-'))
if not args.final:(out/'TEMP.json').write_text(json.dumps({'root':str(work),'purpose':'root read-only acceptance and bounded reproduction; no devices'},indent=2),encoding='utf8')
for name,path in [('root',project),('app',project/'pipocket')]:
    p=subprocess.run(['git','-C',str(path),'status','--porcelain=v1','-uno'],capture_output=True)
    (out/(name+('-status-after.txt' if args.final else '-status-before.txt'))).write_bytes(p.stdout);assert p.returncode==0
(out/('DELIVERY-VERIFICATION-final.json' if args.final else 'DELIVERY-VERIFICATION.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'workers':[{'name':r['worker'],'rows':r['rows'],'errors':len(r['errors']),'unlisted':len(r['unlisted']),'missing':len(r['missingListed']),'duplicate':r['duplicateManifestPaths']} for r in result['checks']],'temp':str(work)},ensure_ascii=False))

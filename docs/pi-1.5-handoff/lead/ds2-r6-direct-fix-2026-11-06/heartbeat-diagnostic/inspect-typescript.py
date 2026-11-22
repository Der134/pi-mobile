import hashlib,io,json,os,pathlib,tarfile,uuid
out=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/heartbeat-diagnostic')
asset=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R6/artifacts/lens-assets.tgz')
assert os.environ['TEMP'].lower()==r'd:\piandroidtemp\temp'
root=pathlib.Path(os.environ['PI_ANDROID_WORKSPACE_ROOT'])/('lens-source-review-'+uuid.uuid4().hex[:16]);root.mkdir()
digest=hashlib.sha256(asset.read_bytes()).hexdigest()
assert digest=='6e8572ae5f5bcd0bba8027850065b17dc374e0b175b5c4d17ed064d61125d9b7'
with tarfile.open(asset,'r:gz') as t:
    name='package/npm/node_modules/pi-lens/dist/index.js';b=t.extractfile(name).read()
(root/'lens-index.js').write_bytes(b)
lines=b.decode('utf8').splitlines()
keys=['typescript-language-server','tsc --version','TSSERVER_PATH','probeToolSync','probeToolAsync','function getToolPath(','async function getToolPath(','function commandExists','function isCommandAvailable','PIPOCKET_LENS_TOOLS_DIR']
hits=[]
for k in keys:
    found=[{'line':i+1,'text':line[:300]} for i,line in enumerate(lines) if k in line]
    hits.append({'key':k,'count':len(found),'hits':found[:50]})
result={'root':str(root),'assetSha256':digest,'member':name,'memberSha256':hashlib.sha256(b).hexdigest(),'hits':hits}
(out/'TYPESCRIPT-SOURCE-INDEX.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'root':str(root),'memberSha256':result['memberSha256'],'counts':{h['key']:h['count'] for h in hits}}))

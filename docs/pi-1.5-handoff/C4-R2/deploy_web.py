import hashlib,json,struct,subprocess,time
from pathlib import Path
out=Path(__file__).resolve().parent
dest=out/'web-device';dest.mkdir(exist_ok=True)
adb=['D:/Android/sdk/platform-tools/adb.exe','-s','02888C1205441540'];pkg='com.pipocket.pipoc.debug'
def run(label,args):
    p=subprocess.run([*adb,*args],capture_output=True,timeout=180)
    (dest/(label+'.stdout')).write_bytes(p.stdout);(dest/(label+'.stderr')).write_bytes(p.stderr)
    with (dest/'commands.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps({'at':time.time(),'argv':[*adb,*args],'exit':p.returncode,'name':label})+'\n')
    assert p.returncode==0,(label,p.stdout,p.stderr)
    return p.stdout
focus=run('deploy-focus',['shell','dumpsys','window']).decode()
assert pkg+'/' in next(s for s in focus.splitlines() if 'mCurrentFocus=' in s)
png=run('deploy-dimensions',['exec-out','screencap','-p']);assert struct.unpack('>II',png[16:24]) in [(2136,3200),(3200,2136)]
models=json.loads(run('deploy-model-marker',['exec-out','run-as',pkg,'cat','files/pihome/models.json']))
assert models['probeC4R2Sentinel']['marker']=='C4-R2-BASEURL-731' and 'baseUrl' not in models['providers']['openai']
archive=out/'web-prep/closure/probe-C4-web-runtime.tar'
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='779d114201662826a4ec8f3ccd9383a9e287eeb2f847cf0fca5cacfce8f178b0'
remote='/data/local/tmp/probe-C4-R2-web-runtime.tar'
run('web-push',['push',str(archive),remote]);run('web-unpack',['shell','run-as',pkg,'tar','-xf',remote,'-C','files']);run('web-stage-remove',['shell','rm','-f',remote])
payload=json.loads((out/'web-prep/closure/PAYLOAD-SHA256.json').read_text(encoding='utf8'))
manifest=dest/'device-sha256sums.txt'
assert all(n.startswith('pihome/npm/node_modules/') and '..' not in n.split('/') and '\n' not in n for n in payload)
manifest.write_text(''.join(v['sha256']+'  files/'+n+'\n' for n,v in payload.items()),encoding='utf8')
for source,target,label in [(manifest,'files/probe-C4-R2-web.sha256','web-manifest'),(out/'web-prep/web-search.json','files/pihome/web-search.json','web-config')]:
    stage='/data/local/tmp/probe-C4-R2-'+source.name
    run(label+'-push',['push',str(source),stage]);run(label+'-copy',['shell','run-as',pkg,'cp',stage,target]);run(label+'-remove',['shell','rm','-f',stage])
    actual=run(label+'-read',['exec-out','run-as',pkg,'cat',target]);assert actual==source.read_bytes()
run('web-full-sha-check',['shell','run-as',pkg,'sha256sum','-c','files/probe-C4-R2-web.sha256'])
before=run('reverse-before',['reverse','--list']).decode();assert 'tcp:18745' not in before
run('reverse-add',['reverse','tcp:18745','tcp:18745'])
after=run('reverse-after',['reverse','--list']).decode();assert 'tcp:18745 tcp:18745' in after
(dest/'DEPLOYED.json').write_text(json.dumps({'classification':'FACT','archiveSha256':hashlib.sha256(archive.read_bytes()).hexdigest(),
    'verifiedFiles':len(payload),'manifestSha256':hashlib.sha256(manifest.read_bytes()).hexdigest(),'reverseBefore':before,'reverseAfter':after,
    'scope':'fresh owned debug fixture files only; App configuration changes through SettingsManager UI next'},indent=2),encoding='utf8')
print('DEPLOYED AND VERIFIED',len(payload),'locked runtime files; owned reverse added')

import argparse, hashlib, json, subprocess, time
from pathlib import Path

out=Path(__file__).resolve().parent
dest=out/'tablet'
adb=['D:/Android/sdk/platform-tools/adb.exe','-s','02888C1205441540']
pkg='com.pipocket.pipoc.debug'
parser=argparse.ArgumentParser();parser.add_argument('--tag',default='runtime');args=parser.parse_args()
assert args.tag.replace('-','').isalnum()
tag=args.tag
def run(label,args):
    label=tag+'-'+label
    result=subprocess.run([*adb,*args],capture_output=True,timeout=60)
    (dest/(label+'.stdout')).write_bytes(result.stdout)
    (dest/(label+'.stderr')).write_bytes(result.stderr)
    with (dest/'commands.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps({'at':time.time(),'name':label,'argv':[*adb,*args],'exit':result.returncode})+'\n')
    assert result.returncode==0,(label,result.stderr)
    return result.stdout
listing=run('runtime-log-list',['shell','run-as',pkg,'ls','files/logs']).decode().splitlines()
for name in listing:
    assert name.startswith('engine-') and (name.endswith('.log') or name.endswith('.log.1')) and '/' not in name
    raw=run('runtime-'+name,['exec-out','run-as',pkg,'cat','files/logs/'+name])
    (dest/('engine-'+args.tag+'.log'+('' if name.endswith('.log') else '.1'))).write_bytes(raw)
rows={}
payload=json.loads((out/'package-prep/PAYLOAD-SHA256.json').read_text(encoding='utf8'))
for name,expected in payload.items():
    if not name.startswith('pihome/npm/node_modules/'):continue
    raw=run('runtime-sha-'+str(len(rows)),['shell','run-as',pkg,'sha256sum','files/'+name]).decode().split()[0]
    rows[name]={'actualSha256':raw,'expectedSha256':expected['sha256'],'equal':raw==expected['sha256']}
assert len(rows)==34 and all(x['equal'] for x in rows.values())
aliases=run('runtime-cwd-alias',['shell','run-as',pkg,'stat','-c','%d:%i,%n','/data/data/'+pkg+'/files','/data/user/0/'+pkg+'/files']).decode()
(dest/('RUNTIME-BINDING-'+args.tag+'.json')).write_text(json.dumps({'classification':'FACT','files':rows,'cwdStat':aliases,'logFiles':listing},indent=2),encoding='utf8')
print('BOUND',len(rows),'runtime files; logs',listing)

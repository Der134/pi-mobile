from pathlib import Path
import hashlib,json,os,subprocess,tarfile

out=Path(__file__).resolve().parent
work=Path(json.loads((out/'work-root.json').read_text(encoding='utf8'))['root'])
pkg=work/'official/pi-f9a26365568127461c47a07a37dcb42c140a3ac5/packages/schema'
engine=work/'engine-final/pi-apk'
node='D:/Programs/nodejs/node.exe'
env={k:v for k,v in os.environ.items() if not any(s in k.upper() for s in ['API_KEY','TOKEN','SECRET','CREDENTIAL'])}
env.update(PI_CODING_AGENT_DIR=str(work/'isolated-agent-home'),PI_SKIP_VERSION_CHECK='1',PI_TELEMETRY_DISABLED='1')
(work/'isolated-agent-home').mkdir(exist_ok=True)
commands=[]
def run(name,args,cwd=work):
    r=subprocess.run(args,cwd=cwd,env=env,capture_output=True,timeout=120)
    (out/(name+'.stdout')).write_bytes(r.stdout);(out/(name+'.stderr')).write_bytes(r.stderr)
    commands.append({'name':name,'args':args,'cwd':str(cwd),'exit':r.returncode})
    (out/'runtime-commands.json').write_text(json.dumps(commands,indent=2),encoding='utf8')
    print(name,r.returncode,r.stdout.decode('utf8',errors='replace')[-250:],flush=True)
    assert r.returncode==0,name
check=work/'patch-check-bytes'
check.mkdir()
project=out.parents[3]
with tarfile.open(project/'docs/pi-1.5-handoff/C1-R4/archives/pi-official.tgz') as archive:
    for member in archive:
        name=member.name.split('/',1)[-1]
        if member.isfile() and name.startswith('packages/schema/'):
            p=check/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(archive.extractfile(member).read())
run('source-patch-byte-check',['git','-c','core.autocrlf=false','apply','--check',str(out/'schema-nine.patch')],check)
run('source-patch-byte-apply',['git','-c','core.autocrlf=false','apply',str(out/'schema-nine.patch')],check)
changes=json.loads((out/'source-changes.json').read_text(encoding='utf8'))
for change in changes:
    p=check/change['path']
    assert hashlib.sha256(p.read_bytes()).hexdigest()==change['after'],change['path']
run('runtime-conformance',[node,'--disallow-code-generation-from-strings',str(out/'run-suite.mjs'),str(pkg),str(out/'runtime-suite.json'),str(engine/'node_modules/@earendil-works/pi-schema/dist')])
run('runtime-agent',[node,'--disallow-code-generation-from-strings',str(out/'runtime-check.mjs'),str(engine),str(out/'runtime-result.json')])
run('engine-version',[node,str(engine/'dist/cli.js'),'--version'])
assert (out/'engine-version.stdout').read_text(encoding='utf8').strip()=='1.5.0'
print('all runtime and patch checks passed',flush=True)

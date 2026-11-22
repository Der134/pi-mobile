import hashlib,json,os,pathlib,subprocess
out=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/integration')
work=pathlib.Path(json.loads((out/'WORK-ROOT.json').read_text())['root'])
target=work/'test-patch-check'; target.mkdir(exist_ok=True)
patch=out/'owned-sessions-test.patch'
result=[]
for command in (['git','-c','core.autocrlf=false','apply','--check',str(patch)],['git','-c','core.autocrlf=false','apply',str(patch)]):
    p=subprocess.run(command,cwd=target,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace')
    result.append({'args':command,'exit':p.returncode,'stdout':p.stdout})
    if p.returncode: raise ValueError(p.stdout)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
actual=target/'app/test/runtime/owned_sessions_security_test.dart'
assert sha(actual)==sha(out/'owned_sessions_security_test.dart')
(out/'TEST-PATCH-CHECK.json').write_text(json.dumps({'commands':result,'sha256':sha(actual)},indent=2),encoding='utf-8')
print(json.dumps({'exit':0,'sha256':sha(actual)}))

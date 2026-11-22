from pathlib import Path
import hashlib,json,shutil,subprocess
out=Path(__file__).parent
controller=Path(json.loads((out/'WORKSPACE.json').read_text())['root'])
if (controller/'owner.txt').read_text(encoding='utf8')!=str(out):raise ValueError('Owner mismatch')
base=controller/'fix';base.mkdir()
(base/'tests').mkdir()
original=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R3b/tests/faux-metadata-check.mjs')
shutil.copyfile(original,base/'tests/faux-metadata-check.mjs')
entry='F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/Use-ProjectTemp.cmd'
records=[];(out/'fix-logs').mkdir(exist_ok=True)
def run(name,args,expected=0):
    r=subprocess.run(['cmd.exe','/d','/c',entry,*map(str,args)],cwd=base,capture_output=True,text=True,encoding='utf8')
    (out/'fix-logs'/(name+'.stdout.txt')).write_text(r.stdout,encoding='utf8')
    (out/'fix-logs'/(name+'.stderr.txt')).write_text(r.stderr,encoding='utf8')
    records.append({'name':name,'argv':list(map(str,args)),'cwd':str(base),'exit':r.returncode,'expected':expected})
    if r.returncode!=expected:raise ValueError(name+': '+r.stderr)
    return r
patch=out/'leader-tests-exception.patch'
run('patch-check',['git','-c','core.autocrlf=false','apply','--check',patch]);run('patch-apply',['git','-c','core.autocrlf=false','apply',patch])
candidate=base/'tests/faux-metadata-check.mjs'
correction=json.loads((out/'CORRECTION.json').read_text())
if hashlib.sha256(candidate.read_bytes()).hexdigest()!=correction['candidateSha256']:raise ValueError('Patched afterimage mismatch')
run('syntax',['node','--check',candidate])
r=run('helper-contract',['node',out/'check-negative-helper.cjs',original,candidate]);helper=json.loads(r.stdout)
r=run('unexpected-exception-exit',['node',out/'check-negative-helper.cjs',original,candidate,'--throw'],1)
if 'INJECTED_VERIFIER_EXCEPTION' not in r.stderr:raise ValueError('Wrong nonzero cause')
(base/'work/fixtures').mkdir(parents=True)
fixture=controller/'replay/work/fixtures/faux-server-r2.mjs'
shutil.copyfile(fixture,base/'work/fixtures/faux-server-r2.mjs')
r=run('actual-http-metadata',['node',candidate,base/'evidence'])
http=json.loads(r.stdout)
if http['allPassed'] is not True or http['summary']['checks']!=46:raise ValueError('Changed metadata contract')
(out/'FIX-HTTP-RESULT.json').write_text(json.dumps(http,indent=2)+'\n',encoding='utf8')
result={'commands':records,'afterImageMatches':True,'helper':helper,
 'uncaughtExceptionActualExit':1,'uncaughtExceptionExactMarker':'INJECTED_VERIFIER_EXCEPTION',
 'actualHttpMetadataChecks':http['summary'],'fixtureSha256':hashlib.sha256(fixture.read_bytes()).hexdigest(),
 'scope':'Only negative helper changed; exact helper controlled faults + actual local HTTP metadata; original full eight-gate run is separate and unchanged'}
(out/'FIX-CHECKS.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
print(json.dumps({'afterImageMatches':True,'helperCases':len(helper['rows']),'unexpectedExceptionExit':1,'actualHttpMetadataChecks':http['summary']}))

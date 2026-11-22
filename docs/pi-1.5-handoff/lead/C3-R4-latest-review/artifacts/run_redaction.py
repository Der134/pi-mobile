from pathlib import Path
import hashlib,json,shutil,subprocess,tempfile,zipfile

OUT=Path(__file__).resolve().parent
C3=OUT.parents[2]/'C3-R4'
work=Path(tempfile.mkdtemp(prefix='pipocket-c3-artifact-review-'))
(OUT/'temporary-root.json').write_text(json.dumps({'root':str(work)},indent=2),encoding='utf8')
sha=lambda b:hashlib.sha256(b).hexdigest()
with zipfile.ZipFile(C3/'final-v2/candidate-source.zip') as archive:
    for name in ['engine_service.dart','engine_log.dart']:
        p=work/'app/lib'/name;p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(archive.read('app/lib/'+name))
    log=archive.read('app/lib/engine_log.dart')
(work/'engine_log.dart').write_bytes(log)
shutil.copyfile(OUT/'redaction_probe.dart',work/'redaction_probe.dart')
commands=[]
def run(name,args,cwd=work):
    r=subprocess.run(args,cwd=cwd,capture_output=True,timeout=120)
    (OUT/(name+'.stdout')).write_bytes(r.stdout);(OUT/(name+'.stderr')).write_bytes(r.stderr)
    commands.append({'name':name,'argv':list(map(str,args)),'cwd':str(cwd),'exit':r.returncode})
    (OUT/'redaction-commands.json').write_text(json.dumps(commands,indent=2),encoding='utf8')
    print(name,r.returncode,r.stdout.decode('utf8',errors='replace')[-200:],flush=True)
    if r.returncode:raise RuntimeError(name)
run('safe-patch',['python','-X','utf8',str(C3/'trace-life-safe/apply_trace_safe.py'),str(work)])
frozen=json.loads((C3/'trace-life-safe/frozen.json').read_text(encoding='utf8'))
assert sha((work/'app/lib/engine_service.dart').read_bytes())==frozen['engine_sha256']
run('redaction',['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','--enable-asserts',str(work/'redaction_probe.dart'),str(OUT/'REDACTION-CHECK.json')])
meta={'classification':'FACT','frozenEngineLogSha256':sha(log),'safePatchedEngineSha256':frozen['engine_sha256'],'safePatchSha256':frozen['trace_patch_sha256'],'onlySyntheticCredentialInputs':True,'noDeviceCommands':True}
(OUT/'REDACTION-BINDING.json').write_text(json.dumps(meta,indent=2),encoding='utf8')

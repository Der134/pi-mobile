from pathlib import Path
import hashlib,json,shutil,subprocess

out=Path(__file__).resolve().parent
root=out.parents[4]
base=Path(r'C:/Users/12648/AppData/Local/Temp/pipocket-c3-large-lead-nlv58upu')
work=base/'structured-render'
baseline=work/'baseline'
variant=work/'variant'
folder=baseline/'app/lib'
folder.mkdir(parents=True)
original=base/'repo/app/lib'
for name in ['engine_log.dart','engine_service.dart']:
    data=(original/name).read_bytes()
    if name=='engine_service.dart':data=data.replace(b'\r\n',b'\n')
    (folder/name).write_bytes(data)
patch=(root/'docs/pi-1.5-handoff/C3-R4/trace-structured/trace-structured.patch').resolve()
r=subprocess.run(['git','-c','core.autocrlf=false','apply',str(patch)],cwd=baseline,capture_output=True)
assert r.returncode==0,r.stderr
assert hashlib.sha256((folder/'engine_service.dart').read_bytes()).hexdigest()=='8fec6601b7084a963e8c66726eaf7ec82d7dbe38a2cf81a5845811ac32411b1e'
shutil.copytree(baseline,variant)
(out/'variant-inputs.json').write_text(json.dumps({'baseline':str(baseline),'variant':str(variant),'files':{name:hashlib.sha256((folder/name).read_bytes()).hexdigest() for name in ['engine_log.dart','engine_service.dart']}},indent=2),encoding='utf8')
print('prepared frozen structured diagnostic source variant')

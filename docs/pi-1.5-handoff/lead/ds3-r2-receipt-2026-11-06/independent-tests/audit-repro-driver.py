import hashlib,json,os,pathlib,runpy,sys
root=pathlib.Path(__file__).resolve().parent
parent=root/'repro-checks'
parent.mkdir(exist_ok=True)
sentinel=parent/'sentinel.bin'
sentinel.write_bytes(b'REPRO-OWNED-PARENT-SENTINEL\x00unchanged\xff')
before=hashlib.sha256(sentinel.read_bytes()).hexdigest()
old='d:/piandroidtemp/workspaces/ds3-r2-20261106-1055'
fs_events=[]
blocked=[]
def hook(event,args):
    if event not in ('open','os.listdir','os.scandir','os.mkdir','os.remove','os.rmdir','os.rename','shutil.rmtree'):
        return
    paths=[]
    for a in args[:2]:
        if isinstance(a,(str,bytes,os.PathLike)):
            v=os.fsdecode(a).replace(chr(92),'/')
            paths.append(v)
            if old in v.casefold():
                blocked.append({'event':event,'path':v})
                raise RuntimeError('OLD_ROOT_ACCESS_BLOCKED')
    if paths:
        fs_events.append({'event':event,'paths':paths})
sys.addaudithook(hook)
argv=[str(root/'tests/repro_r2.py'),'--tree',str(root/'work'),'--kind','r2','--out',str(parent/'reds-after-r2.json')]
sys.argv=argv
code=0
try:
    runpy.run_path(argv[0],run_name='__main__')
except SystemExit as exc:
    code=int(exc.code or 0)
after=hashlib.sha256(sentinel.read_bytes()).hexdigest()
report={'argv':argv,'exit':code,'oldRootLiteralAbsent':old not in pathlib.Path(argv[0]).read_text(encoding='utf-8').replace(chr(92),'/').casefold(),'oldRootFilesystemAttempts':blocked,'sentinelBeforeSha256':before,'sentinelAfterSha256':after,'sentinelUnchanged':before==after,'temporaryChildrenRemaining':[str(p) for p in parent.glob('same-phase-*')],'filesystemEvents':fs_events}
(root/'audit-repro-check.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='filesystemEvents'}))
sys.exit(code)

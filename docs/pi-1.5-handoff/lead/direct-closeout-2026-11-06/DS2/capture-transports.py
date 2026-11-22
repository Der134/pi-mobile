from pathlib import Path
import hashlib,json,os,runpy,sys,tempfile
out=Path(__file__).resolve().parent
work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf8'))['root'])
candidate=work/'candidate'
os.environ['TEMP']=os.environ['TMP']=str(work/'test-temp');tempfile.tempdir=str(work/'test-temp')
sys.dont_write_bytecode=True
sys.path.insert(0,str(candidate/'tests/support'));sys.path.insert(0,str(candidate/'ds6'))
import app_e2e as E
traces=out/'transport-traces';traces.mkdir(exist_ok=True)
original_close=E.Sim.close
saved=[]
def archive_then_close(sim):
    log=Path(sim.log)
    if log.is_file():
        target=traces/(sim.name+'.jsonl');target.write_bytes(log.read_bytes())
        saved.append({'scenario':sim.name,'path':target.relative_to(out).as_posix(),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'scope':'fake adb subprocess I/O; virtual device only'})
    return original_close(sim)
E.Sim.close=archive_then_close
sys.argv=[str(out/'probe-scripts.py'),'green']
runpy.run_path(str(out/'probe-scripts.py'),run_name='__main__')
sys.argv=[str(out/'probe-fresh-verifier.py')]
runpy.run_path(str(out/'probe-fresh-verifier.py'),run_name='__main__')
(out/'TRANSPORT-TRACES.json').write_text(json.dumps({'classification':'FACT','scope':'Only wraps test-only Sim.close to archive fake logs before its ordinary cleanup; no implementation/expected/transport command changed','traces':saved},indent=2),encoding='utf8')
print(json.dumps({'tracesArchived':len(saved),'realDeviceCalls':0}))

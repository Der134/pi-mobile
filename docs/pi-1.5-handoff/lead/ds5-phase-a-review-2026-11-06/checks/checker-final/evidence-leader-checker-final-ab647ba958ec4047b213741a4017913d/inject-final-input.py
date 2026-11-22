from pathlib import Path
import importlib.util,json,sys,datetime
checker,target,action,call,event=sys.argv[1:6];del sys.argv[1:6]
target=Path(target).resolve();call=int(call);sys.path.insert(0,str(Path(checker).parent))
spec=importlib.util.spec_from_file_location("checker",checker);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
real=m.sha_file;hits=0
def sha_file(p,*args,**kwargs):
    global hits
    if Path(p).resolve()==target:
        hits+=1
        if hits==call:
            initial=real(target);size=target.stat().st_size
            if action=="rewrite":
                with target.open("r+b") as f:
                    b=f.read(1);f.seek(0);f.write(bytes([b[0]^1]))
            elif action=="disappear":target.unlink()
            else:raise ValueError(action)
            record={"injectedFault":True,"target":str(target),"action":action,"shaFileCallForTarget":hits,
                    "injectionPoint":"immediately before finalInputRecheck sha_file read", "initialSha256":initial,"initialBytes":size,
                    "afterSha256":real(target) if target.exists() else None,"existsAfter":target.exists(),
                    "observedAt":datetime.datetime.now(datetime.timezone.utc).isoformat()}
            Path(event).write_text(json.dumps(record,indent=2),encoding="utf-8")
    return real(p,*args,**kwargs)
m.sha_file=sha_file
raise SystemExit(m.main())

import importlib.util,json,sys
from pathlib import Path
target=Path(sys.argv.pop(1)); sys.path.insert(0,str(target.parent))
spec=importlib.util.spec_from_file_location("checker",target); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
real=mod.run_op
def run(*args,**kw):
    rec=real(*args,**kw)
    if args[0].startswith("final-apk-badging-"):
        before=rec["exit"]; rec["exit"]=7
        Path(sys.argv[sys.argv.index("--out")+1]+".injected.json").write_text(json.dumps({"injectedFault":True,"realExit":before,"injectedExit":7,"stdoutLog":rec["stdoutLog"]}),encoding="utf-8")
    return rec
mod.run_op=run
raise SystemExit(mod.main())

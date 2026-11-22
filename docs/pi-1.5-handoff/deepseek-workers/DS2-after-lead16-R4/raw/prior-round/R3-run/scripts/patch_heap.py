import hashlib, json
from pathlib import Path
WS=Path(r'D:\PiAndroidTemp\workspaces\DS2-20261106-113612-r37jd')
SRC=WS/'work'/'source'; EV=WS/'evidence'
def sha(b): return hashlib.sha256(b).hexdigest()
es = SRC/'app'/'lib'/'engine_service.dart'
est = es.read_text(encoding='utf-8')
helper = (WS/'work'/'ins-heap.dart').read_text(encoding='utf-8')
anchor = '  static final EngineService instance = EngineService();'
assert est.count(anchor)==1, 'instance anchor %d' % est.count(anchor)
est2 = est.replace(anchor, anchor + chr(10) + chr(10) + helper.rstrip() + chr(10))
rpc = "'BASH_ENV': bashEnv,"
assert est2.count(rpc)==1, 'rpc anchor'
est2 = est2.replace(rpc, rpc + "\n          if (engineNodeHeapOption() != null) 'NODE_OPTIONS': engineNodeHeapOption()!,")
cli = "'PI_CODING_AGENT_DIR': home,"
res={'cliAnchors': est2.count(cli)}
if est2.count(cli)==1:
    est2 = est2.replace(cli, cli + "\n        if (engineNodeHeapOption() != null) 'NODE_OPTIONS': engineNodeHeapOption()!,")
    res['cliInjected']=True
else:
    res['cliInjected']=False
es.write_bytes(est2.encode())
res.update({'beforeSha256':sha(est.encode()),'afterSha256':sha(est2.encode()),'addedBytes':len(est2.encode())-len(est.encode())})
(EV/'engine-heap-patch.json').write_text(json.dumps(res,indent=2),encoding='utf-8')
print(json.dumps(res, indent=1))
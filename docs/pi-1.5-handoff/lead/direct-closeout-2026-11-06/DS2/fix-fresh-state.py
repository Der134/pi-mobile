from pathlib import Path
import json
out=Path(__file__).resolve().parent
work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf8'))['root'])
for name in ['matrix-faux.ts','fresh-faux.ts']:
    p=work/'candidate/ds6/fixture'/name
    b=p.read_bytes();eol=b'\r\n' if b'\r\n' in b else b'\n'
    a=b"import crypto from 'node:crypto';"
    c=a+eol+b"import os from 'node:os';"+eol+b"import path from 'node:path';"
    assert b.count(a)==1;b=b.replace(a,c)
    a=b"process.env.PI_LENS_HOME ?? null"
    # Matches fixed pi-lens 4.4.8 machineStateDir() exactly. This is an observation
    # of the effective state root, not an environment/configuration write.
    c=b"process.env.PI_LENS_HOME?.trim() ? path.resolve(process.env.PI_LENS_HOME.trim()) : path.join(os.homedir(), '.pi-lens')"
    assert b.count(a)==1;b=b.replace(a,c)
    p.write_bytes(b)
p=work/'candidate/ds6/ds6_events.py'
b=p.read_bytes();eol=b'\r\n' if b'\r\n' in b else b'\n'
a='''    checks["sameProject"] = (
        len({r.get("workspace") for r in runs}) == 1
        and len({r.get("piLensHome") for r in runs}) == 1
    )'''.replace('\n',eol.decode()).encode()
c='''    checks["sameProject"] = (
        all(isinstance(r.get(key), str) and r[key].strip() for r in runs for key in ("workspace", "piLensHome"))
        and len({r.get("workspace") for r in runs}) == 1
        and len({r.get("piLensHome") for r in runs}) == 1
    )'''.replace('\n',eol.decode()).encode()
assert b.count(a)==1;p.write_bytes(b.replace(a,c))
print('Effective fresh state path observed; missing path cannot satisfy sameProject')

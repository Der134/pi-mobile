import pathlib
r=pathlib.Path(__file__).parent;p=r/'shim.mjs';s=p.read_text();s=s.replace('try{await t.f()}catch(e){error=e.stack}', 'try{for(const h of beforeHooks)await h();await t.f()}catch(e){error=e.stack}finally{for(const h of afterHooks)await h()}');s+='\nconst beforeHooks=[],afterHooks=[];export const beforeEach=f=>beforeHooks.push(f),afterEach=f=>afterHooks.push(f);\n';p.write_text(s)

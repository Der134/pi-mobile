import contextlib
import difflib
import hashlib
import importlib.util
import io
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

out=Path(__file__).parent
source=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16-R2/build/run-safe-build.py')
before=source.read_text(encoding='utf-8')
needle='        esbuild / "package.json",'
if before.count(needle)!=1: raise ValueError('Preflight list changed')
names=['github-copilot','kimi-coding','meta','openai-chatgpt','openai-codex','openrouter','radius','xai']
add=''.join('        apk / "node_modules/@earendil-works/pi-ai/dist/auth/oauth/'+name+'.js",\n' for name in names)
after=before.replace(needle,add+needle)
after=after.replace('This wrapper checks every required input exists (and records hashes) BEFORE\ninvoking it, so a missing companion/input can never leave the engine tree with\nits bundle deleted.',
 'This wrapper checks the explicitly listed direct inputs, including every\nOAuth lazy entry, before invoking the build. It does not prove the transitive\nimport closure or provide transactional rollback after the build starts.')
after=after.replace('run-safe-build.py <pi-apk-dir>', 'run-safe-build-corrected.py <pi-apk-dir>')
candidate=out/'run-safe-build-corrected.py'
candidate.write_text(after,encoding='utf-8')
(out/'DS4-preflight-inputs.patch').write_text(''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='a/build/run-safe-build.py',tofile='b/build/run-safe-build.py')),encoding='utf-8')
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
old=load(source,'old_preflight')
new=load(candidate,'new_preflight')
def run(module,missingName):
    calls=[]; writes={}; stdout=io.StringIO(); stderr=io.StringIO()
    def exists(path): return path.name != missingName
    def write(path,value,*args,**kwargs): writes[str(path)]=value; return len(value)
    with mock.patch.object(Path,'is_file',exists), mock.patch.object(Path,'read_bytes',return_value=b'controlled direct input'), mock.patch.object(Path,'write_text',write), mock.patch.object(module.subprocess,'run',side_effect=lambda *a,**k: calls.append(a) or SimpleNamespace(returncode=0)), mock.patch.object(sys,'argv',[str(module.__file__),'D:/CONTROLLED/pi-apk','D:/CONTROLLED/esbuild']),contextlib.redirect_stdout(stdout),contextlib.redirect_stderr(stderr):
        code=module.main()
    return {'exit':code,'buildCalls':len(calls),'recordedInputs':len(json.loads(next(iter(writes.values())))['inputs']),'stdout':stdout.getvalue(),'stderr':stderr.getvalue()}
rows=[]
for name in names:
    red=run(old,name+'.js'); green=run(new,name+'.js')
    if (red['exit'],red['buildCalls'],green['exit'],green['buildCalls'])!=(0,1,1,0): raise ValueError('Missing input not blocked: '+name)
    rows.append({'missing':name+'.js','old':red,'corrected':green})
positive=run(new,'NO_SUCH_MISSING_NAME')
if (positive['exit'],positive['buildCalls'],positive['recordedInputs'])!=(0,1,20): raise ValueError('Positive preflight check failed')
(out/'DS4-PREFLIGHT-CHECK.json').write_text(json.dumps({'source':str(source),'sourceSha256':hashlib.sha256(source.read_bytes()).hexdigest(),
 'candidateSha256':hashlib.sha256(candidate.read_bytes()).hexdigest(),'negativeCases':rows,'positive':positive,
 'scope':'Actual wrapper main functions under controlled filesystem responses and intercepted build spawn. No official build or deletion executed.'},indent=2)+'\n',encoding='utf-8')
print('Eight missing-direct-input counterexamples blocked; 20-input positive spawn contract retained. No build executed.')

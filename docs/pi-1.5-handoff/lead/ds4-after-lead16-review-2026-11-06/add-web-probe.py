from pathlib import Path
import hashlib
import json

out=Path(__file__).resolve().parent
project=out.parents[3]
work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf-8'))['root'])
source=project/'docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16/checks/P7_run_web_access.py'
text=source.read_text(encoding='utf-8')
for old,new in [
    ('T = r"C:\\Users\\12648\\AppData\\Local\\Temp\\ds4a16-20261106-7f3a9c"','T = '+repr(str(work))),
    ('CLI = os.path.join(ROOT, r"runtime\\pi-apk\\dist\\cli.js")','CLI = os.path.join(ROOT, "runtime", "pi-apk", "dist", "bundle", "cli.js")'),
    ('r"F:\\workspace\\pi-mobile\\docs\\pi-1.5-handoff\\deepseek-workers\\DS4-after-lead16\\checks"',repr(str(out/'checks'))),
]:
    assert old in text
    text=text.replace(old,new)
target=work/'tools/P7_run_web_access.py'
target.write_text(text,encoding='utf-8')
(out/'adapted/P7_run_web_access.py').write_text(text,encoding='utf-8')
(out/'P7-ADAPTATION.json').write_text(json.dumps({'sourceSha256':hashlib.sha256(source.read_bytes()).hexdigest(),'adaptedSha256':hashlib.sha256(target.read_bytes()).hexdigest(),'changes':'Only own TEMP/output and actual bundled CLI; original local/public samples, assertions and expected left intact','network':'Original unauthenticated IANA requests retained; missing-key OpenAI negative control; all model stream uses local faux'},indent=2),encoding='utf-8')

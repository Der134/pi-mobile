from pathlib import Path
import difflib,hashlib,json,subprocess
root=Path(__file__).parent
src=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R3b/tests/faux-metadata-check.mjs')
before=src.read_bytes().decode('utf8');eol='\r\n' if '\r\n' in before else '\n'
old='''  let failed;
  try {
    failed = verify(clientRequests, logRows).filter((item) => !item.ok);
  } catch (error) {
    failed = [{name: 'verifier-exception', ok: false, detail: String(error)}];
  }'''.replace('\n',eol)
new='  const failed = verify(clientRequests, logRows).filter((item) => !item.ok);'
if before.count(old)!=1:raise ValueError('Negative helper source changed')
after=before.replace(old,new)
target=root/'files/tests/faux-metadata-check.mjs';target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(after.encode('utf8'))
(root/'leader-tests-exception.patch').write_bytes(''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='a/tests/faux-metadata-check.mjs',tofile='b/tests/faux-metadata-check.mjs')).encode('utf8'))
record={'source':str(src),'sourceSha256':hashlib.sha256(src.read_bytes()).hexdigest(),
 'candidateSha256':hashlib.sha256(target.read_bytes()).hexdigest(),'patch':'leader-tests-exception.patch',
 'change':'Remove catch-all conversion of unexpected verifier exception into successful negative rejection; propagate unexpected error. No expected values or device tool bytes changed.'}
(root/'CORRECTION.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
print(json.dumps(record))

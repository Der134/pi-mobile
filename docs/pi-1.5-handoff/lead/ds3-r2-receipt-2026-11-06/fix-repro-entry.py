"""Remove the hard-coded destructive replay root, preserving test criteria."""
from pathlib import Path
import difflib
import hashlib
import json

root=Path(__file__).parent
source=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R2/tests/repro_r2.py')
before=source.read_text(encoding='utf8')
old='''def test_same_phase_resend(mod, kind, results):
    CaseD = mod["CaseD"]
    root = Path(r"D:/PiAndroidTemp/workspaces/DS3-r2-20261106-1055/checks/tmp-same-phase")
    import shutil
    if root.exists():
        shutil.rmtree(root)
'''
new='''def test_same_phase_resend(mod, kind, results, root: Path):
    CaseD = mod["CaseD"]
'''
if before.count(old)!=1: raise ValueError('Original replay block changed')
after=before.replace('import json\n','import json\nimport os\nimport tempfile\n',1).replace(old,new)
after=after.replace('    tree = Path(args.tree).resolve()\n','    output_parent = Path(args.out).resolve().parent\n    output_parent.relative_to(Path(os.environ["PI_ANDROID_WORKSPACE_ROOT"]).resolve())\n    tree = Path(args.tree).resolve()\n',1)
call='    test_same_phase_resend(mod, args.kind, results)\n'
replacement='''    with tempfile.TemporaryDirectory(prefix="same-phase-", dir=output_parent) as owned:
        test_same_phase_resend(mod, args.kind, results, Path(owned))
'''
if after.count(call)!=1: raise ValueError('Original replay call changed')
after=after.replace(call,replacement)
compile(after,'repro_r2.py','exec')
candidate=root/'repro_r2-corrected.py'
candidate.write_text(after,encoding='utf8')
patch=root/'DS3-repro-owned-directory.patch'
patch.write_text(''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='a/tests/repro_r2.py',tofile='b/tests/repro_r2.py')),encoding='utf8')
record={'source':str(source),'sourceSha256':hashlib.sha256(source.read_bytes()).hexdigest(),
 'candidateSha256':hashlib.sha256(candidate.read_bytes()).hexdigest(),'patchSha256':hashlib.sha256(patch.read_bytes()).hexdigest(),
 'scope':'Python parsing only at generation; test criteria unchanged. Runtime verification supplied separately. Creates only a unique owned temporary child under the caller D-workspace output parent; never deletes the previous task path.'}
(root/'CORRECTION.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps(record,ensure_ascii=False))

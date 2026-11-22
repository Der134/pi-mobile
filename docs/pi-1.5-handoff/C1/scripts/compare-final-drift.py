from run import *
import difflib
for row in json.loads((OUT/'input-drift-final.json').read_text())['changes']:
 p=SHARED/row['path'];before=OUT/'input-drift-snapshots'/row['path'];after=OUT/'input-drift-snapshots/final'/row['path'];after.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,after)
 diff=''.join(difflib.unified_diff(before.read_text(encoding='utf-8-sig').splitlines(keepends=True),after.read_text(encoding='utf-8-sig').splitlines(keepends=True),fromfile='previous-read/'+row['path'],tofile='final-read/'+row['path']))
 target=OUT/'input-drift-snapshots/final'/((Path(row['path']).name)+'.diff');target.write_text(diff,encoding='utf-8');print(diff[:9000])

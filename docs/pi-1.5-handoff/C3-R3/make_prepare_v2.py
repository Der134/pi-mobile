import pathlib,shutil
out=pathlib.Path(__file__).parent
hist=out/'prepare-initial';hist.mkdir(exist_ok=False)
for p in out.glob('*'):
 if p.is_file() and (p.suffix in ('.stdout','.stderr') or p.name=='commands.jsonl'):shutil.copyfile(p,hist/p.name)
s=(out/'prepare_r3.py').read_text(encoding='utf8')
old="if path.is_absolute() or '..' in path.parts or path.name.lower()=='auth.json':raise RuntimeError('unsafe manifest path '+str(path))"
new="""if path.is_absolute() or '..' in path.parts:raise RuntimeError('unsafe manifest path '+str(path))
 if path.name.lower()=='auth.json' and not path.parts[0].startswith('settings-manager-'):
  rows.append({'path':str(path),'expected':entry['sha256'],'actual':None,'match':False,'reason':'auth origin not independently established; not read'})
  continue"""
if old not in s:raise RuntimeError('expected guard missing')
s=s.replace(old,new)
(out/'prepare_r3_v2.py').write_text(s,encoding='utf8')

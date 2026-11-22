import pathlib,json,hashlib,zipfile,subprocess,shutil
out=pathlib.Path(__file__).parent
root=pathlib.Path(r'C:\Users\12648\AppData\Local\Temp\pipocket-C3-local-_94o9h7v\repo')
rows=json.loads((out/'candidate-before.json').read_text(encoding='utf8'))
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(1048576),b''):h.update(block)
 return h.hexdigest()
dst=out/'candidate-source.zip'
with zipfile.ZipFile(dst,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 for item in rows:
  path=pathlib.PurePosixPath(item['path'])
  if path.is_absolute() or '..' in path.parts or path.name.lower()=='auth.json':raise RuntimeError('unsafe source path '+str(path))
  src=root.joinpath(*path.parts)
  if not src.is_file() or digest(src)!=item['sha256']:raise RuntimeError('source hash changed '+str(path))
  z.write(src,path.as_posix())
with zipfile.ZipFile(dst) as z:
 bad=z.testzip()
 if bad:raise RuntimeError('bad archive '+bad)
 result={'sha256':digest(dst),'bytes':dst.stat().st_size,'entries':len(z.namelist()),'integrity':'passed','manifest':'candidate-before.json'}
(out/'candidate-archive.json').write_text(json.dumps(result,indent=2),encoding='utf8')
tools={'dart':r'F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe','flutter':r'F:\flutter-sdk\bin\flutter.bat','adb':r'D:\Android\sdk\platform-tools\adb.exe','node':shutil.which('node'),'git':shutil.which('git'),'java':r'C:\Program Files\Java\jdk-22\bin\java.exe','python':shutil.which('python')}
data={}
for name,path in tools.items():
 if not path or not pathlib.Path(path).is_file():data[name]={'path':path,'status':'missing'};continue
 argv=[path, {'dart':'--version','flutter':'--version','adb':'version','node':'--version','git':'--version','java':'-version','python':'--version'}[name]]
 try:
  r=subprocess.run(argv,capture_output=True,text=True,timeout=50,encoding='utf8',errors='replace')
  data[name]={'path':path,'sha256':digest(pathlib.Path(path)),'exit':r.returncode,'stdout':r.stdout,'stderr':r.stderr}
 except Exception as e:data[name]={'path':path,'sha256':digest(pathlib.Path(path)),'error':repr(e)}
(out/'toolchains.json').write_text(json.dumps(data,indent=2),encoding='utf8')
print(json.dumps(result),flush=True)

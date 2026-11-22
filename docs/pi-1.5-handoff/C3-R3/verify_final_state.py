import pathlib,json,hashlib,subprocess,shutil
out=pathlib.Path(__file__).parent;temp=pathlib.Path((out/'temp-path.txt').read_text().strip());repo=temp/'repo'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
rows=json.loads((out/'source-before.json').read_text())
drift=[{'path':r['path'],'expected':r['sha256'],'actual':sha(repo/r['path']) if (repo/r['path']).is_file() else None} for r in rows if not (repo/r['path']).is_file() or sha(repo/r['path'])!=r['sha256']]
(out/'after-retry-drift.json').write_text(json.dumps(drift,indent=2),encoding='utf8')
first=json.loads((out/'final-result.json').read_text());retry=json.loads((out/'runtime-retry.json').read_text())
success=all(v==0 for k,v in first['exit_codes'].items() if k not in ('runtime','empty-replay')) and first['exit_codes']['empty-replay']!=0 and retry['exit']==0 and not drift
(out/'final-result-v2.json').write_text(json.dumps({'first_result_preserved':'final-result.json','runtime_retry':'runtime-retry.json','source_stable_after_retry':not drift,'exit_accepted':success,'suite':'analyze + 63 logic + 35 runtime + six actual frame + 304 old replays'},indent=2),encoding='utf8')
versions={}
for name,path,arg in [('dart',r'F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe','--version'),('flutter',r'F:\flutter-sdk\bin\flutter.bat','--version'),('adb',r'D:\Android\sdk\platform-tools\adb.exe','version'),('node',shutil.which('node'),'--version'),('git',shutil.which('git'),'--version'),('java',r'C:\Program Files\Java\jdk-22\bin\java.exe','-version')]:
 if not path or not pathlib.Path(path).is_file():versions[name]={'path':path,'error':'missing'};continue
 p=subprocess.run([path,arg],capture_output=True,text=True,timeout=60,encoding='utf8',errors='replace')
 versions[name]={'path':path,'sha256':sha(pathlib.Path(path)),'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr}
(out/'toolchains.json').write_text(json.dumps(versions,indent=2),encoding='utf8')
print('drift',len(drift),'accepted',success)
if not success:raise SystemExit(1)

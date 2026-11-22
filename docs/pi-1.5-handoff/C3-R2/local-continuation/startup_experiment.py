import os,subprocess,pathlib,time,json,shutil,hashlib
OUT=pathlib.Path(r'F:\workspace\pi-mobile\docs\pi-1.5-handoff\C3-R2\local-continuation')
ROOT=pathlib.Path((OUT/'temp-path.txt').read_text().strip());SRC=ROOT/'repo/app'
FLUTTER=pathlib.Path(r'F:\flutter-sdk\bin\flutter.bat')
PATCH=pathlib.Path(r'F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\W4-followup\startup-candidate.patch')
def run(name,args,cwd,env):
 t=time.time();print('START',name,flush=True)
 with (OUT/(name+'.stdout')).open('wb') as a,(OUT/(name+'.stderr')).open('wb') as b:
  p=subprocess.run(list(map(str,args)),cwd=cwd,env=env,stdout=a,stderr=b)
 entry={'name':name,'argv':list(map(str,args)),'cwd':str(cwd),'exit':p.returncode,'seconds':round(time.time()-t,3)}
 with (OUT/'startup-commands.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(entry)+'\n')
 print('END',name,'exit',p.returncode,flush=True);return p.returncode
def main():
 env=dict(os.environ,TEMP=str(ROOT/'test-tmp'),TMP=str(ROOT/'test-tmp'),TMPDIR=str(ROOT/'test-tmp'),DART_SUPPRESS_ANALYTICS='true')
 for mode in ['baseline','candidate']:
  parent=ROOT/('startup-'+mode);app=parent/'app'
  if parent.exists():raise RuntimeError('existing experiment')
  app.mkdir(parents=True)
  code=run('startup-copy-'+mode,['robocopy',SRC,app,'/E','/XD','build','.dart_tool','.gradle','/XF','key.properties','local.properties','/NFL','/NDL','/NJH','/NJS','/NP'],ROOT,env)
  if code>=8:raise RuntimeError('copy')
  if mode=='candidate':
   if run('startup-patch-check',['git','apply','--check',PATCH],parent,env):raise RuntimeError('check')
   if run('startup-patch-apply',['git','apply',PATCH],parent,env):raise RuntimeError('apply')
  shutil.copyfile(OUT/'startup_late_test.dart',app/'test/runtime/startup_late_test.dart')
  if run('startup-pub-'+mode,[FLUTTER,'pub','get','--offline','--enforce-lockfile'],app,env):raise RuntimeError('pub')
  code=run('startup-test-'+mode,[FLUTTER,'test','--no-pub','test/runtime/startup_late_test.dart','--reporter','expanded'],app,env)
  if mode=='baseline' and code==0:raise RuntimeError('baseline unexpectedly passed; inspect')
  if mode=='candidate' and code!=0:raise RuntimeError('candidate failed; inspect')
 print('startup experiment ended',flush=True)
if __name__=='__main__':main()

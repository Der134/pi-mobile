from run import *
import datetime
from concurrent.futures import ThreadPoolExecutor
packet=ROOT/'packet';target=SHARED/'docs/pi-1.5-handoff/C1-R3';assert not target.exists(),'Existing handoff must be compared, never overwritten'
scan=json.loads((OUT/'PRIVACY-SCAN.json').read_text());review=[]
lines=(OUT/'FINAL-runtime-agent-npm.json').read_text().splitlines()
for f in scan['unexpected']:
 assert f['path']=='FINAL-runtime-agent-npm.json' and f['category']=='sk-token'
 line=lines[f['line']-1];assert '"path":' in line and '/pi-lens/rules/ast-grep-rules/' in line and 'no-flask-' in line
 review.append({**f,'disposition':'false positive: sk- occurs inside no-flask-* public rule filename; this line is a file path, not a credential'})
(packet/'PRIVACY-REVIEW.json').write_text(json.dumps({'reviewed':review,'unexpectedCredentials':0,'fakeMatches':len(scan['findings'])-len(review)},indent=2),encoding='utf8')
for p in [ROOT/'verify-packet-r3.py',ROOT/'publish-r3.py',ROOT/'archive-r3.py',ROOT/'baseline-chain-r3.py',ROOT/'drift-r3.py',ROOT/'description-boundary-r3.py',ROOT/'run-description-boundary-r3.py',ROOT/'privacy-r3.py',ROOT/'finalize-r3.py',ROOT/'rerun-probes-r3.py']:
 shutil.copyfile(p,packet/'scripts'/p.name)
frozen=json.loads((OUT/'FINAL-SOURCE-r3.json').read_text());assert all(digest(ROOT/'baseline'/x['path'])==x['sha256'] for x in frozen)
files=json.loads((OUT/'FINAL-DART-DEPENDENCIES.json').read_text())['files']
with ThreadPoolExecutor(max_workers=8) as pool:
 assert all(pool.map(lambda x:digest(x['path'])==x['sha256'],files))
(packet/'PRE-PUBLISH-VERIFIED.json').write_text(json.dumps({'timeUtc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'mainSourceFiles':len(frozen),'mainSourceUnchanged':True,'dartDependencyFiles':len(files),'dartDependenciesUnchanged':True,'oldDeniedDirectories':'untouched'},indent=2),encoding='utf8')
(packet/'CLEANUP.json').write_text(json.dumps({'task':'C1-R3','ownRoot':str(ROOT),'status':'archive-verified-cleanup-pending','oldC1C1R2C3DeniedRoots':'untouched; no retries','deviceActions':0,'visibleTestConfigWritten':0},indent=2),encoding='utf8')
def makeManifest(folder):
 rows=[{'path':p.relative_to(folder).as_posix(),'bytes':p.stat().st_size,'sha256':digest(p)} for p in sorted(folder.rglob('*')) if p.is_file() and p.name!='SHA256.json']
 # There are no nested SHA256.json in this packet; retain a strict filename set oracle.
 (folder/'SHA256.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
 return rows
rows=makeManifest(packet)
r=run('verify-staged-packet',['python',str(ROOT/'verify-packet-r3.py'),str(packet)],ROOT);assert r['exitCode']==0
shutil.copytree(packet,target)
for suffix in ['command.json','stdout','stderr']:shutil.copyfile(OUT/'logs'/('verify-staged-packet.'+suffix),target/'logs'/('verify-staged-packet.'+suffix))
for repo,label in [(SHARED,'root'),(SHARED/'pipocket','pipocket')]:
 for action,args in [('head',['rev-parse','HEAD']),('status',['status','--porcelain=v1','-uall'])]:
  result=subprocess.run(['git',*args],cwd=repo,capture_output=True);assert result.returncode==0
  (target/'logs'/('published-'+label+'-'+action+'.stdout')).write_bytes(result.stdout);(target/'logs'/('published-'+label+'-'+action+'.stderr')).write_bytes(result.stderr)
  (target/'logs'/('published-'+label+'-'+action+'.json')).write_text(json.dumps({'command':['git',*args],'cwd':str(repo),'exitCode':result.returncode,'timeUtc':datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2),encoding='utf8')
makeManifest(target)
result=subprocess.run(['python',str(target/'scripts/verify-packet-r3.py'),str(target)],cwd=SHARED,capture_output=True);assert result.returncode==0,result.stderr.decode(errors='replace')
(target/'logs/published-verification.stdout').write_bytes(result.stdout);(target/'logs/published-verification.stderr').write_bytes(result.stderr);(target/'logs/published-verification.json').write_text(json.dumps({'command':['python',str(target/'scripts/verify-packet-r3.py'),str(target)],'cwd':str(SHARED),'exitCode':result.returncode},indent=2),encoding='utf8')
makeManifest(target)
result=subprocess.run(['python',str(target/'scripts/verify-packet-r3.py'),str(target)],cwd=SHARED,capture_output=True);assert result.returncode==0,result.stderr.decode(errors='replace');print(result.stdout.decode())

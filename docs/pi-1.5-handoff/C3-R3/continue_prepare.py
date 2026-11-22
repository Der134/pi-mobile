import pathlib,json,subprocess,hashlib,shutil,time
out=pathlib.Path(__file__).parent;hand=out.parent;c1=hand/'C1-R2'
temp=pathlib.Path((out/'temp-path.txt').read_text().strip());repo=temp/'repo'
def run(name,argv,cwd,allow=False):
 start=time.time();p=subprocess.run(list(map(str,argv)),cwd=cwd,capture_output=True)
 (out/(name+'.stdout')).write_bytes(p.stdout);(out/(name+'.stderr')).write_bytes(p.stderr)
 row={'name':name,'argv':list(map(str,argv)),'cwd':str(cwd),'exit':p.returncode,'seconds':round(time.time()-start,3)}
 with (out/'commands.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')
 print(name,p.returncode,flush=True)
 if p.returncode and not allow:raise RuntimeError(name)
 return p
guard=c1/'patches/replay-input-guard.patch';v1=c1/'patches/C1-v1-stable-partial-tool-results.patch'
run('guard-reverse-check',['git','apply','--reverse','--check',guard],repo)
run('c1v1-others-reverse-check',['git','apply','--reverse','--check','--exclude=app/test/logic/c1_stream_replay.dart',v1],repo)
probe=temp/'backwards-proof';target=probe/'app/test/logic/c1_stream_replay.dart';target.parent.mkdir(parents=True)
shutil.copyfile(repo/'app/test/logic/c1_stream_replay.dart',target)
run('guard-proof-check',['git','apply','--reverse','--check',guard],probe)
run('guard-proof-apply',['git','apply','--reverse',guard],probe)
run('c1v1-replay-reverse-check',['git','apply','--reverse','--check','--include=app/test/logic/c1_stream_replay.dart',v1],probe)
before=hashlib.sha256((repo/'app/lib/chat_reducer.dart').read_bytes()).hexdigest()
if before!='426bf156e8ccffff887f5683caa9752fdf7148a6bc3a28bb09d184de3183d1c9':raise RuntimeError('C1 base mismatch '+before)
for name in ('C1-R2-chat-reducer.patch','C1-R2-tests.patch'):
 patch=c1/'patches'/name
 run(name+'-check',['git','apply','--check',patch],repo)
 run(name+'-apply',['git','apply',patch],repo)
comparison=[]
for e in json.loads((c1/'CHANGED-FILES.json').read_text(encoding='utf8')):
 p=repo.joinpath(*pathlib.PurePosixPath(e['path']).parts);ref=c1/'files'/e['path']
 a=p.read_bytes();b=ref.read_bytes()
 comparison.append({'path':e['path'],'expected':e['afterSha256'],'actual':hashlib.sha256(a).hexdigest(),'byte_equal':a==b,'normalized_equal':a.replace(b'\r\n',b'\n')==b.replace(b'\r\n',b'\n')})
(out/'seven-files.json').write_text(json.dumps(comparison,indent=2),encoding='utf8')
if not all(x['normalized_equal'] for x in comparison):raise RuntimeError('seven files mismatch')
run('startup-independent-check',['git','apply','--check',hand/'lead/W4-followup/startup-candidate.patch'],repo,True)
print('candidate prepared',repo,flush=True)

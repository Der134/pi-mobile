from run import *
import re
out=OUT/'history-r2';assert not out.exists();out.mkdir()
env={k:v for k,v in os.environ.items() if not re.search('API_KEY|TOKEN|SECRET|CREDENTIAL',k,re.I)}
d=ROOT/'runtime/history-r2'
for sub in ['agent','home','cwd','tmp','sessions']:(d/sub).mkdir(parents=True)
env.update(HOME=str(d/'home'),USERPROFILE=str(d/'home'),PI_CODING_AGENT_DIR=str(d/'agent'),TEMP=str(d/'tmp'),TMP=str(d/'tmp'),PI_OFFLINE='1')
results=[]
for mode in ['success','error','abort']:
 source=OUT/'multi-v2'/(mode+'.session.jsonl');file=out/(mode+'.input.jsonl');shutil.copyfile(source,file)
 args=[shutil.which('node'),str(ROOT/'engine150/pi-apk/dist/cli.js'),'--mode','rpc','--offline','--session',str(file),'--session-dir',str(d/'sessions')]
 commands=[{'id':'r2-'+t,'type':t} for t in ['get_state','get_messages','get_entries']]
 start=time.time();p=subprocess.run(args,input=''.join(json.dumps(x)+'\n' for x in commands).encode(),cwd=d/'cwd',env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
 (out/(mode+'.stdout.jsonl')).write_bytes(p.stdout);(out/(mode+'.stderr')).write_bytes(p.stderr)
 responses=[json.loads(x) for x in p.stdout.decode().splitlines() if x.strip()];by={x.get('command'):x for x in responses if x.get('type')=='response'}
 assert p.returncode==0 and all(by[t]['success'] for t in ['get_state','get_messages','get_entries'])
 msgs=by['get_messages']['data']['messages'];tools=[m for m in msgs if m['role']=='toolResult'];partials=[m for m in tools if any('partial-' in c.get('text','') for c in m['content'])]
 result={'mode':mode,'command':args,'cwd':str(d/'cwd'),'exitCode':p.returncode,'elapsedSeconds':time.time()-start,'sourceSha256':digest(source),'inputBeforeSha256':digest(source),'inputAfterSha256':digest(file),'toolResults':len(tools),'persistedPartialTextToolResults':len(partials),'messages':msgs}
 save('history-r2/'+mode+'.result.json',result);results.append({k:v for k,v in result.items() if k!='messages'})
save('history-r2/summary.json',results);print(json.dumps(results))

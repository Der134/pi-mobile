import pathlib,json,subprocess,os,re,time,sys
r=pathlib.Path(sys.argv[1]); p=r/'repro'; env={k:v for k,v in os.environ.items() if not re.search('API_KEY|TOKEN|SECRET|CREDENTIAL',k,re.I)}; env.update(HOME=str(p/'runtime/home'),USERPROFILE=str(p/'runtime/home'),PI_CODING_AGENT_DIR=str(p/'runtime/agent'),TMP=str(p/'runtime/tmp'),TEMP=str(p/'runtime/tmp'),TMPDIR=str(p/'runtime/tmp'),PI_OFFLINE='1',C1_ROOT=str(p),R4_ROOT=str(r))
name=sys.argv[2]; command=sys.argv[3:]; start=time.time()
try:
 x=subprocess.run(command,env=env,cwd=p/'runtime/cwd',capture_output=True,timeout=90); code=x.returncode;o=x.stdout;e=x.stderr
except subprocess.TimeoutExpired as x:code=124;o=x.stdout or b'';e=x.stderr or b''
(r/'evidence'/f'{name}.stdout').write_bytes(o);(r/'evidence'/f'{name}.stderr').write_bytes(e);(r/'evidence'/f'{name}.command.json').write_text(json.dumps({'command':command,'exitCode':code,'elapsedSeconds':time.time()-start},indent=2));print(name,code);print(o.decode('utf8',errors='replace')[-800:]);print(e.decode('utf8',errors='replace')[-1700:])

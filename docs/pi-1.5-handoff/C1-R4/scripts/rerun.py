import argparse,pathlib,json,hashlib,shutil,tarfile,subprocess,sys,os
packet=pathlib.Path(__file__).resolve().parents[1];parser=argparse.ArgumentParser();parser.add_argument('new_root',nargs='?');parser.add_argument('--plan',action='store_true');parser.add_argument('--posix',action='store_true');args=parser.parse_args();shared=pathlib.Path('F:/workspace/pi-mobile');h=shared/'docs/pi-1.5-handoff'
steps=[('oauth','oauth.mjs',['ROOT'],0),('local','local-v3.mjs',[],0),('session','session.mjs',[],0),('glob-cap','glob.mjs',['ROOT','cap'],0),('glob-default','glob.mjs',['ROOT','default'],0),('split','split.mjs',[],0),('update','update.mjs',[],0),('ua','ua.mjs',[],0),('catalog','catalog.mjs',[],0),('platform','platform-v2.mjs',[],0),('p2','p2-v5.mjs',[],0),('update-warning','update-warning.mjs',[],0),('managed','managed.mjs',[],0),('device-flags','device-flags.mjs',[],0),('pnpm','pnpm.mjs',[],0),('explicit-cli','explicit.mjs',[],1),('symlink','symlink.mjs',[],0),('headers-final','headers-nim-opencode.mjs',[],0),('headers-todo','headers-todo-v3.mjs',[],0),('mcp-heap','mcp-heap.mjs',[],0),('provider-heap','provider-heap.mjs',[],0),('radius-heap','error-heap-details.mjs',['radius'],0),('pi-details-heap','error-heap-details.mjs',['pi'],0),('pi-whole-heap','pi-whole-heap.mjs',['pi'],0)]
if args.plan:
 print(json.dumps({'steps':steps,'officialSuites':['telemetry','coerce','conformance','transcript','streaming-tool-arguments','error-body','opencode-provider-headers','config-schemas'],'posixOptional':['posix-core.mjs','posix-tail-v2.mjs'],'notRun':['macOS','ARM32 real hardware','Android','external OAuth','schema benchmark']},indent=2));sys.exit(0)
assert args.new_root,'new system temporary directory required';root=pathlib.Path(args.new_root).resolve();assert not root.exists(),'refuse existing directory';assert pathlib.Path(os.environ['TEMP']).resolve() in root.parents,'root must be under system TEMP';root.mkdir();(root/'evidence').mkdir();(root/'repro').mkdir()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for x in json.loads((packet/'SHA256.json').read_text(encoding='utf8')):assert sha(packet/x['path'])==x['sha256'],x['path']
for p in (packet/'scripts').iterdir():
 if p.suffix in ['.py','.mjs']:shutil.copyfile(p,root/p.name)
pre=subprocess.run(['node',str(root/'preflight.mjs'),str(root)],capture_output=True,timeout=20);assert pre.returncode==0;preflight=json.loads((root/'evidence/PREFLIGHT.json').read_text());assert preflight['child']['status']==0 and preflight['loopback']=='loopback-ok';shutil.copyfile(h/'C1-R3/scripts/bootstrap-r3.py',root/'repro/bootstrap-r3.py')
x=subprocess.run([sys.executable,'-X','utf8',str(root/'repro/bootstrap-r3.py'),str(h/'C1'),str(shared),str(h/'C1-R2'),str(h/'C1-R3')],capture_output=True);(root/'evidence/bootstrap.stdout').write_bytes(x.stdout);(root/'evidence/bootstrap.stderr').write_bytes(x.stderr);assert x.returncode==0,'baseline/input mismatch: locate difference before continuing'
for archive,where in [('pi-official.tgz','official'),('minimatch-v11.0.3.tgz','glob-official'),('node-v24.21.0-linux-x64.tar.xz','linux-node'),('npm.tgz','npm-runtime')]:
 with tarfile.open(packet/'archives'/archive) as t:t.extractall(root/where,filter='data')
shutil.copyfile(packet/'archives/local-npm-package.tgz',root/'local-npm-package.tgz')
def raw(command):
 x=subprocess.run(list(map(str,command)),cwd=root,timeout=120);assert x.returncode==0,command
for name,script,tail,expected in steps:
 raw([sys.executable,'-X','utf8',root/'run-r4.py',root,name,'node','--expose-gc','--max-old-space-size=1024',root/script,*[str(root)if x=='ROOT'else x for x in tail]])
 meta=json.loads((root/'evidence'/f'{name}.command.json').read_text());assert meta['exitCode']==expected,(name,meta)
raw([sys.executable,'-X','utf8',root/'browser-final.py',root])
for kind in ['telemetry','coerce']:
 raw(['node',root/'adapt-official-v2.mjs',root,kind]);raw([sys.executable,'-X','utf8',root/'run-r4.py',root,kind,'node','--expose-gc',root/(kind+'-official.mjs')]);assert json.loads((root/'evidence'/f'{kind}.command.json').read_text())['exitCode']==0
for adapter,script,name in [('adapt-conformance.mjs','conformance.mjs','conformance'),('adapt-transcript.mjs','transcript.mjs','transcript'),('adapt-config-final.mjs','config-schemas.mjs','config-schemas')]:
 raw(['node',root/adapter,root]);raw([sys.executable,'-X','utf8',root/'run-r4.py',root,name,'node','--expose-gc',root/script]);assert json.loads((root/'evidence'/f'{name}.command.json').read_text())['exitCode']==0
for name in ['streaming-tool-arguments','error-body','opencode-provider-headers']:
 raw(['node',root/'adapt-ai.mjs',root,name]);raw([sys.executable,'-X','utf8',root/'run-r4.py',root,name,'node','--expose-gc','--max-old-space-size=1024',root/(name+'.mjs')]);assert json.loads((root/'evidence'/f'{name}.command.json').read_text())['exitCode']==0
if args.posix:
 linux='/mnt/'+root.drive[0].lower()+root.as_posix()[2:]
 for name in ['posix-core.mjs','posix-tail-v2.mjs']:raw(['wsl','-d','Ubuntu-26.04','--',linux+'/linux-node/node-v24.21.0-linux-x64/bin/node',linux+'/'+name,linux])
print('FACT local replay complete; archive and verify before deleting only this new root:',root)

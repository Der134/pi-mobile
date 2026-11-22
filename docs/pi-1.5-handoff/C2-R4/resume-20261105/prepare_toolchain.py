import hashlib,json,os,subprocess
from pathlib import Path
out=Path(__file__).resolve().parent
task=Path((out/'task-path.txt').read_text(encoding='utf-8').strip())
src=task/'ast-grep'
env=dict(os.environ)
env.update({'RUSTUP_HOME':str(task/'rustup'),'CARGO_HOME':str(task/'cargo'),'RUSTUP_INIT_SKIP_PATH_CHECK':'yes','GIT_TERMINAL_PROMPT':'0'})
records=[]
def run(name,args,cwd,timeout=1800):
 with (out/(name+'.stdout')).open('wb') as so, (out/(name+'.stderr')).open('wb') as se:
  try: code=subprocess.run(args,cwd=cwd,env=env,stdout=so,stderr=se,timeout=timeout).returncode
  except (OSError,subprocess.TimeoutExpired) as e: se.write(str(e).encode()); code=None
 records.append({'name':name,'cwd':str(cwd),'argv':list(map(str,args)),'exit':code})
 (out/'toolchain-commands.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
 print(name,code,flush=True)
 if code!=0: raise SystemExit(1)
url='https://static.rust-lang.org/rustup/dist/x86_64-pc-windows-msvc/rustup-init.exe'
exe=task/'rustup-init.exe'; checksum=task/'rustup-init.exe.sha256'
run('rustup-download',['curl.exe','--fail','--location','--retry','2','--max-time','180','--output',str(exe),url],task)
run('rustup-checksum-download',['curl.exe','--fail','--location','--max-time','60','--output',str(checksum),url+'.sha256'],task)
expected=checksum.read_text().split()[0].lower()
actual=hashlib.sha256(exe.read_bytes()).hexdigest()
(out/'rustup-integrity.json').write_text(json.dumps({'url':url,'checksum_url':url+'.sha256','expected':expected,'actual':actual,'match':actual==expected},indent=2),encoding='utf-8')
if actual!=expected: raise SystemExit('rustup checksum mismatch')
run('rustup-install',[str(exe),'-y','--no-modify-path','--profile','minimal','--default-host','x86_64-pc-windows-msvc','--default-toolchain','1.90.0','--target','aarch64-linux-android'],task)
cargo=task/'cargo/bin/cargo.exe'; rustc=task/'cargo/bin/rustc.exe'
run('isolated-rustc',[str(rustc),'+1.90.0','--version','--verbose'],task)
run('isolated-cargo',[str(cargo),'+1.90.0','--version','--verbose'],task)
run('cargo-fetch',[str(cargo),'+1.90.0','fetch','--locked','--manifest-path',str(src/'Cargo.toml')],src)

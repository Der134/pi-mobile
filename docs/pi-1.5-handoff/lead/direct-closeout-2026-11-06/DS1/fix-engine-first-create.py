from pathlib import Path
import difflib,hashlib,json,subprocess,tempfile
OUT=Path(__file__).resolve().parent
WORK=Path(json.loads((OUT/'TEMP.json').read_text(encoding='utf8'))['root'])
relative='pi-apk/dist/core/settings-manager.js'
path=WORK/'engine-module'/relative
before=path.read_bytes()
assert before==(WORK/'fixtures/pristine'/relative).read_bytes()
eol='\r\n' if b'\r\n' in before else '\n'
old="""            // Only create directory and lock if file exists or we need to write
            const fileExists = existsSync(path);
            if (fileExists) {
                release = this.acquireLockSyncWithRetry(path);
            }
            const current = fileExists ? readFileSync(path, "utf-8") : undefined;
            const next = fn(current);
            if (next !== undefined) {
                // Only create directory when we actually need to write
                if (!existsSync(dir)) {
                    mkdirSync(dir, { recursive: true });
                }
                if (!release) {
                    release = this.acquireLockSyncWithRetry(path);
                }
                writeFileSync(path, next, "utf-8");
            }""".replace('\n',eol).encode()
new="""            mkdirSync(dir, { recursive: true });
            release = this.acquireLockSyncWithRetry(path);
            const current = existsSync(path) ? readFileSync(path, "utf-8") : undefined;
            const next = fn(current);
            if (next !== undefined) {
                writeFileSync(path, next, "utf-8");
            }""".replace('\n',eol).encode()
assert before.count(old)==1
after=before.replace(old,new);path.write_bytes(after)
target=OUT/'engine-files'/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(after)
patch=OUT/'engine-settings-first-create.patch'
patch.write_bytes(''.join(difflib.unified_diff(before.decode().splitlines(True),after.decode().splitlines(True),fromfile='a/'+relative,tofile='b/'+relative)).encode())
base=Path(tempfile.mkdtemp(prefix='engine-first-patch-',dir=WORK))
pre=base/relative;pre.parent.mkdir(parents=True,exist_ok=True);pre.write_bytes(before)
commands=[]
for flags in [['--check'],[]]:
    argv=['git','-c','core.autocrlf=false','apply',*flags,str(patch)]
    p=subprocess.run(argv,cwd=base,capture_output=True);assert p.returncode==0,p.stderr
    commands.append({'argv':argv,'exit':p.returncode})
assert pre.read_bytes()==after
(OUT/'ENGINE-FIRST-CREATE-PATCH.json').write_text(json.dumps({'path':relative,'beforeSha256':hashlib.sha256(before).hexdigest(),'afterSha256':hashlib.sha256(after).hexdigest(),'patchSha256':hashlib.sha256(patch.read_bytes()).hexdigest(),'commands':commands,'scope':'Actual unbundled engine FileSettingsStorage module; root must also patch/rebuild the actual CLI bundle copy before device acceptance'},indent=2),encoding='utf8')
print(json.dumps({'modulePatched':True,'checkApplyAndBytes':True}))

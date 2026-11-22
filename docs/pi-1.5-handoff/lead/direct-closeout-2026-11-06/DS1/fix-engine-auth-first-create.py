from pathlib import Path
import difflib,hashlib,json,subprocess,tempfile
OUT=Path(__file__).resolve().parent
WORK=Path(json.loads((OUT/'TEMP.json').read_text(encoding='utf8'))['root'])
relative='pi-apk/dist/core/auth-storage.js'
path=WORK/'engine-module'/relative
before=path.read_bytes();assert before==(WORK/'fixtures/pristine'/relative).read_bytes()
eol='\r\n' if b'\r\n' in before else '\n'
text=before.decode()
changes=[
 ("""    withLock(fn) {
        this.ensureParentDir();
        this.ensureFileExists();
        let release;
        try {
            release = this.acquireLockSyncWithRetry(this.authPath);
            const current""", """    withLock(fn) {
        this.ensureParentDir();
        let release;
        try {
            release = this.acquireLockSyncWithRetry(this.authPath);
            this.ensureFileExists();
            const current"""),
 ("""        options?.signal?.throwIfAborted();
        this.ensureParentDir();
        this.ensureFileExists();
        let release;""", """        options?.signal?.throwIfAborted();
        this.ensureParentDir();
        let release;"""),
 ("""            throwIfCompromised();
            options?.signal?.throwIfAborted();
            const current""", """            throwIfCompromised();
            options?.signal?.throwIfAborted();
            this.ensureFileExists();
            const current"""),
]
for a,b in changes:
    a=a.replace('\n',eol);b=b.replace('\n',eol)
    assert text.count(a)==1
    text=text.replace(a,b)
after=text.encode();path.write_bytes(after)
target=OUT/'engine-files'/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(after)
patch=OUT/'engine-auth-first-create.patch'
patch.write_bytes(''.join(difflib.unified_diff(before.decode().splitlines(True),after.decode().splitlines(True),fromfile='a/'+relative,tofile='b/'+relative)).encode())
base=Path(tempfile.mkdtemp(prefix='engine-auth-patch-',dir=WORK))
pre=base/relative;pre.parent.mkdir(parents=True,exist_ok=True);pre.write_bytes(before)
commands=[]
for flags in [['--check'],[]]:
    argv=['git','-c','core.autocrlf=false','apply',*flags,str(patch)]
    p=subprocess.run(argv,cwd=base,capture_output=True);assert p.returncode==0,p.stderr
    commands.append({'argv':argv,'exit':p.returncode})
assert pre.read_bytes()==after
(OUT/'ENGINE-AUTH-FIRST-CREATE-PATCH.json').write_text(json.dumps({'path':relative,'beforeSha256':hashlib.sha256(before).hexdigest(),'afterSha256':hashlib.sha256(after).hexdigest(),'patchSha256':hashlib.sha256(patch.read_bytes()).hexdigest(),'commands':commands,'scope':'Actual unbundled FileAuthStorageBackend sync/async initial creation; root bundle alignment and actual CLI validation remain required'},indent=2),encoding='utf8')
print(json.dumps({'authModulePatched':True,'checkApplyAndBytes':True}))

import hashlib,json,subprocess,zipfile
from pathlib import Path
out=Path(__file__).resolve().parent
with zipfile.ZipFile(out/'app-c2-cli-probe-debug.apk') as z:
 data=z.read('lib/arm64-v8a/libast_grep.so')
p=out/'artifacts/libast_grep-apk.so';p.write_bytes(data)
tool=r'D:\Android\sdk\ndk\28.2.13676358\toolchains\llvm\prebuilt\windows-x86_64\bin\llvm-readelf.exe'
args=[tool,'--file-header','--program-headers','--dynamic','--notes','--version-info',str(p)]
proc=subprocess.run(args,capture_output=True)
(out/'apk-cli-readelf.stdout').write_bytes(proc.stdout);(out/'apk-cli-readelf.stderr').write_bytes(proc.stderr)
(out/'apk-cli-readelf.json').write_text(json.dumps({'argv':args,'exit':proc.returncode,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)},indent=2),encoding='utf-8')
print('readelf',proc.returncode,'sha256',hashlib.sha256(data).hexdigest())

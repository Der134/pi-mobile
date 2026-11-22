import hashlib, subprocess, sys
from pathlib import Path

ADB = r"D:\Android\sdk\platform-tools\adb.exe"
SER = "02888C1205441540"
PKG = "com.pipocket.pipoc.leadrecheck.debug"
DEST = Path(r"D:\PiAndroidTemp\workspaces\DS2-r10-20261109-ba2775") / "work" / "installed-r10.apk"
ART = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS2-R10\artifacts\pipocket-r10-debug.apk")

def sh(args, timeout=120):
    return subprocess.run([ADB, "-s", SER] + args, capture_output=True, timeout=timeout)

out = sh(["shell", "pm", "path", PKG]).stdout.decode().strip()
path = out.replace("package:", "").strip()
print("remote path:", path)
p = sh(["pull", path, str(DEST)], timeout=300)
print("pull exit:", p.returncode, p.stdout.decode(errors="replace").strip()[-200:])
def sha(f): return hashlib.sha256(Path(f).read_bytes()).hexdigest()
if DEST.exists():
    print("pulled:", sha(DEST), DEST.stat().st_size)
    print("artifact:", sha(ART), ART.stat().st_size)
    print("match:", sha(DEST) == sha(ART))
else:
    print("PULL FAILED")

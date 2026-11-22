import hashlib, json, subprocess
from pathlib import Path
ADB = r"D:\Android\sdk\platform-tools\adb.exe"
SER = "02888C1205441540"
PKG = "com.pipocket.pipoc.leadrecheck.debug"
FILES = "/data/user/0/%s/files" % PKG
EVID = Path(r"D:\PiAndroidTemp\workspaces\DS2-r13-20261109-c41382") / "evidence"
ART = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS2-R12\artifacts\pipocket-r12-debug.apk")
DEST = Path(r"D:\PiAndroidTemp\workspaces\DS2-r13-20261109-c41382\work\installed-restored.apk")
def run(args, timeout=300): return subprocess.run([ADB,"-s",SER]+args, capture_output=True, timeout=timeout)
def shell(cmd, timeout=120): return run(["shell",cmd],timeout=timeout).stdout.decode("utf-8","replace")
def readas(path): return run(["exec-out","run-as",PKG,"cat",path]).stdout
def sha(f): return hashlib.sha256(Path(f).read_bytes()).hexdigest()

path = shell("pm path %s" % PKG).strip().replace("package:","").strip()
print("remote:", path)
run(["pull", path, str(DEST)])
print("installed sha:", sha(DEST))
print("R12 artifact :", sha(ART))
print("hash match:", sha(DEST) == sha(ART))
# data intact?
settings = readas(FILES + "/pihome/settings.json").decode("utf-8","replace")
print("settings:", settings[:300])
print("prefs:", readas("shared_prefs/FlutterSharedPreferences.xml").decode("utf-8","replace").replace(chr(10)," ")[:300])
print("auth bytes:", len(readas(FILES + "/pihome/auth.json")))
print("engine_args:", readas(FILES + "/engine_args.json").decode("utf-8","replace")[:200])
print("extensions:", shell("run-as %s ls %s/pihome/extensions" % (PKG, FILES)))
# engine log: extract release-run frames (probe select/input/confirm/editor with timestamps 23:xx)
log = readas(FILES + "/logs/engine-2026-11-09.log").decode("utf-8","replace")
(EVID/"r13-engine-log-after-restore.log").write_text(log, encoding="utf-8")
lines = [l for l in log.splitlines() if "[ext-ui" in l and "probe-" in l]
print("probe frames:", len(lines))
for l in lines[-12:]:
    print(">", l[:280])
# probe log (appended by release run)
plog = readas(FILES + "/probe-ui-dialogs.log").decode("utf-8","replace")
(EVID/"r13-probe-log-after-restore.log").write_text(plog, encoding="utf-8")
print("probe log lines:", plog.count(chr(10)))
print(plog[-1200:])

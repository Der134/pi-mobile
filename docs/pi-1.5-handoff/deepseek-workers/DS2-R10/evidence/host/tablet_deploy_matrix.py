import hashlib, json, secrets, subprocess, time
from pathlib import Path

ADB = r"D:\Android\sdk\platform-tools\adb.exe"
SER = "02888C1205441540"
PKG = "com.pipocket.pipoc.leadrecheck.debug"
FILES = "/data/user/0/%s/files" % PKG
PROJ = FILES + "/r9probe"
EXT = FILES + "/pihome/extensions/ds2-probe-r9matrix.ts"
FIX = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS2-after-lead16-R8\harness\matrix-fixture.ts")
SAMPLE = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\r8-recheck-2026-11-07\tests\fixture\sample.initial.ts")
TSCONFIG = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\r8-recheck-2026-11-07\tests\fixture\tsconfig.json")
PKGJSON = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\r8-recheck-2026-11-07\tests\fixture\package.json")
EVID = Path(r"D:\PiAndroidTemp\workspaces\DS2-r9-20261107-11f606") / "evidence"

def run(args, data=None, timeout=180):
    return subprocess.run([ADB, "-s", SER] + args, input=data, capture_output=True, timeout=timeout)

def shell(cmd, timeout=180):
    return run(["shell", cmd], timeout=timeout).stdout.decode("utf-8", "replace")

def writeas(path, data):
    p = run(["exec-in", "run-as", PKG, "sh", "-c", "umask 077; cat > %s" % path], data=data)
    assert p.returncode == 0, (path, p.stderr[-300:])

def readas(path):
    return run(["exec-out", "run-as", PKG, "cat", path], timeout=120).stdout

shell("am force-stop %s" % PKG)
time.sleep(1)

# 1) settings.json with pi-lens package (keep current shell/npm fields)
settings = {
  "defaultThinkingLevel": "off",
  "shellPath": "/data/app/~~cZFv66u4jvJRcmC7cXPSnQ==/com.pipocket.pipoc.leadrecheck.debug-9hANPsvGoF7GBhZfgwWdDw==/lib/arm64/libbash.so",
  "npmCommand": ["/data/app/~~cZFv66u4jvJRcmC7cXPSnQ==/com.pipocket.pipoc.leadrecheck.debug-9hANPsvGoF7GBhZfgwWdDw==/lib/arm64/libnode.so",
                 FILES + "/npm/bin/npm-cli.js"],
  "packages": ["npm:pi-lens@4.4.8"],
}
writeas(FILES + "/pihome/settings.json", json.dumps(settings, ensure_ascii=False).encode())

# 2) engine_args.json (extension + project root env)
engine_args = {"extensions": [EXT], "env": {"DS6_PROJECT_ROOT": PROJ}}
writeas(FILES + "/engine_args.json", json.dumps(engine_args, ensure_ascii=False).encode())

# 3) fixture extension
shell("run-as %s mkdir -p %s/pihome/extensions" % (PKG, FILES))
writeas(EXT, FIX.read_bytes())

# 4) project dir + files
shell("run-as %s mkdir -p %s" % (PKG, PROJ))
writeas(PROJ + "/sample.initial.ts", SAMPLE.read_bytes())
writeas(PROJ + "/sample.ts", SAMPLE.read_bytes())
writeas(PROJ + "/tsconfig.json", TSCONFIG.read_bytes())
writeas(PROJ + "/package.json", PKGJSON.read_bytes())
writeas(PROJ + "/run-id.txt", secrets.token_hex(16).encode())
writeas(PROJ + "/run-nonce.txt", secrets.token_hex(32).encode())
writeas(PROJ + "/series-id.txt", secrets.token_hex(16).encode())

# 5) prefs: ext trust + workspace.current = PROJ
prefs = """<?xml version='1.0' encoding='utf-8' standalone='yes' ?>
<map>
    <boolean name="flutter.ext_trust_ack" value="true" />
    <string name="flutter.workspace.current">%s</string>
</map>
""" % PROJ
writeas("/data/user/0/%s/shared_prefs/FlutterSharedPreferences.xml" % PKG, prefs.encode())

# verify
print("settings:", readas(FILES + "/pihome/settings.json").decode("utf-8", "replace")[:400])
print("engine_args:", readas(FILES + "/engine_args.json").decode("utf-8", "replace"))
print("ext sha:", hashlib.sha256(readas(EXT)).hexdigest(), "local:", hashlib.sha256(FIX.read_bytes()).hexdigest())
print("sample sha:", hashlib.sha256(readas(PROJ + "/sample.ts")).hexdigest())
print("prefs:", readas("/data/user/0/%s/shared_prefs/FlutterSharedPreferences.xml" % PKG).decode("utf-8", "replace"))
print("ls proj:", shell("run-as %s ls -la %s" % (PKG, PROJ)))

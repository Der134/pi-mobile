import json,struct,subprocess,sys
ADB=r"D:\Android\sdk\platform-tools\adb.exe"; SER="02888C1205441540"
ANDROID=r"C:\Users\12648\AppData\AndroidCLI\android.exe"
def run(args):
    return subprocess.run(args,check=True,capture_output=True,timeout=30).stdout
focus=run([ADB,"-s",SER,"shell","dumpsys","window"]).decode(errors="replace")
if "com.pipocket.pipoc.leadrecheck.debug" not in next((x for x in focus.splitlines() if "mCurrentFocus=" in x),""):
    raise RuntimeError("wrong focus")
png=run([ADB,"-s",SER,"exec-out","screencap","-p"])
if png[:8]!=bytes([137,80,78,71,13,10,26,10]) or struct.unpack(">II",png[16:24])!=(2136,3200):
    raise RuntimeError("wrong screenshot")
p=run([ANDROID,"layout","--device",SER,"--full"])
try: text=p.decode("utf-8")
except UnicodeDecodeError:text=p.decode("gbk")
windows=json.loads(text[text.find('[{"window-title"'):])
nodes=[]
def walk(n):
    nodes.append(n)
    for c in n.get("children") or []:walk(c)
for w in windows:
    if w.get("type")=="INPUT_METHOD":
        for x in w.get("content") or []:walk(x)
hits=[x for x in nodes if x.get("content-desc")==sys.argv[1] and "CLICKABLE" in (x.get("interactions") or [])]
if len(hits)!=1:raise RuntimeError(f"keyboard target count {len(hits)}")
xy=hits[0]["center"]; x,y=map(int,xy.strip("[]").split(","))
run([ADB,"-s",SER,"shell","input","tap",str(x),str(y)])
print("tapped keyboard options",x,y)


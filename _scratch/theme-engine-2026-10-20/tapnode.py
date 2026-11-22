import re,subprocess,sys
pref=sys.argv[1]
subprocess.run(["adb","-s","02888C1205441540","shell","uiautomator dump /sdcard/u.xml >/dev/null 2>&1"])
subprocess.run(["adb","-s","02888C1205441540","pull","//sdcard/u.xml","./cur.xml"],stdout=subprocess.DEVNULL)
x=open('cur.xml',encoding='utf-8').read()
for m in re.finditer(r'<node[^>]*>',x):
    s=m.group(0)
    d=re.search(r'content-desc="([^"]*)"',s); d=d.group(1) if d else ''
    if d==pref or d.startswith(pref):
        b=[int(v) for v in re.findall(r'\d+',re.search(r'bounds="([^"]*)"',s).group(1))]
        cx,cy=(b[0]+b[2])//2,(b[1]+b[3])//2
        print(f"tap {pref!r} at {cx},{cy}")
        subprocess.run(["adb","-s","02888C1205441540","shell",f"input tap {cx} {cy}"])
        sys.exit(0)
print("NOT FOUND",pref); sys.exit(1)

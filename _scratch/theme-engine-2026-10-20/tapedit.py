import re,subprocess,sys
subprocess.run(["adb","-s","02888C1205441540","shell","uiautomator dump /sdcard/u.xml >/dev/null 2>&1"])
subprocess.run(["adb","-s","02888C1205441540","pull","//sdcard/u.xml","./cur.xml"],stdout=subprocess.DEVNULL)
x=open('cur.xml',encoding='utf-8').read()
for m in re.finditer(r'<node[^>]*>',x):
    s=m.group(0)
    if 'class="android.widget.EditText"' in s:
        b=[int(v) for v in re.findall(r'\d+',re.search(r'bounds="([^"]*)"',s).group(1))]
        cx,cy=(b[0]+b[2])//2,(b[1]+b[3])//2
        print(f"tap composer at {cx},{cy} bounds={b}")
        subprocess.run(["adb","-s","02888C1205441540","shell",f"input tap {cx} {cy}"])
        sys.exit(0)
print("NO EDITTEXT"); sys.exit(1)

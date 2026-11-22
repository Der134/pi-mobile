import subprocess,json
a=[r"C:\Users\12648\AppData\AndroidCLI\android.exe","layout","--device","02888C1205441540","--full"]
p=subprocess.run(a,capture_output=True,timeout=30,check=True)
try: s=p.stdout.decode("utf-8")
except UnicodeDecodeError: s=p.stdout.decode("gbk")
x=s.find('[{"window-title"')
windows=json.loads(s[x:])
print("windows",[(z.get("window-title"),z.get("type")) for z in windows])
def walk(n):
    label=" ".join(x for x in [n.get("text"),n.get("content-desc"),n.get("hint")] if x)
    if label:
        print(n.get("class"),repr(label[:120]),n.get("center"),n.get("interactions"))
    for c in n.get("children") or []: walk(c)
for z in windows:
    if z.get("type")=="INPUT_METHOD":
        print("input_method")
        for n in z.get("content") or []: walk(n)


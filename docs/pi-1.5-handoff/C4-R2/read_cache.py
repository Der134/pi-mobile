import json,subprocess,sys,urllib.parse
from pathlib import Path
out=Path(__file__).resolve().parent;dest=out/'web-device'
name=sys.argv[1];assert name.replace('-','').isalnum()
adb=['D:/Android/sdk/platform-tools/adb.exe','-s','02888C1205441540']
discovery=json.loads((out/'tablet/VM-DISCOVERY.json').read_text(encoding='utf8'))
def run(label,argv):
    p=subprocess.run(argv,capture_output=True,timeout=90)
    (dest/(name+'-'+label+'.stdout')).write_bytes(p.stdout);(dest/(name+'-'+label+'.stderr')).write_bytes(p.stderr)
    assert p.returncode==0,(label,p.stderr)
    return p.stdout.decode().strip()
pid=run('pid',[*adb,'shell','pidof','com.pipocket.pipoc.debug']);assert pid==discovery['pid']
uri=urllib.parse.urlsplit(discovery['url']);assert uri.hostname=='127.0.0.1' and uri.port
port=run('forward-add',[*adb,'forward','tcp:0','tcp:'+str(uri.port)]);assert port.isdigit()
record={'pid':pid,'hostPort':int(port),'devicePort':uri.port,'removed':False}
try:
    url=urllib.parse.urlunsplit((uri.scheme,'127.0.0.1:'+port,uri.path,uri.query,uri.fragment))
    script='read-vm-objects.cjs' if '--objects' in sys.argv[2:] else 'read-vm-cache.cjs'
    result=run('read',['D:/Programs/nodejs/node.EXE',str(out/'runtime'/script),url,str(dest/(name+'.json')),pid])
    print(result)
finally:
    run('forward-remove',[*adb,'forward','--remove','tcp:'+port]);record['removed']=True
    (dest/(name+'-forward.json')).write_text(json.dumps(record,indent=2),encoding='utf8')

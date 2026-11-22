from pathlib import Path
import argparse,datetime,hashlib,json,subprocess,xml.etree.ElementTree as ET

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[3]
WORK=Path(json.loads((OUT/'SESSION.json').read_text(encoding='utf8'))['root'])
E=OUT/'phone';E.mkdir(exist_ok=True)
ADB='D:/Android/sdk/platform-tools/adb.exe';SERIAL='3B1647011PA00000';PKG='com.pipocket.pipoc.debug'

def run(name,args,timeout=60):
    command=[ADB,'-s',SERIAL,*map(str,args)]
    r=subprocess.run(command,capture_output=True,timeout=timeout)
    with (E/'commands.jsonl').open('a',encoding='utf8') as log:
        log.write(json.dumps({'at':datetime.datetime.now().astimezone().isoformat(),'name':name,'argv':command,'exit':r.returncode})+'\n')
    (E/(name+'.stderr')).write_bytes(r.stderr)
    if r.returncode:raise RuntimeError(name+': '+r.stderr.decode('utf8',errors='replace')[:300]+' '+r.stdout.decode('utf8',errors='replace')[:300])
    return r.stdout

def focus():
    text=run('focus',['shell','dumpsys','window']).decode('utf8',errors='replace')
    lines=[x.strip() for x in text.splitlines() if 'mCurrentFocus=' in x]
    if len(lines)!=1:raise RuntimeError('ambiguous focus')
    return lines[0]

def layout(tag):
    current=focus()
    if PKG+'/' not in current and 'permissioncontroller' not in current:raise RuntimeError('unexpected foreground '+current)
    target=E/(tag+'.json')
    cmd=['C:/Users/12648/AppData/AndroidCLI/android.exe','--sdk','D:/Android/sdk','layout','--device',SERIAL,'--full','--flat','--output',str(target)]
    result=subprocess.run(cmd,capture_output=True,timeout=60)
    with (E/'commands.jsonl').open('a',encoding='utf8') as log:log.write(json.dumps({'at':datetime.datetime.now().astimezone().isoformat(),'name':tag+'-android-cli-layout','argv':cmd,'exit':result.returncode})+'\n')
    (E/(tag+'-cli.stderr')).write_bytes(result.stderr)
    result.check_returncode()
    windows=json.loads(target.read_text(encoding='utf8'));tree=ET.Element('hierarchy',{'source':'AndroidCLI; original JSON retained'})
    for window in windows:
        if window.get('type')!='APPLICATION':continue
        for n in window.get('content',[]):
            props={k:''.join(c if ord(c)>=32 or c in '\n\r\t' else '\\u'+format(ord(c),'04x') for c in str(n.get(k,''))) for k in ['text','content-desc','class','bounds','resource-id']}
            interactions=n.get('interactions',[]);state=n.get('state',[])
            props.update(clickable=str('CLICKABLE' in interactions).lower(),scrollable=str('SCROLLABLE' in interactions).lower(),focused=str('FOCUSED' in state).lower(),checked=str('CHECKED' in state).lower(),enabled=str('DISABLED' not in state).lower())
            ET.SubElement(tree,'node',props)
    ET.ElementTree(tree).write(E/(tag+'.xml'),encoding='utf-8')
    return tree

def nodes(tree):return list(tree.iter('node'))
def preview(value):
    value=value or ''
    return value if len(value)<=500 else value[:240]+' ... ['+str(len(value))+' chars; full value in XML] ... '+value[-200:]
def labels(tree):return [{'text':preview(n.get('text')),'desc':preview(n.get('content-desc')),'class':n.get('class'),'click':n.get('clickable'),'checked':n.get('checked'),'hint':n.get('hint'),'bounds':n.get('bounds')} for n in nodes(tree) if n.get('text') or n.get('content-desc') or n.get('class')=='android.widget.EditText']

parser=argparse.ArgumentParser();parser.add_argument('action',choices=['install','launch','relaunch','layout','tap','shot','type','scroll','escape','focus-next']);parser.add_argument('tag');parser.add_argument('--label');parser.add_argument('--class-name');parser.add_argument('--text');parser.add_argument('--direction',choices=['up','down']);args=parser.parse_args()
if args.action=='install':
    apk=ROOT/'docs/pi-1.5-handoff/C3-R4/final-v2/pipocket-C3-R4-v2-debug.apk'
    expected='c4e7e9683596b140eb8c998a3e3a2b2f3b711a3d49db97010c05e2b52ec88cc6'
    assert hashlib.sha256(apk.read_bytes()).hexdigest()==expected
    existing=subprocess.run([ADB,'-s',SERIAL,'shell','pm','path',PKG],capture_output=True)
    if existing.stdout.strip():raise RuntimeError('debug package already present; no overwrite')
    result=run(args.tag,['install','--no-streaming',apk],180)
    assert b'Success' in result
    (E/(args.tag+'.stdout')).write_bytes(result)
    actual=run(args.tag+'-path',['shell','pm','path',PKG]).decode().strip().removeprefix('package:')
    installed=WORK/'phone-installed.apk';run(args.tag+'-pull',['pull',actual,installed],180)
    assert hashlib.sha256(installed.read_bytes()).hexdigest()==expected
    (E/'installed.json').write_text(json.dumps({'apkSha256':expected,'installedBaseSha256':expected,'package':PKG,'device':SERIAL},indent=2),encoding='utf8')
    print('installed and pulled SHA matched')
elif args.action in ['launch','relaunch']:
    if args.action=='relaunch':run(args.tag+'-force-stop',['shell','am','force-stop',PKG])
    print(run(args.tag,['shell','am','start','-n',PKG+'/com.pipocket.pipocket.MainActivity']).decode())
elif args.action=='shot':
    current=focus()
    if PKG+'/' not in current and 'permissioncontroller' not in current:raise RuntimeError('unexpected screenshot surface '+current)
    image=run(args.tag,['exec-out','screencap','-p'])
    assert image.startswith(b'\x89PNG\r\n\x1a\n')
    import struct
    size=struct.unpack('>II',image[16:24]);assert size in [(1440,3168),(3168,1440)]
    (E/(args.tag+'.png')).write_bytes(image)
    print(json.dumps({'path':str(E/(args.tag+'.png')),'size':size,'focus':current}))
else:
    tree=layout(args.tag)
    if args.action=='layout':print(json.dumps(labels(tree),ensure_ascii=False,indent=2))
    elif args.action=='escape':
        run(args.tag+'-escape',['shell','input','keyevent','KEYCODE_ESCAPE'])
        print('Escape sent (not Android BACK); reread required')
    elif args.action=='focus-next':
        run(args.tag+'-tab',['shell','input','keyevent','KEYCODE_TAB'])
        print('Tab sent; reread required')
    elif args.action=='scroll':
        import re
        found=[n for n in nodes(tree) if n.get('scrollable')=='true']
        assert len(found)==1 and args.direction is not None
        x1,y1,x2,y2=map(int,re.findall(r'\d+',found[0].get('bounds')))
        start,end=(y2-180,y1+180) if args.direction=='down' else (y1+180,y2-180)
        run(args.tag+'-swipe',['shell','input','swipe',(x1+x2)//2,start,(x1+x2)//2,end,700])
        print('scroll sent; reread required')
    else:
        found=[n for n in nodes(tree) if (args.class_name is None or n.get('class')==args.class_name) and (args.label is None or args.label in [n.get('text'),n.get('content-desc')])]
        found=[n for n in found if n.get('clickable')=='true' or args.action=='type']
        if len(found)!=1:raise RuntimeError('target not unique: '+str(len(found)))
        node=found[0]
        if args.action=='tap':
            import re
            x1,y1,x2,y2=map(int,re.findall(r'\d+',node.get('bounds','')))
            run(args.tag+'-tap',['shell','input','tap',(x1+x2)//2,(y1+y2)//2])
        else:
            assert node.get('focused')=='true' and args.text is not None
            run(args.tag+'-type',['shell','input','text',args.text.replace(' ','%s')])
        print('action sent; reread required')

import argparse, hashlib, json, re, struct, subprocess, time
from pathlib import Path

OUT = Path(__file__).resolve().parent
LOG = OUT/'tablet'
LOG.mkdir(exist_ok=True)
ADB = ['D:/Android/sdk/platform-tools/adb.exe', '-s', '02888C1205441540']
ANDROID = 'C:/Users/12648/AppData/AndroidCLI/android.exe'
PKG = 'com.pipocket.pipoc.debug'
FORMAL = 'com.pipocket.pipoc'
APK = OUT.parent/'C3-R4/final-v2/pipocket-C3-R4-v2-debug.apk'

def call(name, args, timeout=60):
    result = subprocess.run(args, capture_output=True, timeout=timeout)
    (LOG/(name+'.stdout')).write_bytes(result.stdout)
    (LOG/(name+'.stderr')).write_bytes(result.stderr)
    with (LOG/'commands.jsonl').open('a',encoding='utf-8') as file:
        file.write(json.dumps({'at':time.time(),'name':name,'argv':args,'cwd':str(Path.cwd()),'exit':result.returncode})+'\n')
    if result.returncode:
        raise RuntimeError(name+': '+result.stdout.decode('utf-8','replace')+result.stderr.decode('utf-8','replace'))
    return result.stdout

def adb(name, args, timeout=60):
    return call(name,[*ADB,*args],timeout)

def focus(label, package):
    data = adb(label+'-focus',['shell','dumpsys','window']).decode('utf-8','replace')
    line = next(line.strip() for line in data.splitlines() if 'mCurrentFocus=' in line)
    assert package+'/' in line, line
    return line

def layout(label, package):
    focus(label,package)
    data = adb(label+'-dimension',['exec-out','screencap','-p'])
    assert data[:8] == b'\x89PNG\r\n\x1a\n'
    assert struct.unpack('>II',data[16:24]) in [(3200,2136),(2136,3200)]
    path = LOG/(label+'.json')
    call(label+'-layout',[ANDROID,'layout','--device',ADB[-1],'--full',*(['--no-idle'] if args.no_idle else []),'--output',str(path)])
    nodes=[]
    def walk(value):
        if isinstance(value,list):
            for item in value: walk(item)
        elif isinstance(value,dict):
            nodes.append(value)
            for key in ['children','content']: walk(value.get(key,[]))
    walk(json.loads(path.read_text(encoding='utf-8')))
    return nodes

parser=argparse.ArgumentParser()
parser.add_argument('action',choices=['install','shot','tap','type','dump'])
parser.add_argument('label')
parser.add_argument('--package',default=PKG)
parser.add_argument('--match')
parser.add_argument('--prefix',action='store_true')
parser.add_argument('--class-name')
parser.add_argument('--index',type=int)
parser.add_argument('--trailing',action='store_true')
parser.add_argument('--text')
parser.add_argument('--replace',action='store_true')
parser.add_argument('--expect')
parser.add_argument('--field-expect')
parser.add_argument('--local-probe',action='store_true')
parser.add_argument('--no-idle',action='store_true')
args=parser.parse_args()
if args.action=='install':
    focus(args.label,FORMAL)
    packages=adb(args.label+'-packages',['shell','pm','list','packages','com.pipocket']).decode()
    assert 'package:'+PKG+'\n' not in packages
    formal_path=adb(args.label+'-formal-path',['shell','pm','path',FORMAL]).decode().strip().removeprefix('package:')
    formal_sha=adb(args.label+'-formal-sha',['shell','sha256sum',formal_path]).decode().split()[0]
    ime=adb(args.label+'-ime',['shell','settings','get','secure','default_input_method']).decode().strip()
    expected=json.loads((APK.parent/'apk-binding.json').read_text(encoding='utf-8'))['sha256']
    assert hashlib.sha256(APK.read_bytes()).hexdigest()==expected
    (LOG/'BASELINE.json').write_text(json.dumps({'formalPackage':FORMAL,'formalPath':formal_path,'formalSha256':formal_sha,
        'ime':ime,'debugPresent':False,'candidateApk':str(APK),'candidateSha256':expected,'userAuthorizedRetry':True},indent=2),encoding='utf-8')
    print(adb(args.label+'-install',['install','--no-streaming',str(APK)],180).decode(),flush=True)
    adb(args.label+'-launch',['shell','am','start','-n',PKG+'/com.pipocket.pipocket.MainActivity'])
else:
    nodes=layout(args.label,args.package)
    if args.action=='shot':
        shot=LOG/(args.label+'.png')
        call(args.label+'-screen',[ANDROID,'screen','capture','--device',ADB[-1],'-o',str(shot)])
        data=shot.read_bytes()
        dimensions=struct.unpack('>II',data[16:24])
        assert dimensions in [(3200,2136),(2136,3200)]
        (LOG/(args.label+'-screen.json')).write_text(json.dumps({'size':dimensions,'package':args.package,'sha256':hashlib.sha256(data).hexdigest()}),encoding='utf-8')
        for node in nodes:
            if node.get('class') in ['android.widget.EditText','android.widget.Button'] or (node.get('class')=='android.view.View' and node.get('content-desc')):
                print(json.dumps({k:v for k,v in node.items() if k!='children'},ensure_ascii=False))
    elif args.action=='tap':
        if args.local_probe:
            assert args.match=='发送'
            assert [n.get('text','') for n in nodes if n.get('class')=='android.widget.EditText']==['probe-C4-web-run']
            assert any(n.get('content-desc')=='openai · probe-c4-r2-model' for n in nodes)
            config=json.loads(adb(args.label+'-route',['exec-out','run-as',PKG,'cat','files/pihome/models.json']))
            assert config['probeC4R2Sentinel']['marker']=='C4-R2-BASEURL-731'
            assert config['providers']['openai']['baseUrl']=='http://127.0.0.1:18745/v1'
            assert next(m for m in config['providers']['openai']['models'] if m['id']=='probe-c4-r2-model')
            assert 'tcp:18745 tcp:18745' in adb(args.label+'-reverse',['reverse','--list']).decode()
        if args.field_expect is not None:
            assert [n.get('text','') for n in nodes if n.get('class')=='android.widget.EditText'][-1]==args.field_expect
        if args.expect is not None:
            assert args.expect.startswith('/')
            assert [n.get('text','') for n in nodes if n.get('class')=='android.widget.EditText']==[args.expect]
        candidates=[n for n in nodes if n.get('class')==args.class_name] if args.class_name else [n for n in nodes if any((n.get(k,'').startswith(args.match) if args.prefix else n.get(k)==args.match) for k in ['text','content-desc'])]
        if args.index is not None:candidates=[candidates[args.index]]
        assert len(candidates)==1,candidates
        node=candidates[0]
        assert 'CLICKABLE' in node.get('interactions',[]) or node.get('clickable') in [True,'true']
        x1,y1,x2,y2=map(int,re.findall(r'\d+',node['bounds']))
        x=x2-100 if args.trailing else (x1+x2)//2
        adb(args.label+'-tap',['shell','input','tap',str(x),str((y1+y2)//2)])
        print('TAPPED',node.get('content-desc',node.get('text','')),node['bounds'])
    elif args.action=='type':
        assert args.text is not None
        assert not any(char in args.text for char in ['$',"'",'"','&',';','`','!','(',')'])
        candidates=[n for n in nodes if n.get('class')=='android.widget.EditText' and ('FOCUSED' in n.get('state',[]) or n.get('focused') in [True,'true'])]
        assert len(candidates)==1,candidates
        if args.replace:
            adb(args.label+'-end',['shell','input','keyevent','123'])
            adb(args.label+'-delete',['shell','input','keyevent',*(['67']*(len(candidates[0].get('text',''))+20))])
        if args.text:adb(args.label+'-text',['shell','input','text',args.text.replace(' ','%s')])
        print('TYPED',args.text)
    elif args.action=='dump':
        for node in nodes:
            if node.get('class') in ['android.widget.EditText','android.widget.Button'] or (node.get('class')=='android.view.View' and node.get('content-desc')):
                print(json.dumps({k:v for k,v in node.items() if k!='children'},ensure_ascii=False))

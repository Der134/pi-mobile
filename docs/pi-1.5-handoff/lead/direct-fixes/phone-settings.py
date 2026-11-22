from pathlib import Path
import datetime,json,re,subprocess,sys,xml.etree.ElementTree as E
base=Path(__file__).resolve().parent;out=base/'phone'
adb='D:/Android/sdk/platform-tools/adb.exe';serial='3B1647011PA00000';pkg='com.pipocket.pipoc.debug'
def ui(tag):
    subprocess.run([sys.executable,'-X','utf8',str(base/'phone.py'),'layout',tag],capture_output=True,check=True)
    return list(E.parse(out/(tag+'.xml')).iter('node'))
def input_(tag,args):
    cmd=[adb,'-s',serial,'shell','input',*map(str,args)]
    p=subprocess.run(cmd,capture_output=True,timeout=30)
    with (out/'commands.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps({'at':datetime.datetime.now().astimezone().isoformat(),'name':tag,'argv':cmd,'exit':p.returncode})+'\n')
    p.check_returncode()
results=[]
for label in ['自动压缩','自动重试']:
    for i in range(25):
        tag='disable-'+label+'-'+str(i);nodes=ui(tag)
        switches=[n for n in nodes if n.get('class')=='android.widget.Switch']
        (out/(tag+'-switches.json')).write_text(json.dumps([n.attrib for n in switches],ensure_ascii=False,indent=2),encoding='utf8')
        matches=[n for n in switches if label in n.get('content-desc','')]
        if len(matches)>1:raise RuntimeError('ambiguous '+label)
        if matches:
            node=matches[0];assert node.get('checked') in ['true','false']
            prior=node.get('checked')
            if prior=='true':
                node=[n for n in ui(tag+'-before') if n.get('class')=='android.widget.Switch' and label in n.get('content-desc','')][0]
                assert node.get('checked')=='true' and node.get('clickable')=='true'
                x,y,x2,y2=map(int,re.findall(r'\d+',node.get('bounds')))
                input_(tag+'-tap',['tap',(x+x2)//2,(y+y2)//2])
            found=[n for n in ui(tag+'-after') if n.get('class')=='android.widget.Switch' and label in n.get('content-desc','')]
            assert len(found)==1 and found[0].get('checked')=='false'
            results.append({'label':label,'before':prior,'after':'false'});break
        scroll=[n for n in nodes if n.get('scrollable')=='true'];assert len(scroll)==1
        x,y,x2,y2=map(int,re.findall(r'\d+',scroll[0].get('bounds')))
        input_(tag+'-swipe',['swipe',(x+x2)//2,y2-200,(x+x2)//2,y+400,450])
    else:raise RuntimeError('not found '+label)
p=subprocess.run([adb,'-s',serial,'exec-out','run-as',pkg,'cat','files/pihome/settings.json'],capture_output=True,check=True)
cfg=json.loads(p.stdout);state={'compactionEnabled':(cfg.get('compaction') or {}).get('enabled'),'retryEnabled':(cfg.get('retry') or {}).get('enabled')}
assert state=={'compactionEnabled':False,'retryEnabled':False}
(out/'settings-state.json').write_text(json.dumps({'switches':results,'persisted':state},ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(state))

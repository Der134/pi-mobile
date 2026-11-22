from pathlib import Path
import datetime,json,subprocess,sys,xml.etree.ElementTree as E
base=Path(__file__).resolve().parent;out=base/'phone';mode=sys.argv[1]
assert mode in ['large','success','error','abort']
adb='D:/Android/sdk/platform-tools/adb.exe';serial='3B1647011PA00000'
def call(tag,args):
    cmd=[adb,'-s',serial,*map(str,args)];p=subprocess.run(cmd,capture_output=True,timeout=30)
    with (out/'commands.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps({'at':datetime.datetime.now().astimezone().isoformat(),'name':tag,'argv':cmd,'exit':p.returncode})+'\n')
    p.check_returncode();return p.stdout
baseline=out/'ime-baseline.txt'
if not baseline.exists():baseline.write_bytes(call('ime-baseline',['shell','settings','get','secure','default_input_method']))
call('ime-gboard',['shell','ime','set','com.google.android.inputmethod.latin/com.android.inputmethod.latin.LatinIME'])
subprocess.run([sys.executable,'-X','utf8',str(base/'phone.py'),'tap','input-focus-'+mode,'--class-name','android.widget.EditText'],check=True)
subprocess.run([sys.executable,'-X','utf8',str(base/'phone.py'),'layout','input-before-clear-'+mode],capture_output=True,check=True)
existing=[n for n in E.parse(out/('input-before-clear-'+mode+'.xml')).iter('node') if n.get('class')=='android.widget.EditText']
assert len(existing)==1 and existing[0].get('focused')=='true'
prior=existing[0].get('text','');assert len(prior)<100
call('input-end',['shell','input','keyevent','KEYCODE_MOVE_END'])
if prior:call('input-clear',['shell','input','keyevent',*(['KEYCODE_DEL']*len(prior))])
subprocess.run([sys.executable,'-X','utf8',str(base/'phone.py'),'layout','input-cleared-'+mode],capture_output=True,check=True)
assert [n for n in E.parse(out/('input-cleared-'+mode+'.xml')).iter('node') if n.get('class')=='android.widget.EditText'][0].get('text','')==''
for args in [['keycombination','KEYCODE_SHIFT_LEFT','KEYCODE_C'],['keyevent','KEYCODE_1'],['keycombination','KEYCODE_SHIFT_LEFT','KEYCODE_R'],['keyevent','KEYCODE_2','KEYCODE_SPACE']]:
    call('input-'+mode,['shell','input',*args])
call('input-mode',['shell','input','text',mode+'%s'])
tag='exact-prompt-'+mode
subprocess.run([sys.executable,'-X','utf8',str(base/'phone.py'),'layout',tag],capture_output=True,check=True)
nodes=[n for n in E.parse(out/(tag+'.xml')).iter('node') if n.get('class')=='android.widget.EditText']
assert len(nodes)==1
actual=nodes[0].get('text','')
(out/(tag+'.txt')).write_text(actual,encoding='utf8')
assert actual.strip()=='C1R2 '+mode,repr(actual)
print('Exact local-faux prompt verified; not yet sent')

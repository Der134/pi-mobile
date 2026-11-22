import subprocess,pathlib,xml.etree.ElementTree as ET,re,struct,json,datetime,sys
adb=r'D:\Android\sdk\platform-tools\adb.exe'; serial='3B1647011PA00000';out=pathlib.Path(sys.argv[1]).resolve()
def run(*args):return subprocess.run([adb,'-s',serial,*args],capture_output=True,check=True)
f=run('shell','dumpsys','window').stdout.decode(errors='replace');focus=[x.strip() for x in f.splitlines() if 'mCurrentFocus=' in x];assert focus and 'com.android.permissioncontroller' in focus[0]
p=run('exec-out','screencap','-p').stdout;assert p[:8]==b'\x89PNG\r\n\x1a\n';w,h=struct.unpack('>II',p[16:24]);assert (w,h) in [(1440,3168),(3168,1440)]
remote='/data/local/tmp/probe-c3r4-notification.xml';run('shell','uiautomator','dump',remote);xml=run('exec-out','cat',remote).stdout;run('shell','rm','-f',remote);(out/'permission-before-click.xml').write_bytes(xml);(out/'permission-before-click.png').write_bytes(p)
nodes=list(ET.fromstring(xml).iter('node'));assert any('允许“PiPocket”向你发送通知' in n.attrib.get('text','') for n in nodes)
buttons=[n for n in nodes if n.attrib.get('text')=='允许' and n.attrib.get('clickable')=='true'];assert len(buttons)==1
b=list(map(int,re.findall(r'\d+',buttons[0].attrib['bounds'])));r=run('shell','input','tap',str((b[0]+b[2])//2),str((b[1]+b[3])//2));(out/'permission-click.json').write_text(json.dumps({'at':datetime.datetime.now().astimezone().isoformat(),'focus':focus[0],'screen':[w,h],'button':buttons[0].attrib,'exit':r.returncode},ensure_ascii=False,indent=2),encoding='utf8');print('notification permission clicked')

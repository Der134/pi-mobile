import subprocess,pathlib,xml.etree.ElementTree as ET,re,struct,json,datetime,sys
adb=r'D:\Android\sdk\platform-tools\adb.exe';out=pathlib.Path(sys.argv[1]).resolve();base=[adb,'-s','3B1647011PA00000']
def run(*a):return subprocess.run([*base,*a],capture_output=True,check=True)
f=run('shell','dumpsys','window').stdout.decode(errors='replace');focus=[x.strip() for x in f.splitlines() if 'mCurrentFocus' in x];assert focus and 'com.oplus.appdetail' in focus[0]
p=run('exec-out','screencap','-p').stdout;assert p[:8]==b'\x89PNG\r\n\x1a\n';w,h=struct.unpack('>II',p[16:24]);assert (w,h) in [(1440,3168),(3168,1440)];(out/'install-before-click.png').write_bytes(p)
r='/data/local/tmp/probe-c3r4-install.xml';run('shell','uiautomator','dump',r);x=run('exec-out','cat',r).stdout;run('shell','rm','-f',r);(out/'install-before-click.xml').write_bytes(x)
nodes=list(ET.fromstring(x).iter('node'));assert any(n.attrib.get('text')=='PiPocket' for n in nodes);assert any(n.attrib.get('text')=='版本号 1.4.4-debug' for n in nodes)
buttons=[n for n in nodes if n.attrib.get('text')=='继续安装' and n.attrib.get('clickable')=='true'];assert len(buttons)==1
b=list(map(int,re.findall(r'\d+',buttons[0].attrib['bounds'])));ret=run('shell','input','tap',str((b[0]+b[2])//2),str((b[1]+b[3])//2));(out/'install-click.json').write_text(json.dumps({'at':datetime.datetime.now().astimezone().isoformat(),'focus':focus[0],'screen':[w,h],'button':buttons[0].attrib,'exit':ret.returncode},ensure_ascii=False,indent=2),encoding='utf8');print('continue install clicked')

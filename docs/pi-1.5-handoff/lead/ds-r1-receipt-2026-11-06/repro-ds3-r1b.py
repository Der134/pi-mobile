"""Controlled in-memory counterexamples, reconstructed exact delivered post-images."""
from pathlib import Path
import re, zipfile, json, hashlib, sys, importlib.abc, importlib.util
from types import SimpleNamespace as S
sys.dont_write_bytecode = True
R = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R1b')
Z = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/DS3/candidate-script-source.zip')
assert hashlib.sha256(Z.read_bytes()).hexdigest() == '37aeed0d5450afa9d41016414a1586eb6eee902303083c464e884253391356fd'
with zipfile.ZipFile(Z) as z:
    fs = {n:z.read(n) for n in z.namelist() if not n.endswith('/')}
for patch in sorted((R/'patches').glob('*.patch')):
    lines = patch.read_bytes().decode('utf-8').splitlines(keepends=True)
    i = 0
    while i < len(lines):
        if not lines[i].startswith('--- '):
            i += 1
            continue
        old,new = lines[i][4:].strip(),lines[i+1][4:].strip()
        i += 2
        src = old[2:] if old.startswith('a/') else old
        dst = new[2:] if new.startswith('b/') else new
        orig = fs.get(src,b'').decode('utf-8').splitlines(keepends=True)
        out,pos = [],0
        while i < len(lines) and not lines[i].startswith(('diff --git ','--- ')):
            m = re.match(r'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@',lines[i])
            if not m:
                i += 1
                continue
            start = max(0,int(m.group(1))-1)
            out += orig[pos:start]
            pos,i = start,i+1
            while i < len(lines) and not lines[i].startswith(('@@ ','diff --git ','--- ')):
                line = lines[i]
                if line.startswith(' '):
                    assert orig[pos].rstrip('\r\n') == line[1:].rstrip('\r\n')
                    out.append(orig[pos]); pos += 1
                elif line.startswith('-'):
                    assert orig[pos].rstrip('\r\n') == line[1:].rstrip('\r\n')
                    pos += 1
                elif line.startswith('+'):
                    out.append(line[1:])
                elif not line.startswith('\\ No newline'):
                    break
                i += 1
        out += orig[pos:]
        fs[dst] = ''.join(out).encode('utf-8')
manifest = json.loads((R/'checks/post-image.json').read_text(encoding='utf-8'))
assert len(fs) == len(manifest['files']) == 51
assert all(hashlib.sha256(fs[f]).hexdigest() == v['sha256'] for f,v in manifest['files'].items())
class MemoryModules(importlib.abc.MetaPathFinder,importlib.abc.Loader):
    def find_spec(self,fullname,path=None,target=None):
        f = 'tools/'+fullname.replace('.','/')+'.py'
        p = 'tools/'+fullname.replace('.','/')+'/__init__.py'
        if f in fs: return importlib.util.spec_from_loader(fullname,self,is_package=False)
        if p in fs: return importlib.util.spec_from_loader(fullname,self,is_package=True)
    def create_module(self,spec): return None
    def exec_module(self,module):
        suffix = '/__init__.py' if module.__spec__.submodule_search_locations is not None else '.py'
        f = 'tools/'+module.__name__.replace('.','/')+suffix
        module.__file__ = '<memory>/'+f
        exec(compile(fs[f],module.__file__,'exec'),module.__dict__)
sys.meta_path.insert(0,MemoryModules())
from ds3r1 import layout as L, expectations as E
from ds3r1.lifecycle_extra import CaseE
cards = [L.Card(None,None,'error',1,'unrelated error '+x,'unrelated-'+x) for x in 'ABC']
snap = S(cards=cards,stop_visible=False,page=lambda:'chat',find_assistant_final=lambda text:[],card_hashes=lambda:{c.sha for c in cards})
binding = {'toolCalls':[{'id':'tool-'+x,'name':'c1_multi','arguments':{'label':'WRONG','mode':'success'}} for x in 'ABC'],
           'toolResults':[],'roundId':'case-c-interrupt-r01'}
disconnect = {'deliberateDisconnect':True,'responseEndsDone':False,'responseBytes':10,'responseSha256':'a'*64}
v = E.verify_disconnect_round(snap,[],binding,disconnect,{'consecutive':3,'cardHashes':sorted(snap.card_hashes())},round_info={'roundId':'case-c-interrupt-r01'})
assert v.status == 'PASS'
print('DISCONNECT_UNKNOWN_TO_PASS',v.status,v.reasons)
pkg = 'own.debug'
stage = {'engine':'old','page':'chat'}
def stat(pid,ppid,start):
    return f'{pid} (proc) '+' '.join(['S',str(ppid)]+['0']*17+[str(start)])
def adb(tag,tail,**kwargs):
    if tail[1] == 'ps':
        text = 'PID PPID NAME ARGS\n100 1 own.debug own.debug\n200 1 libnode.so /data/data/own.debug/files/libnode.so cli.js\n'
        if stage['engine'] == 'new':
            text += '201 100 libnode.so /data/data/own.debug/files/libnode.so cli.js\n'
    elif tail[-1].endswith('/cmdline'): text = pkg+'\x00'
    elif '/201/' in tail[-1]: text = stat(201,100,30)
    else: text = stat(100,1,10)
    return S(exit=0,timed_out=False,text=lambda:text)
def screen(*args):
    text = L.ENGINE_STOPPED_TEXT if stage['engine']=='stopped' else L.ENGINE_RUNNING_TEXT
    return S(page=lambda:stage['page'],stop_visible=False,all_texts=[text],message_descs=[],to_dict=lambda:{'text':text})
def nav(tag,label): stage['page'] = 'engine' if label == L.ENGINE_NAV else 'chat'
def action(tag,label): stage['engine'] = 'stopped' if label == L.ENGINE_STOP else 'new'
dev = S(package=pkg,_adb=adb,_write=lambda *args:None,snapshot=screen,tap_nav=nav,tap_engine_action=action,sleep=lambda *args:None)
case = object.__new__(CaseE)
case.cfg,case.device,case._save = {},dev,lambda:None
case.run_state = {'engineBefore':{'pid':200,'ppid':100,'startTime':20},'roundOne':{'process':{'app':{'pid':100}}}}
result = case.e_cycle()
assert result['stopped'] and result['oldPid']==200
print('E_CYCLE_OLD_PID_STILL_ALIVE',result)
ps = case.run_state['engineStopped']['process']
print('STOPPED_SNAPSHOT',ps['known'],ps['engine'],ps['decoyRejected'])

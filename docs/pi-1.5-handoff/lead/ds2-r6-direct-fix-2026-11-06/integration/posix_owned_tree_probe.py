import json, os, pathlib, signal, subprocess, sys, time, uuid

BASE=pathlib.Path('/mnt/d/PiAndroidTemp/workspaces/codex-integration-58e79cf5bd8447fa')
OUT=pathlib.Path('/mnt/f/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/integration')
def proc(pid):
    try:
        text=pathlib.Path(f'/proc/{pid}/stat').read_text()
        cols=text[text.rfind(')')+2:].split()
        return {'pid':pid,'state':cols[0],'ppid':int(cols[1]),'pgrp':int(cols[2]),'session':int(cols[3]),'starttime':int(cols[19])}
    except (FileNotFoundError,ProcessLookupError): return None
def wait(predicate,seconds=8):
    end=time.monotonic()+seconds
    while not predicate():
        if time.monotonic()>end: raise TimeoutError('probe deadline')
        time.sleep(.04)
def worker(root,detached,inherit):
    kwargs={'start_new_session': detached}
    if not inherit: kwargs.update(stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,stdin=subprocess.DEVNULL)
    child=subprocess.Popen([sys.executable,__file__,'child',str(root)],**kwargs)
    (root/'parent.json').write_text(json.dumps({'pid':os.getpid(),'child':child.pid}))
    while True: time.sleep(10)
def child(root):
    (root/'child.json').write_text(json.dumps(proc(os.getpid())))
    beat=root/'heartbeat'
    while not (root/'release').exists():
        with beat.open('a') as f: f.write('.')
        time.sleep(.08)
    (root/'done').write_text('released')
def alive(identity):
    now=proc(identity['pid'])
    return bool(now and now['starttime']==identity['starttime'] and now['state']!='Z')
def group_members(group):
    result=[]
    for e in pathlib.Path('/proc').iterdir():
        if e.name.isdecimal():
            item=proc(int(e.name))
            if item and item['pgrp']==group and item['state']!='Z': result.append(item['pid'])
    return sorted(result)
def scenario(kind):
    detached=kind=='detached'; inherit=kind=='inherited-pipe'; group=kind=='group-stop'
    root=BASE/('posix-probe-'+uuid.uuid4().hex[:12]); root.mkdir()
    parent=subprocess.Popen([sys.executable,__file__,'worker',str(root),str(int(detached)),str(int(inherit))],
                            start_new_session=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    try:
        wait(lambda:(root/'parent.json').exists() and (root/'child.json').exists() and (root/'heartbeat').exists())
        ids=json.loads((root/'parent.json').read_text()); parent_id=proc(parent.pid); child_id=json.loads((root/'child.json').read_text())
        assert ids['pid']==parent.pid and ids['child']==child_id['pid'] and child_id['ppid']==parent.pid
        assert parent_id['pgrp']==parent.pid and parent_id['session']==parent.pid
        before=(root/'heartbeat').stat().st_size
        if group:
            assert not detached and child_id['pgrp']==parent.pid
            members=group_members(parent.pid)
            assert members==sorted([parent.pid,child_id['pid']]),members
            current=proc(parent.pid)
            assert current and current['starttime']==parent_id['starttime'] and current['pgrp']==parent.pid and alive(child_id)
            os.killpg(parent.pid,signal.SIGTERM)
        else: parent.terminate()
        exit_code=parent.wait(timeout=3)
        time.sleep(.5)
        after=(root/'heartbeat').stat().st_size
        is_alive=alive(child_id)
        if group: assert not is_alive
        else: assert is_alive and after>before
        if detached: assert child_id['pgrp']!=parent.pid
        result={'case':kind,'parentBefore':parent_id,'childBefore':child_id,'parentExit':exit_code,'afterStopChild':proc(child_id['pid']),'heartbeatBefore':before,'heartbeatAfter':after,'childAliveAfterParentStop':is_alive,'groupMembersBefore':members if group else None}
        (root/'release').write_text('done')
        if is_alive: wait(lambda:(root/'done').exists() or not alive(child_id))
        wait(lambda:not alive(child_id))
        result['childConfirmedNotRunning']=not alive(child_id)
        result['caseDirectory']=str(root)
        return result
    finally:
        (root/'release').touch(exist_ok=True)
        if parent.poll() is None: parent.terminate(); parent.wait(timeout=3)
        parent.stdout.close(); parent.stderr.close()
if __name__=='__main__':
    if len(sys.argv)>1:
        if sys.argv[1]=='worker': worker(pathlib.Path(sys.argv[2]),sys.argv[3]=='1',sys.argv[4]=='1')
        if sys.argv[1]=='child': child(pathlib.Path(sys.argv[2]))
    else:
        assert os.environ['TMPDIR']=='/mnt/d/PiAndroidTemp/temp'
        results=[scenario(x) for x in ['inherited-pipe','closed-pipe','group-stop','detached']]
        (OUT/'POSIX-OWNED-TREE.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
        print(json.dumps(results,indent=2))

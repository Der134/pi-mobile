#!/usr/bin/env python3
"""Explicitly deploy one owned debug-package Node probe and observe it externally.

Never runs at import. Does not stop or kill any device process. An external timeout
ends observation and preserves snapshots; the owner must review any later cleanup.
"""
import argparse,hashlib,importlib.util,json,os,re,shlex,subprocess,time,uuid,zipfile
from pathlib import Path

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('prep',HERE/'device_prepare_v2.py')
prep=importlib.util.module_from_spec(spec);spec.loader.exec_module(prep)
FIXTURE=HERE.parent/'fixtures/node-spawn-probe.cjs'
FIXTURE_SHA='3667d8f7cd6f26469bf7633b8acbb8ed1bd0ba93b9e2dd90e9085016106e0cf4'
ABI={'arm64':('arm64','arm64-v8a'),'x86_64':('x86_64','x86_64')}


def artifact_identity(path,expected,abi):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    if h.hexdigest()!=expected:raise ValueError('local APK hash mismatch')
    with zipfile.ZipFile(path) as z:
        name='lib/'+ABI[abi][1]+'/libnode.so'
        info=z.getinfo(name)
        if info.file_size>256*1024*1024:raise ValueError('native member too large')
        h=hashlib.sha256()
        with z.open(info) as f:
            for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()


def exclusive_output(path):
    base=Path(os.environ['PI_ANDROID_WORKSPACE_ROOT']).resolve(strict=True)
    path=Path(path); parent=path.parent.resolve(strict=True)
    if not parent.is_relative_to(base) or not re.fullmatch(r'[A-Za-z0-9_-]+',path.name):raise ValueError('output must be owned D workspace child')
    path.mkdir()
    return path


def write_once(path,data):
    with Path(path).open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
    if Path(path).read_bytes()!=data:raise IOError('readback mismatch')


def process_snapshot(adb,pkg,pid,starttime,uid,private_root,nonce):
    if not isinstance(pid,int) or pid<=0 or not str(starttime).isdigit():raise ValueError('invalid probe process identity')
    def get(path):return adb.run('exec-out','run-as',pkg,'cat',path)
    stat=get('/proc/%d/stat'%pid).decode('utf8','strict');end=stat.rfind(')')
    fields=stat[end+2:].split() if end>=0 else []
    if not stat.startswith(str(pid)+' ') or len(fields)<20 or fields[19]!=str(starttime):raise RuntimeError('probe process generation mismatch')
    status=get('/proc/%d/status'%pid).decode('utf8','strict');match=re.search(r'^Uid:\s+(\d+)',status,re.M)
    if not match or int(match.group(1))!=uid:raise RuntimeError('probe process UID mismatch')
    cmd=get('/proc/%d/cmdline'%pid)
    if (private_root+'/probe.cjs').encode() not in cmd or nonce.encode() not in cmd:raise RuntimeError('probe command identity mismatch')
    text=prep.remote(adb,'ps -A -o UID,PID,PPID,ARGS')
    rows=text.splitlines()
    if not rows or not re.search(r'UID\s+PID\s+PPID\s+ARGS',rows[0]):raise RuntimeError('invalid process table')
    children=[]
    for row in rows[1:]:
        parts=row.split(None,3)
        if len(parts)!=4:raise RuntimeError('incomplete process table')
        owner,child,parent,args=parts
        if prep.uid_number(owner)==uid and parent==str(pid):
            if not child.isdecimal():raise RuntimeError('invalid child PID')
            childstat=get('/proc/'+child+'/stat').decode('utf8','strict');end=childstat.rfind(')')
            parts2=childstat[end+2:].split() if end>=0 else []
            if len(parts2)<20:raise RuntimeError('incomplete child stat')
            children.append({'pid':int(child),'ppid':pid,'starttime':parts2[19],'args_sha256':prep.sha(args.encode())})
    return {'pid':pid,'uid':uid,'starttime':str(starttime),'cmdline_sha256':prep.sha(cmd),'children':children}


def classify_run(rows, launcher_exit, process_verified):
    if launcher_exit is not None and launcher_exit != 0:
        return {'verdict':'FAILED','reason':'launcher-exit-nonzero'}
    if not rows:
        return {'verdict':'INCOMPLETE','reason':'no-first-event'}
    if [x.get('seq') for x in rows] != list(range(1,len(rows)+1)):
        return {'verdict':'FAILED','reason':'event-sequence-invalid'}
    loaded=[x for x in rows if x.get('type')=='loaded']
    before=[x for x in rows if x.get('type')=='before_spawn']
    after=[x for x in rows if x.get('type')=='after_spawn']
    exits=[x for x in rows if x.get('type')=='child_exit']
    ends=[x for x in rows if x.get('type')=='probe_end']
    if any(x.get('type') in ('spawn_threw','child_error') for x in rows):
        return {'verdict':'FAILED','reason':'spawn-or-child-error'}
    if not (len(loaded)==len(before)==len(after)==len(exits)==len(ends)==1):
        return {'verdict':'INCOMPLETE','reason':'missing-or-duplicate-terminal'}
    if not (loaded[0]['seq']<before[0]['seq']<after[0]['seq']<exits[0]['seq'] and
            after[0].get('childPid')==exits[0].get('childPid') and exits[0].get('code')==0 and
            any(x.get('type')=='heartbeat' and x['seq']<before[0]['seq'] for x in rows) and
            any(x.get('type')=='heartbeat' and x['seq']>after[0]['seq'] for x in rows)):
        return {'verdict':'FAILED','reason':'spawn-order-child-or-heartbeat-invalid'}
    if launcher_exit is None or not process_verified:
        return {'verdict':'INCOMPLETE','reason':'launcher-or-process-identity-unverified'}
    return {'verdict':'COMPLETE','reason':'controlled-probe-completed'}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for x in ('adb','serial','package','apk','apk-sha256','abi','out'):p.add_argument('--'+x,required=True)
    p.add_argument('--observe-seconds',type=int,default=20)
    a=p.parse_args()
    if a.abi not in ABI or not 5<=a.observe_seconds<=120:raise ValueError('invalid ABI or observation period')
    fake_workspace='/storage/emulated/0/Android/data/'+a.package+'/files/ds2-probe-'+'0'*32
    prep.check_inputs(a.serial,a.package,a.apk_sha256,fake_workspace)
    script=prep.source_bytes(FIXTURE,FIXTURE_SHA)
    lib_sha=artifact_identity(a.apk,a.apk_sha256,a.abi)
    out=exclusive_output(a.out)
    adb=prep.Adb(a.adb,a.serial)
    binding=prep.validate_device(adb,a.package,a.apk_sha256)
    appdir=binding['apk_path'].rsplit('/',1)[0]
    lib=appdir+'/lib/'+ABI[a.abi][0]+'/libnode.so'
    if not re.fullmatch(r'/data/app/[A-Za-z0-9_./+~=-]+/lib/(?:arm64|x86_64)/libnode\.so',lib):raise ValueError('unsafe native path')
    got=prep.run_as(adb,a.package,'sha256sum '+lib).split()
    if not got or got[0]!=lib_sha:raise RuntimeError('device native binary hash mismatch')
    nonce=uuid.uuid4().hex
    probe='files/ds2-node-probe-'+nonce
    if prep.remote_state(adb,a.package,probe)!='ABSENT':raise RuntimeError('probe root exists')
    prep.run_as(adb,a.package,'mkdir '+probe)
    private_root=prep.run_as(adb,a.package,'readlink -f '+probe)
    private_parent=prep.run_as(adb,a.package,'readlink -f files')
    if not private_parent.startswith('/data/') or not private_parent.endswith('/'+a.package+'/files') or private_root!=private_parent+'/ds2-node-probe-'+nonce:
        raise RuntimeError('probe root realpath mismatch')
    node_libs=prep.run_as(adb,a.package,'readlink -f files/node_libs')
    if node_libs!=private_parent+'/node_libs':raise RuntimeError('managed node_libs realpath mismatch')
    libz=prep.run_as(adb,a.package,'sha256sum '+node_libs+'/libz.so.1').split()
    if not libz or not re.fullmatch(r'[a-f0-9]{64}',libz[0]):raise RuntimeError('managed libz unavailable')
    probe_js=probe+'/probe.cjs';prep.exclusive_write(adb,a.package,probe_js,script)
    metadata={'serial':a.serial,'package':a.package,'apk_sha256':a.apk_sha256,'libnode_sha256':lib_sha,
              'libnode_path':lib,'node_libs':node_libs,'libz_sha256':libz[0],
              'fixture_sha256':FIXTURE_SHA,'private_root':private_root,'nonce':nonce,
              'device_process_cleanup':'NOT ATTEMPTED'}
    write_once(out/'probe-binding.json',(json.dumps(metadata,indent=2)+'\n').encode())
    stdout=(out/'adb-run-stdout.bin').open('xb');stderr=(out/'adb-run-stderr.bin').open('xb')
    inner=('LD_LIBRARY_PATH='+shlex.quote(node_libs)+' HOME='+shlex.quote(private_parent)+
           ' TMPDIR='+shlex.quote(private_root)+' exec '+shlex.quote(lib)+' '+
           shlex.quote(private_root+'/probe.cjs')+' '+shlex.quote(private_root)+' '+shlex.quote(nonce))
    command='run-as '+a.package+' sh -c '+shlex.quote(inner)
    hostproc=subprocess.Popen([a.adb,'-s',a.serial,'shell',command],stdin=subprocess.DEVNULL,
                              stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    write_once(out/'adb-launch.json',(json.dumps({'host_adb_pid':hostproc.pid,'command':command},indent=2)+'\n').encode())
    deadline=time.monotonic()+a.observe_seconds;previous=None;number=0;rows=[];verified=False
    remote=private_root+'/probe-node-spawn-'+nonce+'.jsonl'
    while time.monotonic()<deadline:
        time.sleep(1);number+=1
        check='if [ -f '+shlex.quote(remote)+' ]; then cat '+shlex.quote(remote)+'; else exit 42; fi'
        remote_command='run-as '+a.package+' sh -c '+shlex.quote(check)
        cp=subprocess.run([a.adb,'-s',a.serial,'exec-out',remote_command],
                          stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=8)
        if cp.returncode==42:
            write_once(out/('%04d-waiting.json'%number),b'{"event_file":"not-yet-created"}\n')
            if hostproc.poll() is not None:break
            continue
        if cp.returncode:
            # A missing file is not distinguished from a permission error; preserve and stop.
            write_once(out/('%04d-read-error.json'%number),(json.dumps({'exit':cp.returncode,'stderr':cp.stderr.decode('utf8','replace')[-500:]},indent=2)+'\n').encode())
            break
        raw=cp.stdout
        name='%04d-events.jsonl'%number;write_once(out/name,raw)
        if previous is not None and not raw.startswith(previous):raise RuntimeError('event bytes changed; snapshots preserved')
        previous=raw
        try:
            rows=[json.loads(line) for line in raw.splitlines()]
        except ValueError:continue
        loaded=[row for row in rows if row.get('type')=='loaded']
        if len(loaded)==1:
            try:
                observed=process_snapshot(adb,a.package,loaded[0].get('pid'),loaded[0].get('starttime'),binding['uid'],private_root,nonce)
                write_once(out/('%04d-process.json'%number),(json.dumps(observed,indent=2)+'\n').encode())
                verified=True
            except (ValueError,RuntimeError,subprocess.SubprocessError) as error:
                write_once(out/('%04d-process-unverified.json'%number),(json.dumps({'error':str(error)[:500],'cleanup':'NOT AUTHORIZED BY THIS SNAPSHOT'},indent=2)+'\n').encode())
        if any(x.get('type')=='probe_end' for x in rows) and any(x.get('type') in ('child_exit','child_error','spawn_threw') for x in rows):break
    # Do not terminate host adb or device process: a stuck native spawn is evidence.
    launcher_exit=hostproc.poll()
    if rows and any(x.get('type')=='probe_end' for x in rows) and launcher_exit is None:
        try:launcher_exit=hostproc.wait(timeout=3)
        except subprocess.TimeoutExpired:pass
    verdict=classify_run(rows,launcher_exit,verified)
    write_once(out/'observation-end.json',(json.dumps({'snapshots':number,'launcher_exit':launcher_exit,'process_verified':verified,
                'result':verdict,'device_process_cleanup':'NOT ATTEMPTED','inspect_device_pid_and_starttime_before_any_cleanup':True},indent=2)+'\n').encode())
    stdout.close();stderr.close()
    print(json.dumps({'output':str(out),'probe_root':private_root,'nonce':nonce,'result':verdict,'device_cleanup':'NOT ATTEMPTED'}))
    return 0 if verdict['verdict']=='COMPLETE' else 1 if verdict['verdict']=='FAILED' else 2


if __name__=='__main__':raise SystemExit(main())

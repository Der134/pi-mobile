import errno
import fcntl
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import uuid

flags=os.O_RDWR|os.O_CREAT|os.O_CLOEXEC|os.O_NOFOLLOW
def take(path):
    try: fd=os.open(path,flags,0o600)
    except OSError as e: return None,e.errno
    try:
        fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        return fd,None
    except OSError as e:
        os.close(fd)
        return None,e.errno
if len(sys.argv)>1 and sys.argv[1]=='holder':
    fd,error=take(sys.argv[2])
    if error is not None:raise SystemExit(2)
    print('READY',flush=True)
    time.sleep(120)
    os.close(fd)
    raise SystemExit(0)
base=Path('/mnt/d/PiAndroidTemp/workspaces').resolve()
root=base/('flock-probe-'+uuid.uuid4().hex)
root.mkdir()
assert root.resolve().parent==base
holder=None
try:
    path=str(root/'guard.lock')
    first,error=take(path);assert error is None
    second,e2=take(path);assert second is None
    child=subprocess.run([sys.executable,'-c',
        'import fcntl,os,sys; f=os.open(sys.argv[1],os.O_RDWR|os.O_CLOEXEC);\ntry: fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB); print("acquired")\nexcept BlockingIOError: print("busy")',path],capture_output=True,text=True,check=True)
    assert child.stdout.strip()=='busy'
    start=time.monotonic()
    while True:
        test,err=take(path)
        if test is not None:os.close(test);raise RuntimeError('lock released unexpectedly')
        if time.monotonic()-start>=.3:break
        time.sleep(.02)
    timeout_ms=round((time.monotonic()-start)*1000)
    os.close(first)
    test,err=take(path);assert err is None;os.close(test)
    holder=subprocess.Popen([sys.executable,__file__,'holder',path],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    assert holder.stdout.readline().strip()=='READY'
    _,busy=take(path);assert busy in (errno.EAGAIN,errno.EACCES)
    holder.kill();rc=holder.wait(timeout=5)
    test,err=take(path);assert err is None;os.close(test)
    os.symlink(path,root/'link')
    _,nofollow=take(str(root/'link'));assert nofollow==errno.ELOOP
    result={'sameProcessIndependentFdErrno':e2,'otherProcessWhileHeld':child.stdout.strip(),
      'boundedBusyMs':timeout_ms,'holderKillExit':rc,'acquiredAfterKill':True,
      'noFollowSymlinkErrno':nofollow,'platform':'WSL Linux on /mnt/d Windows-mounted filesystem; not Android'}
    print(json.dumps(result))
finally:
    if holder is not None and holder.poll() is None:
        holder.kill();holder.wait(timeout=5)
    shutil.rmtree(root)
    assert not root.exists()

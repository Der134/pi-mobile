import ctypes
import json
from pathlib import Path
import subprocess

out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))
support=root/'ds1-fsync-rfc/support'
target=support/'npm/lib/cli.js'
api=ctypes.WinDLL('kernel32',use_last_error=True)
api.CreateFileW.argtypes=[ctypes.c_wchar_p,ctypes.c_uint32,ctypes.c_uint32,ctypes.c_void_p,ctypes.c_uint32,ctypes.c_uint32,ctypes.c_void_p]
api.CreateFileW.restype=ctypes.c_void_p
api.CloseHandle.argtypes=[ctypes.c_void_p]
handle=api.CreateFileW(str(target),0x80000000,0,None,3,0x80,None)
assert handle != ctypes.c_void_p(-1).value,ctypes.get_last_error()
cmd=['F:/flutter-sdk/bin/dart.bat','--packages=.dart_tool/package_config.json',str(out/'check-r2-state.dart'),str(support)]
try:
    during=subprocess.run(cmd,cwd=root/'app',capture_output=True)
finally:
    assert api.CloseHandle(handle)
after=subprocess.run(cmd,cwd=root/'app',capture_output=True)
assert during.returncode==0 and after.returncode==0,(during.stderr,after.stderr)
d=json.loads(during.stdout); a=json.loads(after.stdout)
assert d['installed'] is False and a['installed'] is True
report={'command':cmd,'exclusive_open':True,'while_exclusively_open':d,'after_release':a,'limitation':'Windows exclusive share failure; Android permission/read failures not observed'}
(out/'READ-ERROR-WINDOWS.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report,indent=2))

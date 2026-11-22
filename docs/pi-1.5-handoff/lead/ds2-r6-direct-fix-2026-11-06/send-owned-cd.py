import subprocess
import sys
from pathlib import Path

base = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06')
package = 'com.pipocket.pipoc.codexlensv6.debug'
workspace = '/storage/emulated/0/Android/data/com.pipocket.pipoc.codexlensv6.debug/files/ds2-probe-7e0f19abc8a94a22b497eb60fc97ad83'
value = '/cd ' + workspace
first = subprocess.run([sys.executable, str(base / 'input-emulator.py'), value, package], capture_output=True, timeout=90)
sys.stdout.buffer.write(first.stdout)
sys.stderr.buffer.write(first.stderr)
if first.returncode != 0:
    raise SystemExit('input did not pass readback; send was not attempted')
second = subprocess.run([sys.executable, str(base / 'tap-emulator.py'), '发送', package], capture_output=True, timeout=90)
sys.stdout.buffer.write(second.stdout)
sys.stderr.buffer.write(second.stderr)
if second.returncode != 0:
    raise SystemExit('send not confirmed')

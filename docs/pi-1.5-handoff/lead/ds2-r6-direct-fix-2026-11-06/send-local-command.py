import subprocess
import sys
from pathlib import Path

base = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06')
value = sys.argv[1]
if not value.startswith('/probe-state '):
    raise SystemExit('only the local probe-state command is allowed')
package = 'com.pipocket.pipoc.codexlifecycle.debug'
first = subprocess.run([sys.executable, str(base / 'input-emulator.py'), value], capture_output=True, timeout=90)
sys.stdout.buffer.write(first.stdout)
sys.stderr.buffer.write(first.stderr)
if first.returncode != 0:
    raise SystemExit('input did not pass readback; send was not attempted')
second = subprocess.run([sys.executable, str(base / 'tap-emulator.py'), '发送', package], capture_output=True, timeout=90)
sys.stdout.buffer.write(second.stdout)
sys.stderr.buffer.write(second.stderr)
if second.returncode != 0:
    raise SystemExit('send not confirmed')

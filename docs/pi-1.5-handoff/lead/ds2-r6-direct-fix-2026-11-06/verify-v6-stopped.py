import json
import pathlib
import subprocess
import time

command = ['D:/Android/sdk/platform-tools/adb.exe', '-s', 'emulator-5610', 'shell',
           'ps', '-A', '-o', 'USER,PID,PPID,STAT,NAME']
proc = subprocess.run(command, capture_output=True, text=True, timeout=30)
remaining = [line for line in proc.stdout.splitlines() if line.split() and line.split()[0] == 'u0_a219']
result = {'at_unix': time.time(), 'argv': command, 'exit': proc.returncode,
          'remaining_uid_processes': remaining, 'stdout': proc.stdout, 'stderr': proc.stderr,
          'pass': proc.returncode == 0 and not remaining,
          'note': 'Read-only follow-up; the prior stop check reported short-lived entries and did not pass.'}
target = pathlib.Path(__file__).resolve().parent / 'lens-v6-raw/VERIFY-OWNED-DEBUG-STOPPED.json'
with target.open('x', encoding='utf-8') as out:
    json.dump(result, out, ensure_ascii=False, indent=2)
    out.write('\n')
print(json.dumps({k: v for k, v in result.items() if k not in ('stdout', 'stderr')}, ensure_ascii=False))
raise SystemExit(0 if result['pass'] else 1)

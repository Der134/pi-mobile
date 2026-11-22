import datetime, json, os, pathlib, subprocess, time

out = pathlib.Path(__file__).resolve().parent
root = pathlib.Path((out / 'TEMP-ROOT.txt').read_text().strip())
source = root / 'pi-f9a26365568127461c47a07a37dcb42c140a3ac5'
env = os.environ.copy()
env['TEMP'] = env['TMP'] = str(root)
for key in ('ROUNDS', 'ROUND_MS', 'COUNT', 'NODE_OPTIONS'):
    env.pop(key, None)
command = ['cmd.exe', '/d', '/c', 'npm.cmd run bench -- --out "' + str(out / 'official-result.json') + '"']
record = {'command': command, 'cwd': str(source / 'packages/schema'), 'start': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'environment': {'TEMP': str(root), 'TMP': str(root), 'ROUNDS': 'default 15', 'ROUND_MS': 'default 30', 'COUNT': 'setup default 1000 / memory default 3200', 'NODE_OPTIONS': None}, 'sourceModified': False, 'fullRuns': 1}
begin = time.monotonic()
with (out / 'official-benchmark.stdout').open('wb') as stdout, (out / 'official-benchmark.stderr').open('wb') as stderr:
    proc = subprocess.Popen(command, cwd=source / 'packages/schema', env=env, stdout=stdout, stderr=stderr, creationflags=subprocess.CREATE_NO_WINDOW)
    record['pid'] = proc.pid
    (out / 'official-benchmark.command.json').write_text(json.dumps(record, indent=2))
    try:
        record['exit'] = proc.wait(timeout=900)
    except subprocess.TimeoutExpired:
        record['timeout'] = True
        subprocess.run(['taskkill', '/PID', str(proc.pid), '/T', '/F'], capture_output=True)
        record['exit'] = proc.wait()
record['wallSeconds'] = time.monotonic() - begin
record['end'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
(out / 'official-benchmark.command.json').write_text(json.dumps(record, indent=2))
print(json.dumps(record))

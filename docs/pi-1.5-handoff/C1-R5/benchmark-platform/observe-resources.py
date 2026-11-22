import datetime, json, pathlib, time
import psutil

out = pathlib.Path(__file__).resolve().parent
command = json.loads((out / 'official-benchmark.command.json').read_text())
record = {'observer': 'psutil ' + psutil.__version__, 'scope': 'launcher and recursive descendants; polling began after launch, not whole-run maximum', 'start': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'pid': command['pid'], 'samples': []}
while True:
    try:
        parent = psutil.Process(command['pid'])
        processes = [parent, *parent.children(recursive=True)]
        rows = []
        for process in processes:
            try:
                with process.oneshot():
                    cpu = process.cpu_times()
                    rows.append({'pid': process.pid, 'ppid': process.ppid(), 'name': process.name(), 'rss': process.memory_info().rss, 'cpuSeconds': cpu.user + cpu.system})
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        record['samples'].append({'time': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'processes': rows, 'sumRSS': sum(x['rss'] for x in rows), 'hostAvailableMemory': psutil.virtual_memory().available})
    except psutil.NoSuchProcess:
        break
    if 'exit' in json.loads((out / 'official-benchmark.command.json').read_text()):
        break
    time.sleep(1)
record['end'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
record['sampledPeakSumRSS'] = max((x['sumRSS'] for x in record['samples']), default=None)
(out / 'resource-observations.json').write_text(json.dumps(record, indent=2))
print(json.dumps({'samples': len(record['samples']), 'sampledPeakSumRSS': record['sampledPeakSumRSS']}))

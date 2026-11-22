import json, os, subprocess, sys, time, datetime

DELIV = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3"
LOGS = os.path.join(DELIV, "checks", "logs")

def now():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec="milliseconds")

def main(argv):
    if len(argv) < 4 or argv[1] != "--name" or argv[3] != "--":
        print("usage: run.py --name NAME -- cmd args...", file=sys.stderr); return 2
    name = argv[2]; cmd = argv[4:]
    os.makedirs(LOGS, exist_ok=True)
    cwd = os.getcwd()
    t0 = time.time()
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    secs = round(time.time() - t0, 3)
    with open(os.path.join(LOGS, name + ".stdout.log"), "w", encoding="utf-8", newline="\n") as f:
        f.write(p.stdout)
    with open(os.path.join(LOGS, name + ".stderr.log"), "w", encoding="utf-8", newline="\n") as f:
        f.write(p.stderr)
    entry = {"at": now(), "name": name, "cwd": cwd, "argv": cmd, "exit": p.returncode,
             "seconds": secs, "stdoutLog": "checks/logs/%s.stdout.log" % name,
             "stderrLog": "checks/logs/%s.stderr.log" % name,
             "stdoutBytes": len(p.stdout.encode("utf-8")), "stderrBytes": len(p.stderr.encode("utf-8"))}
    with open(os.path.join(DELIV, "OPERATIONS.jsonl"), "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print(json.dumps(entry, ensure_ascii=False))
    return p.returncode

if __name__ == "__main__":
    sys.exit(main(sys.argv))

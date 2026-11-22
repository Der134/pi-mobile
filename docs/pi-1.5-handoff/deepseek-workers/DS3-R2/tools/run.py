"""Record one command into OPERATIONS.jsonl (argv, cwd, exit, seconds, log files)."""
import json, os, subprocess, sys, time, datetime

DELIV = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGS = os.path.join(DELIV, "checks", "logs")


def now():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec="milliseconds")


def main(argv):
    if len(argv) < 4 or argv[1] != "--name" or argv[3] != "--":
        print("usage: run.py --name NAME -- cmd args...", file=sys.stderr)
        return 2
    name = argv[2]
    cmd = argv[4:]
    os.makedirs(LOGS, exist_ok=True)
    cwd = os.getcwd()
    t0 = time.time()
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf8", errors="replace")
    secs = round(time.time() - t0, 3)
    for suffix, data in (("stdout", proc.stdout), ("stderr", proc.stderr)):
        with open(os.path.join(LOGS, "%s.%s.log" % (name, suffix)), "w", encoding="utf8", newline="\n") as f:
            f.write(data)
    entry = {"at": now(), "name": name, "cwd": cwd, "argv": cmd, "exit": proc.returncode,
             "seconds": secs,
             "stdoutLog": "checks/logs/%s.stdout.log" % name,
             "stderrLog": "checks/logs/%s.stderr.log" % name,
             "stdoutBytes": len(proc.stdout.encode("utf8")),
             "stderrBytes": len(proc.stderr.encode("utf8"))}
    with open(os.path.join(DELIV, "OPERATIONS.jsonl"), "a", encoding="utf8", newline="\n") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print(json.dumps(entry, ensure_ascii=False))
    return proc.returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv))

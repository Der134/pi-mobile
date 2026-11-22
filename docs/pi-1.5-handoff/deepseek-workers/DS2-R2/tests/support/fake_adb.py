#!/usr/bin/env python3
"""DS6-R2 fake adb transport (test-only).

Implements just enough of the adb/shell surface used by ds6_app_runner.py against a
private virtual filesystem under FAKE_ADB_STATE["vroot"]. No real device, adb server or
host file outside the test's own temp tree is touched. Every invocation is appended to a
JSONL audit log; destructive commands (rm/kill) are executed only inside the virtual root.

This is NOT device capability evidence: it exists to prove the runner's main() lifecycle
and rejection paths without a phone.
"""
import hashlib
import json
import os
import posixpath
import re
import shutil
import struct
import sys
import zlib

STATE = {}
LOG = []


def load_state():
    global STATE
    path = os.environ.get("FAKE_ADB_STATE")
    if not path or not os.path.isfile(path):
        sys.stderr.write("FAKE_ADB_STATE missing\n")
        sys.exit(90)
    with open(path, encoding="utf-8") as f:
        STATE = json.load(f)
    log_path = STATE.get("log")
    if log_path:
        globals()["LOG_PATH"] = log_path


def log_call(argv, exit_code, extra=None):
    path = STATE.get("log")
    if not path:
        return
    row = {"argv": list(argv), "exit": exit_code}
    if extra:
        row.update(extra)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def vroot():
    return STATE["vroot"]


def host(devpath):
    if not isinstance(devpath, str) or not devpath.startswith("/"):
        raise ValueError("device path must be absolute: %r" % (devpath,))
    parts = devpath.split("/")
    if any(part in ("..",) for part in parts):
        raise ValueError("unsafe device path: %r" % (devpath,))
    return os.path.join(vroot(), "dev", *[part for part in parts if part])


def exists(devpath):
    if devpath in STATE.get("links", {}):
        return True
    return os.path.exists(host(devpath))


def isdir(devpath):
    return os.path.isdir(host(devpath))


def isfile(devpath):
    return os.path.isfile(host(devpath))


def islink(devpath):
    return devpath in STATE.get("links", {})


def readlink_f(devpath):
    links = STATE.get("links", {})
    seen = set()
    current = devpath
    while current in links and current not in seen:
        seen.add(current)
        current = links[current]
    return posixpath.normpath(current)


def read_bytes(devpath):
    with open(host(devpath), "rb") as f:
        return f.read()


def write_bytes(devpath, data):
    target = host(devpath)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "wb") as f:
        f.write(data)


def listdir(devpath):
    target = host(devpath)
    if not os.path.isdir(target):
        raise FileNotFoundError(devpath)
    return sorted(os.listdir(target))


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def png_bytes(width, height):
    def chunk(kind, data):
        payload = kind + data
        return struct.pack(">I", len(data)) + payload + struct.pack(">I", zlib.crc32(payload) & 0xFFFFFFFF)
    raw = b"\x00" + b"\x00\x00\x00\xff" * width
    body = b"".join(raw for _ in range(height))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(body)) + chunk(b"IEND", b""))


def screenshot_bytes():
    path = STATE.get("screenshot_host")
    if path and os.path.isfile(path):
        with open(path, "rb") as f:
            return f.read()
    width, height = STATE.get("screenshot_size") or [1080, 2400]
    return png_bytes(int(width), int(height))


def dump_template():
    path = STATE.get("dump_template_host")
    if not path or not os.path.isfile(path):
        raise FileNotFoundError("dump template")
    with open(path, "rb") as f:
        return f.read()


def proc_entry(pid):
    for row in STATE.get("proctable", []):
        if int(row.get("pid", -1)) == int(pid):
            return row
    return None


def proc_cmdline(pid):
    row = proc_entry(pid)
    if row is None:
        return None
    return (row.get("cmdline") or "").encode("utf-8").replace(b" ", b"\x00") + b"\x00"


def proc_status(pid):
    row = proc_entry(pid)
    if row is None:
        return None
    uid = row.get("uid") or "0"
    return ("Name:\tnode\nUid:\t%s\t%s\t%s\t%s\n" % ((uid,) * 4)).encode()


def proc_stat(pid):
    row = proc_entry(pid)
    if row is None:
        return None
    fields = ["S", str(row.get("ppid") or 0)] + ["0"] * 17 + [str(row.get("starttime") or 0)] + ["0"]
    return ("%d (node) %s\n" % (int(pid), " ".join(fields))).encode()


def destructive_guard(devpath):
    allowed = ("/sdcard/", "/storage/emulated/0/", "/data/user/0/", "/data/data/")
    return any(devpath.startswith(prefix) for prefix in allowed)


def rm_path(devpath, recursive):
    if not destructive_guard(devpath):
        return 1
    if islink(devpath):
        STATE.setdefault("links", {}).pop(devpath, None)
        return 0
    target = host(devpath)
    if not os.path.exists(target):
        return 0
    if os.path.isdir(target):
        if not recursive:
            return 1
        shutil.rmtree(target)
    else:
        os.remove(target)
    return 0


def rm_rf_under(devpath):
    if not destructive_guard(devpath):
        return 1
    root = host(devpath)
    if os.path.isdir(root):
        shutil.rmtree(root)
    elif os.path.isfile(root):
        os.remove(root)
    return 0


def cmd_test(expr):
    match = re.match(r"^(!\s*)?-(e|d|f|l)\s+(.+)$", expr.strip())
    if not match:
        raise ValueError("unsupported test expr: %r" % expr)
    negate = bool(match.group(1))
    op = match.group(2)
    path = match.group(3).strip()
    if op == "e":
        value = exists(path)
    elif op == "d":
        value = isdir(path) and not islink(path)
    elif op == "f":
        value = isfile(path)
    else:
        value = islink(path)
    return (not value) if negate else value


def split_pipeline(command):
    return [part.strip() for part in command.split("|")]


def run_grep_head(parts, text):
    for part in parts[1:]:
        if part.startswith("grep"):
            match = re.search(r"'([^']*)'", part) or re.search(r'"([^"]*)"', part)
            patterns = []
            if match:
                patterns = [p for p in match.group(1).split("|") if p]
            if patterns:
                text = "\n".join(line for line in text.splitlines() if any(p in line for p in patterns)) + ("\n" if text else "")
        elif part.startswith("head"):
            match = re.search(r"-(\d+)", part)
            count = int(match.group(1)) if match else 10
            text = "\n".join(text.splitlines()[:count])
            if text and not text.endswith("\n"):
                text += "\n"
        elif part.startswith("wc -l"):
            text = "%d\n" % len(text.splitlines())
        else:
            raise ValueError("unsupported pipe: %r" % part)
    return text


def run_shell(command, run_as=False, stdin=b""):
    stripped = command.strip().replace("'", "")
    # redirections handled only where they are part of the command grammar
    if stripped.startswith("cat > "):
        path = stripped[len("cat > "):].strip()
        write_bytes(path, stdin)
        return 0, b""
    if stripped.startswith("printf "):
        match = re.match(r"printf '([^']*)' > (.+)$", stripped)
        if match:
            write_bytes(match.group(2).strip(), match.group(1).encode())
            return 0, b""
    if stripped.startswith("cat "):
        rest = stripped[len("cat "):]
        rest = rest.split(" 2>/dev/null")[0].split(" || true")[0].strip()
        if rest.startswith("/proc/"):
            match = re.match(r"/proc/(\d+)/(cmdline|status|stat)$", rest)
            if not match:
                return 1, b""
            pid = int(match.group(1))
            data = {"cmdline": proc_cmdline, "status": proc_status, "stat": proc_stat}[match.group(2)](pid)
            return (0, data) if data is not None else (1, b"")
        if not exists(rest) or isdir(rest):
            return 1, b""
        return 0, read_bytes(rest)
    if stripped.startswith("stat -c "):
        match = re.match(r"stat -c (\S+) (.+?)( 2>/dev/null)?( \|\| true)?$", stripped)
        if not match:
            return 1, b""
        fmt, path = match.group(1), match.group(2).strip()
        if not exists(path):
            return 0, b""
        target = host(path)
        size = os.path.getsize(target)
        mtime = int(os.path.getmtime(target))
        return 0, ("%s|%s|%s\n" % (path, size, mtime)).encode()
    if stripped.startswith("sha256sum "):
        rest = stripped[len("sha256sum "):].split(" 2>/dev/null")[0].split(" || true")[0].strip()
        if not exists(rest) or isdir(rest):
            return 1, b""
        return 0, (sha_bytes(read_bytes(rest)) + "  " + rest + "\n").encode()
    if stripped.startswith("wc -c "):
        rest = stripped[len("wc -c "):].split(" 2>/dev/null")[0].split(" || echo 0")[0].strip()
        if not exists(rest) or isdir(rest):
            return 1, b""
        return 0, ("%d %s\n" % (len(read_bytes(rest)), rest)).encode()
    if stripped.startswith("ls -1A "):
        path = stripped[len("ls -1A "):].split(" 2>/dev/null")[0].split(" || true")[0].strip()
        if not isdir(path):
            return 1, b""
        return 0, ("\n".join(listdir(path)) + ("\n" if listdir(path) else "")).encode()
    if stripped.startswith("ls -1 "):
        path = stripped[len("ls -1 "):].split(" 2>/dev/null")[0].split(" || true")[0].strip()
        if not isdir(path):
            return 1, b""
        names = listdir(path)
        return 0, ("\n".join(names) + ("\n" if names else "")).encode()
    if stripped.startswith("mkdir -p "):
        path = stripped[len("mkdir -p "):].split(" && ")[0].strip()
        os.makedirs(host(path), exist_ok=True)
        return 0, b""
    if stripped.startswith("chmod "):
        return 0, b""
    if stripped.startswith("readlink -f "):
        path = stripped[len("readlink -f "):].strip()
        return 0, (readlink_f(path) + "\n").encode()
    if stripped.startswith("rm -rf "):
        path = stripped[len("rm -rf "):].strip()
        return rm_path(path, True), b""
    if stripped.startswith("rm -f "):
        path = stripped[len("rm -f "):].strip()
        return rm_path(path, False), b""
    if stripped.startswith("rmdir "):
        path = stripped[len("rmdir "):].strip()
        target = host(path)
        if isdir(path) and not os.listdir(target):
            os.rmdir(target)
            return 0, b""
        return 1, b""
    if stripped.startswith("test "):
        match = re.match(r"^test\s+(.+?)\s+&&\s+echo\s+(\S+)\s*\|\|\s*echo\s+(\S+)$", stripped)
        if match:
            value = cmd_test(match.group(1))
            return 0, ((match.group(2) if value else match.group(3)) + "\n").encode()
        return (0 if cmd_test(stripped[len("test "):]) else 1), b""
    if stripped.startswith("find "):
        parts = split_pipeline(stripped)
        rest = parts[0][len("find "):].split(" -type l")[0].split(" -type f")[0].strip()
        links = [path for path in STATE.get("links", {}) if path.startswith(rest.rstrip("/") + "/")]
        if " -type l" in parts[0]:
            text = "".join(path + "\n" for path in sorted(links))
        elif " -type f" in parts[0]:
            target = host(rest)
            files = []
            for dirpath, _dirs, names in os.walk(target):
                for name in names:
                    full = os.path.join(dirpath, name)
                    rel = "/" + os.path.relpath(full, vroot() + "/dev").replace(os.sep, "/")
                    files.append(rel)
            text = "".join(path + "\n" for path in sorted(files))
        else:
            return 1, b""
        return 0, run_grep_head(parts, text).encode()
    if stripped.startswith("uiautomator dump "):
        path = stripped[len("uiautomator dump "):].split(" >")[0].strip()
        write_bytes(path, dump_template())
        return 0, ("UI hierchary dumped to: " + path).encode()
    if stripped.startswith("screencap"):
        return 0, screenshot_bytes()
    if stripped.startswith("wm size"):
        return 0, (STATE.get("wm_size", "Physical size: 1080x2400") + "\n").encode()
    if stripped.startswith("dumpsys window"):
        return 0, (STATE.get("foreground", "") + "\n").encode()
    if stripped.startswith("dumpsys package "):
        return 0, ("versionName=%s\nversionCode=%s\nfirstInstallTime=0\nlastUpdateTime=0\n"
                   % (STATE.get("version_name", "1.5.0"), STATE.get("version_code", 15))).encode()
    if stripped.startswith("pm path "):
        return 0, ("package:%s\n" % STATE.get("installed_remote", "/data/app/~~x/base.apk")).encode()
    if stripped.startswith("getprop "):
        return 0, ("fake-value\n").encode()
    if stripped.startswith("ps -A"):
        lines = ["  PID  PPID NAME"]
        for row in STATE.get("proctable", []):
            lines.append("%5d %5d %s" % (int(row["pid"]), int(row.get("ppid") or 0), row.get("name") or "node"))
        return 0, ("\n".join(lines) + "\n").encode()
    if stripped.startswith("id -u"):
        return 0, (str(STATE.get("uid", "10123")) + "\n").encode()
    if stripped.startswith("pwd"):
        return 0, ("/data/user/0/%s\n" % STATE.get("package", "com.pipocket.pipoc.debug")).encode()
    if stripped.startswith("kill -9 "):
        pid = stripped[len("kill -9 "):].strip()
        entries = STATE.get("proctable", [])
        STATE["proctable"] = [row for row in entries if str(row.get("pid")) != pid]
        return 0, b""
    if stripped.startswith("tail -c "):
        match = re.match(r"tail -c (\d+) (.+?)( 2>/dev/null)?( \|\| true)?$", stripped)
        if not match:
            return 1, b""
        path = match.group(2).strip()
        if not exists(path):
            return 0, b""
        return 0, read_bytes(path)[-int(match.group(1)):]
    return 127, ("fake-adb: unsupported shell command: %r\n" % command).encode()


def main(argv):
    load_state()
    args = list(argv[1:])
    serial = None
    if args[:1] == ["-s"]:
        serial = args[1]
        args = args[2:]
    try:
        if args == ["devices"]:
            out = ("List of devices attached\n%s\tdevice\n" % STATE.get("serial")).encode()
            sys.stdout.buffer.write(out)
            log_call(argv, 0)
            return 0
        if args[:2] == ["emu", "avd"]:
            log_call(argv, 1)
            return 1
        if args[:1] == ["shell"]:
            rest = args[1:]
            run_as = False
            if rest[:3] == ["run-as", STATE.get("package"), "sh"] and rest[3:4] == ["-c"]:
                run_as = True
                command = rest[4]
            else:
                command = rest[0] if rest else ""
            needs_stdin = command.strip().startswith("cat > ") or command.strip().startswith("printf ")
            stdin = sys.stdin.buffer.read() if needs_stdin else b""
            code, out = run_shell(command, run_as=run_as, stdin=stdin)
            sys.stdout.buffer.write(out)
            log_call(argv, code, {"shell": command, "runAs": run_as})
            return 0 if code == 0 else 1
        if args[:1] == ["push"]:
            local, remote = args[1], args[2]
            with open(local, "rb") as f:
                write_bytes(remote, f.read())
            sys.stdout.buffer.write(("1 file pushed.\n").encode())
            log_call(argv, 0)
            return 0
        if args[:1] == ["pull"]:
            remote, local = args[1], args[2]
            if not exists(remote) or isdir(remote):
                log_call(argv, 1)
                return 1
            os.makedirs(os.path.dirname(os.path.abspath(local)), exist_ok=True)
            with open(local, "wb") as f:
                f.write(read_bytes(remote))
            sys.stdout.buffer.write(("1 file pulled. 0 files skipped.\n").encode())
            log_call(argv, 0)
            return 0
        if args[:2] == ["exec-out", "cat"]:
            remote = args[2]
            if not exists(remote):
                log_call(argv, 1)
                return 1
            sys.stdout.buffer.write(read_bytes(remote))
            log_call(argv, 0)
            return 0
        sys.stderr.write("fake-adb: unsupported argv %r\n" % (args,))
        log_call(argv, 2)
        return 2
    except Exception as exc:  # noqa: BLE001
        sys.stderr.write("fake-adb error: %r\n" % (exc,))
        log_call(argv, 91, {"error": repr(exc)})
        return 91


if __name__ == "__main__":
    sys.exit(main(sys.argv))

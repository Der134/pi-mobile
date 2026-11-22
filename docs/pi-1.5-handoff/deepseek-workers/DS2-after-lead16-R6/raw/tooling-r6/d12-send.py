#!/usr/bin/env python
"""R6 D1+D2 (send path): engine already running with the late fixture loaded.

Sends the trigger through the real composer with readback, waits for identity/mark/restore
chain, and immediately stores attempt-scoped raw events + session JSONL + logs in R6.
"""
import hashlib
import json
import os
import re
import subprocess
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
ADB = r"D:\Android\sdk\platform-tools\adb.exe"
SERIAL = "emulator-5608"
PKG = "com.pipocket.pipoc.ds2r4.debug"
DEV = os.path.join(ROOT, "work", "device")
R6RAW = r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS2-after-lead16-R6\raw\device"
PROJECT = "/storage/emulated/0/Android/data/%s/files/project-ds2r4" % PKG
EVENTS = PROJECT + "/device-events.jsonl"
MSG = "matrix"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def adb(args, timeout=180):
    cp = subprocess.run([ADB, "-s", SERIAL] + args, stdin=subprocess.DEVNULL,
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
    return cp.stdout.decode("utf-8", "replace")


def sh(cmd, timeout=180):
    return adb(["shell", cmd], timeout=timeout)


def run_as(cmd, timeout=120):
    return sh("run-as %s sh -c '%s'" % (PKG, cmd.replace("'", "'\"'\"'")), timeout=timeout)


def dump(name):
    os.makedirs(DEV, exist_ok=True)
    sh("mkdir -p /sdcard/ds2r4", timeout=60)
    last = []
    for _ in range(3):
        sh("uiautomator dump /sdcard/ds2r4/%s.xml" % name, timeout=120)
        local = os.path.join(DEV, name + ".xml")
        adb(["pull", "/sdcard/ds2r4/%s.xml" % name, local], timeout=180)
        if not os.path.exists(local):
            time.sleep(2)
            continue
        text = open(local, "r", encoding="utf-8", errors="replace").read()
        nodes = []
        for m in re.finditer(r"<node[^>]*>", text):
            raw = m.group(0)

            def attr(key):
                hit = re.search(key + r'="([^"]*)"', raw)
                return hit.group(1) if hit else ""

            b = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', raw)
            nodes.append({"text": attr("text"), "desc": attr("content-desc"),
                          "cls": attr("class"), "hint": attr("hint"),
                          "clickable": 'clickable="true"' in raw,
                          "bounds": [int(x) for x in b.groups()] if b else None})
        if [n for n in nodes if n["desc"]]:
            return nodes
        last = nodes
        time.sleep(2)
    return last


def tap(x, y):
    sh("input tap %d %d" % (x, y), timeout=60)


def tap_node(n):
    b = n["bounds"]
    tap((b[0] + b[2]) // 2, (b[1] + b[3]) // 2)


def engine_log():
    return run_as("cat files/logs/engine-2026-11-06.log 2>/dev/null", timeout=120)


def screenshot(name, durable_name):
    sh("screencap -p /sdcard/ds2r4/%s.png" % name, timeout=120)
    local = os.path.join(DEV, name + ".png")
    adb(["pull", "/sdcard/ds2r4/%s.png" % name, local], timeout=180)
    if not os.path.exists(local):
        return None
    os.makedirs(R6RAW, exist_ok=True)
    dst = os.path.join(R6RAW, durable_name)
    with open(dst, "wb") as f:
        f.write(open(local, "rb").read())
    return {"path": dst, "bytes": os.path.getsize(dst), "sha256": sha256_file(dst)}


def main():
    attempt = time.strftime("%Y%m%dT%H%M%S")
    out = {"attempt": attempt, "problems": [], "steps": []}
    pre = {
        "engineActive": run_as("cat files/engine_active 2>/dev/null", timeout=60).strip(),
        "eventsBefore": sh("wc -c %s 2>/dev/null" % EVENTS, timeout=60),
        "ps": "\n".join(l.strip() for l in sh("ps -A -o PID,PPID,ARGS", timeout=60).splitlines()
                        if "libnode" in l)[:3000],
        "lensMarker": run_as("cat files/pipocket-lens-assets/.installed 2>/dev/null", timeout=60),
        "engineArgs": run_as("cat files/engine_args.json 2>/dev/null", timeout=60).strip(),
    }
    out["preflight"] = pre
    if "2026-" not in pre["engineActive"]:
        out["problems"].append("engine-not-active")
    if '"assetVersion":4' not in (pre["lensMarker"] or ""):
        out["problems"].append("lens-marker-not-v4")
    if out["problems"]:
        _write(out)
        return
    # wait for this engine's typescript LSP to be Active (log window after last start)
    def lsp_ready():
        log = engine_log()
        tail = log.rsplit("引擎启动", 1)[-1] if "引擎启动" in log else log
        return "LSP Active: typescript" in tail, len(tail)
    t0 = time.time()
    while time.time() - t0 < 240:
        ok, _ = lsp_ready()
        if ok:
            break
        time.sleep(5)
    log = engine_log()
    tail = log.rsplit("引擎启动", 1)[-1] if "引擎启动" in log else log
    out["lspActiveThisEngine"] = "LSP Active: typescript" in tail
    out["lspWindowTail"] = tail[-200:]

    # switch to chat, type with readback, send
    tap(675, 2128)
    time.sleep(4)
    nodes = []
    edits = []
    for _ in range(10):
        nodes = dump("s1")
        edits = [n for n in nodes if n["cls"] and "EditText" in n["cls"]]
        if edits:
            break
        time.sleep(3)
    out["composerFound"] = bool(edits)
    if not edits:
        out["problems"].append("composer-missing")
        out["uiDescs"] = [n["desc"] for n in nodes if n["desc"]][:10]
        _write(out)
        return
    tap_node(edits[0])
    sh("input text '%s'" % MSG, timeout=60)
    time.sleep(2)
    texts = []
    for _ in range(3):
        ns = dump("s2")
        es = [n for n in ns if n["cls"] and "EditText" in n["cls"]]
        texts.append(es[0]["text"] if es else None)
        if texts[-1] == MSG:
            break
        time.sleep(2)
    out["composerTexts"] = texts
    if texts[-1] != MSG:
        # clear and retry once
        tap_node(edits[0])
        sh("input keyevent %s" % " ".join(["67"] * 12), timeout=60)
        time.sleep(1)
        sh("input text '%s'" % MSG, timeout=60)
        time.sleep(2)
        ns = dump("s3")
        es = [n for n in ns if n["cls"] and "EditText" in n["cls"]]
        out["composerTextRetry"] = es[0]["text"] if es else None
        if out["composerTextRetry"] != MSG:
            out["problems"].append("composer-text-mismatch")
            _write(out)
            return
    out["composerReadbackOK"] = True
    shot = screenshot("r6-composer", "screenshot-%s-composer.png" % attempt)
    if shot:
        out["composerScreenshot"] = shot
    sh("input keyevent 66", timeout=60)
    out["steps"].append("sent-message")

    events = ""
    timeline = []
    t0 = time.time()
    for _ in range(180):
        time.sleep(5)
        events = sh("cat %s 2>/dev/null" % EVENTS, timeout=90) or ""
        timeline.append({"sec": round(time.time() - t0, 1), "bytes": len(events),
                         "hasFinal": "fixture_final" in events})
        if "fixture_final" in events:
            break
    out["eventTimeline"] = timeline[-10:]
    out["eventsBytes"] = len(events)
    out["fixtureFinalSeen"] = "fixture_final" in events
    out["restoredSeen"] = '"type":"restored"' in events
    os.makedirs(R6RAW, exist_ok=True)
    ev_dst = os.path.join(R6RAW, "events-%s.jsonl" % attempt)
    with open(ev_dst, "w", encoding="utf-8", newline="\n") as f:
        f.write(events)
    out["eventsDurable"] = {"path": ev_dst, "bytes": len(events.encode()),
                            "sha256": sha256_file(ev_dst)}
    # analyse
    entries = []
    for line in events.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            entries.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    types = {}
    marks, diags, identity = [], [], []
    restored = final = None
    for e in entries:
        t = e.get("type")
        types[t] = types.get(t, 0) + 1
        if t == "tool_result":
            name = e["data"].get("toolName")
            rec = {"tool": name, "isError": e["data"].get("isError"),
                   "head": (e["data"].get("contentText") or "")[:300],
                   "input": e["data"].get("input")}
            (marks if name == "lens_diagnostic_mark" else diags if name == "lens_diagnostics"
             else []).append(rec)
        elif t == "restored":
            restored = e["data"]
        elif t == "fixture_final":
            final = e["data"]
        elif t == "identity":
            identity.append(e["data"])
    out["entryTypes"] = types
    out["markResults"] = marks
    out["diagResults"] = diags[-4:]
    out["identityEvents"] = identity[:4]
    out["restored"] = restored
    out["fixtureFinal"] = final
    out["restoreFinalEqual"] = bool(restored and final
                                    and restored.get("sha256") == final.get("sampleSha256"))
    out["markGreen"] = bool(marks) and all(m["isError"] is False for m in marks)
    out["sampleEnd"] = sh("sha256sum %s/sample.ts" % PROJECT, timeout=60).strip()
    # session jsonl
    slug = ("files/pihome/sessions/"
            "--storage-emulated-0-Android-data-com.pipocket.pipoc.ds2r4.debug-files-project-ds2r4--")
    listing = run_as("ls -t %s" % slug, timeout=60)
    sessions = [s.strip() for s in listing.splitlines() if s.strip().endswith(".jsonl")][:2]
    out["sessions"] = {}
    for name in sessions:
        raw = run_as("cat %s/%s" % (slug, name), timeout=120)
        dst = os.path.join(R6RAW, "session-%s-%s" % (attempt, name))
        with open(dst, "w", encoding="utf-8", newline="\n") as f:
            f.write(raw)
        out["sessions"][name] = {"path": dst, "bytes": len(raw.encode()),
                                 "sha256": sha256_file(dst)}
    log_dst = os.path.join(R6RAW, "engine-log-%s.log" % attempt)
    with open(log_dst, "w", encoding="utf-8", newline="\n") as f:
        f.write(engine_log())
    out["engineLogDurable"] = {"path": log_dst, "bytes": os.path.getsize(log_dst),
                               "sha256": sha256_file(log_dst)}
    shot = screenshot("r6-final", "screenshot-%s-final.png" % attempt)
    if shot:
        out["finalScreenshot"] = shot
    _write(out)


def _write(out):
    path = os.path.join(ROOT, "checks", "P10-R6-send-%s.json" % out["attempt"])
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    keys = ("attempt", "problems", "engineActive", "lspActiveThisEngine", "composerFound",
            "composerTexts", "composerTextRetry", "composerReadbackOK", "eventsBytes",
            "fixtureFinalSeen", "restoredSeen", "markGreen", "markResults", "identityEvents",
            "restored", "fixtureFinal", "restoreFinalEqual", "eventsDurable", "sampleEnd")
    print(json.dumps({k: out.get(k) for k in keys}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

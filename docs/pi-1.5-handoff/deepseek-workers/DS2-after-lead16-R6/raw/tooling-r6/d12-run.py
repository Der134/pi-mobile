#!/usr/bin/env python
"""R6 D1+D2: one clean late-fixture run with durable, attempt-scoped raw evidence.

Guarantees:
  * device preflight (fixture sha, engine_args baseline, sealed tsconfig/sample, lens v4)
  * attempt-scoped event files (no overwrite of earlier attempts)
  * composer text is read back and must match exactly before Enter
  * on success the raw events / session JSONL / engine log / screenshots are copied into
    DS2-after-lead16-R6/raw/device/ immediately and hashed.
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
R6 = r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS2-after-lead16-R6"
R6RAW = os.path.join(R6, "raw", "device")
PROJECT = "/storage/emulated/0/Android/data/%s/files/project-ds2r4" % PKG
EVENTS = PROJECT + "/device-events.jsonl"
MSG = "matrix"
FIXTURE_SHA = "ab29ef72bc63670e1f64be48b5ac87b312ea64711c04f5faff4f9c49628f73cf"
SAMPLE_SHA = "d68fa6883a3d683bd59304d82c787270756f04fc1a1c3637bed0eadec553e7d6"
TSCONFIG_SHA = "1228ecc4f7b38d9bbd2439b4c6cc51091df22c50f05ce8b4110a1fa53e178e89"
BASELINE_ARGS = '{"diagCompactFrames": true, "env": {"PI_LENS_DEBUG": "1"}}'


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def adb(args, timeout=180):
    cp = subprocess.run([ADB, "-s", SERIAL] + args, stdin=subprocess.DEVNULL,
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
    return {"exit": cp.returncode, "stdout": cp.stdout.decode("utf-8", "replace"),
            "stderr": cp.stderr.decode("utf-8", "replace")}


def sh(cmd, timeout=180):
    return adb(["shell", cmd], timeout=timeout)["stdout"]


def run_as(cmd, timeout=120):
    return sh("run-as %s sh -c '%s'" % (PKG, cmd.replace("'", "'\"'\"'")), timeout=timeout)


def dump(name):
    os.makedirs(DEV, exist_ok=True)
    sh("mkdir -p /sdcard/ds2r4", timeout=60)
    last = []
    for attempt in range(3):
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
    return sh("input tap %d %d" % (x, y), timeout=60)


def tap_node(n):
    b = n["bounds"]
    return tap((b[0] + b[2]) // 2, (b[1] + b[3]) // 2)


def engine_log():
    return run_as("cat files/logs/engine-2026-11-06.log 2>/dev/null", timeout=120)


def engine_pid():
    ps = sh("ps -A -o PID,PPID,ARGS", timeout=60)
    pids = [l.split()[0] for l in ps.splitlines()
            if "libnode.so" in l and ("cli.js" in l or "pi-apk" in l)]
    return pids[-1] if pids else None


def poll(fn, timeout_s, interval=5):
    t0 = time.time()
    last = None
    while time.time() - t0 < timeout_s:
        try:
            ok, last = fn()
        except Exception as exc:  # noqa: BLE001
            ok, last = False, "error:%s" % exc
        if ok:
            return True, round(time.time() - t0, 1), last
        time.sleep(interval)
    return False, round(time.time() - t0, 1), last


def screenshot(name):
    sh("screencap -p /sdcard/ds2r4/%s.png" % name, timeout=120)
    local = os.path.join(DEV, name + ".png")
    adb(["pull", "/sdcard/ds2r4/%s.png" % name, local], timeout=180)
    if os.path.exists(local):
        return local
    return None


def main():
    attempt = time.strftime("%Y%m%dT%H%M%S")
    out = {"attempt": attempt, "problems": [], "steps": []}
    os.makedirs(R6RAW, exist_ok=True)

    # ---------- preflight ----------
    pre = {}
    pre["fixtureSha"] = run_as("sha256sum files/pihome/extensions/matrix-faux.ts",
                               timeout=60).strip()
    pre["engineArgs"] = run_as("cat files/engine_args.json 2>/dev/null", timeout=60).strip()
    pre["lensMarker"] = run_as("cat files/pipocket-lens-assets/.installed 2>/dev/null",
                               timeout=60).strip()
    pre["sampleInitialSha"] = sh("sha256sum %s/sample.initial.ts" % PROJECT,
                                 timeout=60).strip()
    pre["tsconfigSha"] = sh("sha256sum %s/tsconfig.json" % PROJECT, timeout=60).strip()
    out["preflight"] = pre
    if FIXTURE_SHA not in pre["fixtureSha"]:
        out["problems"].append("fixture-sha-mismatch")
    if pre["engineArgs"] != BASELINE_ARGS:
        out["problems"].append("engine-args-not-baseline")
    if '"assetVersion":4' not in pre["lensMarker"]:
        out["problems"].append("lens-marker-not-v4")
    if SAMPLE_SHA not in pre["sampleInitialSha"]:
        out["problems"].append("sample-initial-sha-mismatch")
    if TSCONFIG_SHA not in pre["tsconfigSha"]:
        out["problems"].append("tsconfig-sha-mismatch")
    if out["problems"]:
        _write(out)
        return

    # ---------- rotate events, restore sample ----------
    sh("if [ -f %s ]; then mv %s %s.events-%s; fi" % (EVENTS, EVENTS, EVENTS, attempt),
       timeout=60)
    sh("cp %s/sample.initial.ts %s/sample.ts" % (PROJECT, PROJECT), timeout=60)
    out["sampleBefore"] = sh("sha256sum %s/sample.ts" % PROJECT, timeout=60).strip()

    # ---------- clean engine start via banner ----------
    base = engine_log()
    base_count = len([l for l in base.splitlines() if "引擎启动" in l])
    run_as("rm -f files/engine_active && echo cleared", timeout=60)
    sh("am force-stop %s" % PKG, timeout=60)
    time.sleep(2)
    sh("am start -n %s/com.pipocket.pipocket.MainActivity" % PKG, timeout=60)

    page = []
    for _ in range(16):
        time.sleep(5)
        page = dump("d12-0")
        descs = [n["desc"] for n in page if n["desc"]]
        if any(("点击前往引擎页启动" in d) or ("添加附件" in d) or ("发送" in d)
               for d in descs):
            break
    out["chatDescs"] = [n["desc"] for n in page if n["desc"]][:8]
    # guard: app may be stuck in a stopping state ("尚未确认引擎已结束") -> relaunch once
    if any("尚未确认引擎已结束" in d for d in out.get("chatDescs", [])) or not out.get(
            "chatDescs"):
        run_as("rm -f files/engine_active && echo cleared", timeout=60)
        sh("am force-stop %s" % PKG, timeout=60)
        time.sleep(3)
        sh("am start -n %s/com.pipocket.pipocket.MainActivity" % PKG, timeout=60)
        for _ in range(16):
            time.sleep(5)
            page = dump("d12-0b")
            descs = [n["desc"] for n in page if n["desc"]]
            if any(("点击前往引擎页启动" in d) or ("添加附件" in d) for d in descs):
                break
        out["chatDescsRetry"] = [n["desc"] for n in page if n["desc"]][:8]
    started = False
    for nav_attempt in range(2):
        tap(540, 447)  # chat banner -> engine page
        time.sleep(5)
        page = []
        for _ in range(6):
            page = dump("d12-1-%d" % nav_attempt)
            descs = [n["desc"] for n in page if n["desc"]]
            if any(("启动引擎" in d) or ("引擎已停止" in d) or ("引擎运行中" in d)
                   or ("引擎异常" in d) for d in descs):
                break
            time.sleep(3)
        out["enginePageDescs"] = [n["desc"] for n in page if n["desc"]][:8]
        start = [n for n in page if n["clickable"] and "启动引擎" in n["desc"]]
        if start:
            tap_node(start[0])
            out["steps"].append("start-by-dump-%d" % nav_attempt)
        else:
            tap(584, 972)
            out["steps"].append("start-by-coord-%d" % nav_attempt)
        ok, secs, last = poll(
            lambda: (len([l for l in engine_log().splitlines() if "引擎启动" in l]) > base_count),
            300)
        if ok:
            started = True
            out["engineStarted"] = True
            out["engineStartSecs"] = secs
            break
        out["engineRetryPage"] = [n["desc"] for n in page if n["desc"]][:8]
    if not started:
        out["engineStarted"] = False
        out["problems"].append("engine-not-started")
        out["engineLogTail"] = engine_log()[-4000:]
        _write(out)
        return
    out["enginePid"] = engine_pid()
    out["engineStartLine"] = [l for l in engine_log().splitlines() if "引擎启动" in l][-1]

    # ---------- wait fixture session_start chain: model_selected then await_user_message ----------
    def model_selected():
        ev = sh("cat %s 2>/dev/null" % EVENTS, timeout=90) or ""
        return '"type":"model_selected"' in ev, len(ev)
    ms_ok, ms_secs, ms_len = poll(model_selected, 120)
    out["modelSelected"] = ms_ok
    out["modelSelectedSecs"] = ms_secs
    out["eventsAfterModel"] = ms_len

    def fixture_ready():
        ev = sh("cat %s 2>/dev/null" % EVENTS, timeout=90) or ""
        return "await_user_message" in ev, len(ev)
    ready, ready_secs, ready_len = poll(fixture_ready, 120)
    out["fixtureReady"] = ready
    out["fixtureReadySecs"] = ready_secs
    out["eventsAfterReady"] = ready_len
    if not ready:
        out["problems"].append("fixture-not-ready")
        _write(out)
        return

    def lsp_active():
        log = engine_log()
        tail = log.rsplit("引擎启动", 1)[-1] if "引擎启动" in log else log
        return "LSP Active: typescript" in tail, tail[-80:]
    lsp_ok, lsp_secs, lsp_tail = poll(lsp_active, 90)
    out["lspActiveThisEngine"] = lsp_ok
    out["lspActiveSecs"] = lsp_secs
    out["lspWindowTail"] = lsp_tail
    if not ready:
        out["problems"].append("fixture-not-ready")
        _write(out)
        return

    # ---------- compose message with readback ----------
    tap(675, 2128)  # chat tab
    time.sleep(4)
    nodes = []
    edits = []
    for _ in range(10):
        nodes = dump("d12-2")
        edits = [n for n in nodes if n["cls"] and "EditText" in n["cls"]]
        if edits:
            break
        time.sleep(3)
    out["composerFound"] = bool(edits)
    if not edits:
        out["problems"].append("composer-missing")
        _write(out)
        return
    tap_node(edits[0])
    sh("input text '%s'" % MSG, timeout=60)
    time.sleep(2)
    def read_text():
        ns = dump("d12-typed")
        es = [n for n in ns if n["cls"] and "EditText" in n["cls"]]
        return (es[0]["text"] if es else None)
    text1 = read_text()
    out["composerTextAttempt1"] = text1
    if text1 != MSG:
        tap_node(edits[0])
        sh("input keyevent %s" % " ".join(["67"] * 12), timeout=60)
        time.sleep(1)
        sh("input text '%s'" % MSG, timeout=60)
        time.sleep(2)
        text2 = read_text()
        out["composerTextAttempt2"] = text2
    else:
        text2 = text1
    if text2 != MSG:
        out["problems"].append("composer-text-mismatch")
        _write(out)
        return
    out["composerReadbackOK"] = True
    shot = screenshot("d12-composer")
    if shot:
        out.setdefault("screenshots", []).append(shot)
    sh("input keyevent 66", timeout=60)
    out["steps"].append("sent-message")

    # ---------- confirm receipt and wait for final ----------
    def got_tool():
        ev = sh("cat %s 2>/dev/null" % EVENTS, timeout=90) or ""
        return '"type":"tool_result"' in ev, len(ev)
    got, got_secs, got_len = poll(got_tool, 120)
    out["messageReceived"] = got
    out["messageReceivedSecs"] = got_secs

    events = ""
    timeline = []
    t0 = time.time()
    for _ in range(48):
        time.sleep(5)
        events = sh("cat %s 2>/dev/null" % EVENTS, timeout=90) or ""
        timeline.append({"sec": round(time.time() - t0, 1), "bytes": len(events),
                         "hasFinal": "fixture_final" in events})
        if "fixture_final" in events:
            break
    out["eventTimeline"] = timeline[-8:]
    out["eventsBytes"] = len(events)
    out["fixtureFinalSeen"] = "fixture_final" in events
    out["restoredSeen"] = '"type":"restored"' in events
    # durable copy immediately (attempt-scoped, never overwrite)
    ev_local = os.path.join(DEV, "events-%s.jsonl" % attempt)
    ev_r6 = os.path.join(R6RAW, "events-%s.jsonl" % attempt)
    with open(ev_local, "w", encoding="utf-8", newline="\n") as f:
        f.write(events)
    with open(ev_r6, "w", encoding="utf-8", newline="\n") as f:
        f.write(events)
    out["eventsDurable"] = {"path": ev_r6, "bytes": len(events.encode()),
                            "sha256": sha256_file(ev_r6)}

    # ---------- analyse ----------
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
    mark_results = []
    diag_results = []
    restored = None
    final = None
    identity = []
    for e in entries:
        t = e.get("type")
        types[t] = types.get(t, 0) + 1
        if t == "tool_result":
            name = e["data"].get("toolName")
            item = {"tool": name, "isError": e["data"].get("isError"),
                    "head": (e["data"].get("contentText") or "")[:300],
                    "input": e["data"].get("input")}
            if name == "lens_diagnostic_mark":
                mark_results.append(item)
            if name == "lens_diagnostics":
                diag_results.append(item)
        elif t == "restored":
            restored = e["data"]
        elif t == "fixture_final":
            final = e["data"]
        elif t == "identity":
            identity.append(e["data"])
    out["entryTypes"] = types
    out["markResults"] = mark_results
    out["diagResults"] = diag_results[-4:]
    out["identityEvents"] = identity[:4]
    out["restored"] = restored
    out["fixtureFinal"] = final
    out["restoreFinalEqual"] = bool(restored and final
                                    and restored.get("sha256") == final.get("sampleSha256"))
    out["markGreen"] = bool(mark_results) and all(
        r["isError"] is False for r in mark_results)
    # comment / write check for suppress
    out["sampleEnd"] = sh("sha256sum %s/sample.ts" % PROJECT, timeout=60).strip()

    # ---------- session JSONL + engine log + screenshot ----------
    slug = ("files/pihome/sessions/"
            "--storage-emulated-0-Android-data-com.pipocket.pipoc.ds2r4.debug-files-project-ds2r4--")
    listing = run_as("ls -t %s" % slug, timeout=60)
    sessions = [s.strip() for s in listing.splitlines() if s.strip().endswith(".jsonl")][:2]
    out["sessions"] = {}
    for name in sessions:
        raw = run_as("cat %s/%s" % (slug, name), timeout=120)
        local = os.path.join(R6RAW, "session-%s-%s" % (attempt, name))
        with open(local, "w", encoding="utf-8", newline="\n") as f:
            f.write(raw)
        out["sessions"][name] = {"path": local, "bytes": len(raw.encode()),
                                 "sha256": sha256_file(local)}
    log_local = os.path.join(R6RAW, "engine-log-%s.log" % attempt)
    with open(log_local, "w", encoding="utf-8", newline="\n") as f:
        f.write(engine_log())
    out["engineLogDurable"] = {"path": log_local, "bytes": os.path.getsize(log_local),
                               "sha256": sha256_file(log_local)}
    shot = screenshot("d12-final")
    if shot:
        out.setdefault("screenshots", []).append(shot)
        dst = os.path.join(R6RAW, "screenshot-%s.png" % attempt)
        with open(dst, "wb") as f:
            f.write(open(shot, "rb").read())
        out["screenshotDurable"] = {"path": dst, "sha256": sha256_file(dst),
                                    "bytes": os.path.getsize(dst)}
    _write(out)


def _write(out):
    attempt = out["attempt"]
    path = os.path.join(ROOT, "checks", "P10-R6-attempt-%s.json" % attempt)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    summary_keys = ("attempt", "problems", "engineStarted", "fixtureReady",
                    "lspActiveThisEngine", "composerFound", "composerTextAttempt1",
                    "composerTextAttempt2", "composerReadbackOK", "messageReceived",
                    "eventsBytes", "fixtureFinalSeen", "restoredSeen", "markGreen",
                    "markResults", "identityEvents", "restored", "fixtureFinal",
                    "restoreFinalEqual", "eventsDurable", "sessions", "sampleEnd")
    print(json.dumps({k: out.get(k) for k in summary_keys}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

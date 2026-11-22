#!/usr/bin/env python
"""P9-8: robust engine start + /cd workspace entry.

Fixes the two observed flakiness sources:
 * engine page not rendered yet when tapping -> poll dumps until the button exists;
 * `input text` may truncate a long path -> type in chunks and verify the composer's
   actual text from a fresh dump, appending only what is missing.

Read-only taps are all preceded by fresh dumps. Records every attempt.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
SDK = r"D:\Android\sdk"
ADB = os.path.join(SDK, "platform-tools", "adb.exe")
SERIAL = "emulator-5608"
PKG = "com.pipocket.pipoc.ds2r4.debug"
DEV = os.path.join(ROOT, "work", "device")
OUT = os.path.join(ROOT, "checks", "P9-start-and-ws.json")
REMOTE = "/sdcard/ds2r4"
PROJECT = "/storage/emulated/0/Android/data/%s/files/project-ds2r4" % PKG
CMD = "/cd " + PROJECT


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def adb(args, timeout=180):
    cp = subprocess.run([ADB, "-s", SERIAL] + args, stdin=subprocess.DEVNULL,
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
    return {"exit": cp.returncode,
            "stdout": cp.stdout.decode("utf-8", "replace"),
            "stderr": cp.stderr.decode("utf-8", "replace")}


def sh(cmd, timeout=180):
    return adb(["shell", cmd], timeout=timeout)


def run_as(cmd, timeout=120):
    return sh("run-as %s sh -c '%s'" % (PKG, cmd.replace("'", "'\"'\"'")), timeout=timeout)


def dump(name):
    os.makedirs(DEV, exist_ok=True)
    sh("mkdir -p " + REMOTE, timeout=60)
    sh("uiautomator dump %s/%s.xml" % (REMOTE, name), timeout=120)
    local = os.path.join(DEV, name + ".xml")
    adb(["pull", "%s/%s.xml" % (REMOTE, name), local], timeout=180)
    if not os.path.exists(local):
        return []
    text = open(local, "r", encoding="utf-8", errors="replace").read()
    nodes = []
    for m in re.finditer(r"<node[^>]*>", text):
        raw = m.group(0)

        def attr(key):
            hit = re.search(key + r'="([^"]*)"', raw)
            return hit.group(1) if hit else ""

        bounds = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', raw)
        nodes.append({"text": attr("text"), "desc": attr("content-desc"),
                      "cls": attr("class"), "hint": attr("hint"),
                      "clickable": 'clickable="true"' in raw,
                      "bounds": [int(x) for x in bounds.groups()] if bounds else None})
    return nodes


def find(nodes, needle, clickable=True, cls=None):
    return [n for n in nodes
            if (n["clickable"] or not clickable)
            and (needle in (n["text"] + " " + n["desc"] + " " + n["hint"]))
            and (cls is None or cls in n["cls"])]


def tap(node):
    b = node["bounds"]
    return sh("input tap %d %d" % ((b[0] + b[2]) // 2, (b[1] + b[3]) // 2), timeout=60)


def screenshot(name):
    sh("screencap -p %s/%s.png" % (REMOTE, name), timeout=120)
    local = os.path.join(DEV, name + ".png")
    adb(["pull", "%s/%s.png" % (REMOTE, name), local], timeout=180)
    return {"name": name, "path": local,
            "bytes": os.path.getsize(local) if os.path.exists(local) else 0,
            "sha256": sha256_file(local) if os.path.exists(local) else None}


def wait_nodes(timeout=120, min_named=8):
    deadline = time.time() + timeout
    nodes = []
    while time.time() < deadline:
        nodes = dump("w-%d" % (int(time.time() * 1000) % 100000))
        if len([n for n in nodes if n["text"] or n["desc"]]) >= min_named:
            return nodes
        time.sleep(3)
    return nodes


def main():
    os.makedirs(DEV, exist_ok=True)
    out = {"serial": SERIAL, "package": PKG, "project": PROJECT, "command": CMD,
           "steps": [], "screenshots": [], "problems": []}

    def rec(name, r):
        out["steps"].append({"name": name, "exit": r.get("exit"),
                             "stdout": (r.get("stdout") or "")[-2000:]})
        return r

    # ---------- 1. clean app launch, engine page + start ----------
    rec("force-stop-app", sh("am force-stop %s" % PKG))
    time.sleep(2)
    rec("start-app", sh("am start -n %s/com.pipocket.pipocket.MainActivity" % PKG))
    nodes = wait_nodes(150)
    engine_tab = find(nodes, "引擎")
    if engine_tab:
        rec("tap-engine-tab", tap(engine_tab[0]))
    page = []
    for i in range(30):
        time.sleep(3)
        page = dump("eng-%d" % i)
        if find(page, "启动引擎") or find(page, "引擎运行中") or find(page, "停止引擎"):
            break
    out["enginePageFound"] = bool(page)
    out["enginePageButtons"] = {
        "start": [n["desc"] for n in find(page, "启动引擎")][:2],
        "running": [n["desc"] for n in find(page, "引擎运行中")][:2],
        "stop": [n["desc"] for n in find(page, "停止引擎")][:2],
    }
    running = bool(find(page, "引擎运行中"))
    if not running and not find(page, "启动引擎") and find(page, "停止引擎"):
        # App lifecycle wedged in a transient stop state: restore a clean process and retry once
        out["recoveredFromWedgedState"] = True
        rec("recover-force-stop", sh("am force-stop %s" % PKG))
        time.sleep(3)
        rec("recover-start", sh("am start -n %s/com.pipocket.pipocket.MainActivity" % PKG))
        nodes = wait_nodes(150)
        tab = find(nodes, "引擎")
        if tab:
            rec("recover-tap-engine", tap(tab[0]))
        for i in range(30):
            time.sleep(3)
            page = dump("eng-r-%d" % i)
            if find(page, "启动引擎") or find(page, "引擎运行中"):
                break
        out["enginePageButtonsAfterRecovery"] = {
            "start": [n["desc"] for n in find(page, "启动引擎")][:2],
            "running": [n["desc"] for n in find(page, "引擎运行中")][:2],
        }
        running = bool(find(page, "引擎运行中"))
    if not running:
        start = find(page, "启动引擎")
        if not start:
            out["problems"].append("start-button-missing")
        else:
            rec("tap-start", tap(start[0]))
            for i in range(50):
                time.sleep(5)
                page = dump("run-%d" % i)
                if find(page, "引擎运行中"):
                    running = True
                    break
    out["engineRunning"] = running
    out["engineActive"] = (run_as("cat files/engine_active 2>/dev/null || echo NO", timeout=60)
                           .get("stdout") or "").strip()
    ps = sh("ps -A -o PID,ARGS", timeout=60).get("stdout") or ""
    out["rpcProcesses"] = [l.strip()[:300] for l in ps.splitlines() if "cli.js" in l][:5]
    out["screenshots"].append(screenshot("s20-engine"))

    # ---------- 2. chat composer + chunked /cd ----------
    if running:
        nodes = wait_nodes(60)
        chat = find(nodes, "聊天")
        if chat:
            rec("tap-chat", tap(chat[0]))
            time.sleep(3)
        nodes = wait_nodes(60)
        composer = find(nodes, "输入消息", clickable=None, cls="android.widget.EditText") or find(
            nodes, "输入消息", clickable=None)
        out["composer"] = composer[:2]
        if not composer:
            out["problems"].append("composer-missing")
        else:
            rec("tap-composer", tap(composer[0]))
            time.sleep(1)
            typed = ""
            textUnavailable = False
            for attempt in range(4):
                nodes = dump("typed-%d" % attempt)
                edit = find(nodes, "输入消息", clickable=None, cls="android.widget.EditText")
                current = edit[0]["text"] if edit else ""
                if attempt == 0 and not current and not typed:
                    # Flutter semantic text may not expose the field value; type once and
                    # rely on the UI echo for verification instead of retyping blindly.
                    chunk = CMD.replace(" ", "%s")
                    rec("type0", sh("input text '%s'" % chunk.replace("'", ""), timeout=60))
                    time.sleep(1)
                    textUnavailable = True
                    break
                if current == CMD:
                    typed = current
                    break
                if CMD.startswith(current):
                    todo = CMD[len(current):]
                else:
                    todo = CMD
                    rec("clear", sh("input keyevent --longpress 67 67 67 67 67 67 67 67", timeout=60))
                chunk = todo[:36].replace(" ", "%s")
                rec("type%d" % attempt, sh("input text '%s'" % chunk.replace("'", ""), timeout=60))
                time.sleep(1)
            out["typedCommand"] = typed
            out["composerTextUnavailable"] = textUnavailable
            out["screenshotTyped"] = screenshot("s21-typed")
            if typed != CMD and not textUnavailable:
                out["problems"].append("composer-text-mismatch")
            else:
                rec("send", sh("input keyevent 66", timeout=60))
                cwd = None
                for i in range(40):
                    time.sleep(3)
                    nodes = dump("cd-%d" % i)
                    texts = [n["text"] for n in nodes if n["text"]] + [
                        "%s" % n["desc"] for n in nodes if n["desc"]]
                    out.setdefault("polls", []).append(
                        {"i": i, "echo": [t for t in texts if any(
                            k in t for k in ("工作区", "进入", "目录", "/cd", "引擎"))][:8]})
                    log = (run_as("cat files/logs/engine-2026-11-06.log 2>/dev/null | grep '引擎启动'",
                                  timeout=60).get("stdout") or "")
                    cwds = re.findall(r"cwd=([^\s）)]+)", log)
                    if cwds:
                        cwd = cwds[-1]
                    if cwd == PROJECT:
                        break
                out["engineCwd"] = cwd
                out["screenshotAfter"] = screenshot("s22-cd")
    out["prefs"] = run_as(
        "cat /data/data/%s/shared_prefs/FlutterSharedPreferences.xml 2>/dev/null || echo NOPREFS"
        % PKG, timeout=60).get("stdout")
    out["sessionDirs"] = run_as("ls files/pihome/sessions 2>/dev/null", timeout=60).get("stdout")
    out["ok"] = (out.get("engineRunning") is True and out.get("engineCwd") == PROJECT
                 and not out["problems"])
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps({
        "result": OUT,
        "enginePageButtons": out["enginePageButtons"],
        "engineRunning": out.get("engineRunning"),
        "engineActive": out.get("engineActive"),
        "rpcProcesses": out["rpcProcesses"],
        "composer": out.get("composer"),
        "typedCommand": out.get("typedCommand"),
        "polls": out.get("polls", [])[-4:],
        "engineCwd": out.get("engineCwd"),
        "prefs": (out.get("prefs") or "")[-1500:],
        "sessionDirs": out["sessionDirs"],
        "screenshots": out["screenshots"],
        "problems": out["problems"],
        "ok": out["ok"],
    }, ensure_ascii=False, indent=2))
    sys.exit(0 if out["ok"] else 1)


if __name__ == "__main__":
    main()

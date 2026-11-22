#!/usr/bin/env python
"""P9-1: create a real project workspace and enter it through the actual App /cd path.

Chain under test: chat composer -> local /cd command -> SessionManager.enterWorkspace ->
WorkspaceManager.saveWorkspace(setCurrentPath + cwdOverride) -> EngineService restart with
cwdOverride -> pi session directory for the new cwd.

Evidence: written fixture files (sha verified), composer text, UI echo, shared_prefs
current workspace, engine log cwd line, sessions dir for the project slug, engine pid/env.
"""
import base64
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
CFG = os.path.join(ROOT, "work", "device-config")
OUT = os.path.join(ROOT, "checks", "P9-workspace.json")
REMOTE = "/sdcard/ds2r4"
NONCE = "ds2r4-ws-" + hashlib.sha256(str(time.time()).encode()).hexdigest()[:10]
EXT_PROJECT = "/storage/emulated/0/Android/data/%s/files/project-ds2r4" % PKG
INT_PROJECT = "/data/user/0/%s/files/workspace-ds2r4" % PKG


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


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


def run_as(cmd, timeout=180):
    return sh("run-as %s sh -c '%s'" % (PKG, cmd.replace("'", "'\"'\"'")), timeout=timeout)


def quote(s):
    return "'" + s.replace("'", "'\"'\"'") + "'"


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


def find(nodes, needle, clickable=None, cls=None):
    hits = []
    for n in nodes:
        if needle not in (n["text"] + " " + n["desc"] + " " + n["hint"]):
            continue
        if clickable is not None and n["clickable"] != clickable:
            continue
        if cls and cls not in n["cls"]:
            continue
        hits.append(n)
    return hits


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


def write_remote(rel, data, base="/data/user/0/%s" % PKG):
    enc = base64.b64encode(data).decode("ascii")
    parent = os.path.dirname(rel)
    if parent:
        run_as("mkdir -p " + quote(parent), timeout=60)
    res = run_as("printf '%%s' '%s' | base64 -d > %s" % (enc, quote(rel)), timeout=120)
    verify = run_as("sha256sum " + quote(rel), timeout=60)
    got = (verify.get("stdout") or "").strip().split(" ")[0]
    return {"rel": rel, "exit": res["exit"], "expected": sha256_bytes(data),
            "got": got, "match": got == sha256_bytes(data)}


def main():
    os.makedirs(DEV, exist_ok=True)
    os.makedirs(CFG, exist_ok=True)
    out = {"serial": SERIAL, "package": PKG, "nonce": NONCE,
           "externalCandidate": EXT_PROJECT, "internalCandidate": INT_PROJECT,
           "steps": [], "screenshots": [], "problems": []}
    t0 = time.monotonic()

    def rec(name, result):
        entry = {"name": name, "exit": result.get("exit"),
                 "stdout": (result.get("stdout") or "")[-3000:],
                 "stderr": (result.get("stderr") or "")[-600:]}
        out["steps"].append(entry)
        return entry

    # 1. create the project dir: external app dir first, internal fallback
    rec("mkdir-ext", sh("mkdir -p " + quote(EXT_PROJECT), timeout=120))
    probe = run_as("test -w %s && echo W || echo NW" % quote(EXT_PROJECT), timeout=60)
    out["extWritable"] = (probe.get("stdout") or "").strip()
    project = EXT_PROJECT
    if out["extWritable"] != "W":
        rec("mkdir-int", run_as("mkdir -p " + quote(INT_PROJECT), timeout=60))
        project = INT_PROJECT
    out["project"] = project
    # 2. project fixtures (fixture root = engine cwd in P9/P10)
    files = {
        "run-id.txt": (NONCE + "\n").encode(),
        "run-nonce.txt": (hashlib.sha256(NONCE.encode()).hexdigest() + "\n").encode(),
        "series-id.txt": ("ds2r4-series\n").encode(),
        "sample.ts": (
            "export function alpha(x: number): number {\n"
            "  return x + 1;\n"
            "}\n"
            "export const beta = alpha(41);\n"
            "export interface Gamma { value: number; label: string; }\n"
            "export const gamma: Gamma = { value: 42, label: 'answer' };\n"
        ).encode(),
        "sample.initial.ts": (
            "export function alpha(x: number): number {\n"
            "  return x + 1;\n"
            "}\n"
            "export const beta = alpha(41);\n"
            "export interface Gamma { value: number; label: string; }\n"
            "export const gamma: Gamma = { value: 42, label: 'answer' };\n"
        ).encode(),
        "package.json": json.dumps(
            {"name": "ds2r4-project", "version": "1.0.0", "private": True}).encode(),
        "tsconfig.json": json.dumps(
            {"compilerOptions": {"strict": True, "target": "ES2020",
                                 "module": "commonjs", "noEmit": True},
             "include": ["*.ts"]}).encode(),
        "device-events.jsonl": b"",
    }
    out["writes"] = []
    for rel, data in files.items():
        out["writes"].append(write_remote(project + "/" + rel, data))
    if not all(w["match"] for w in out["writes"]):
        out["problems"].append("project-write-verification-failed")
    out["projectListing"] = run_as("ls -la " + quote(project), timeout=60).get("stdout")
    # 3. launch the App and wait for a live UI
    rec("force-stop", sh("am force-stop %s" % PKG, timeout=120))
    time.sleep(2)
    rec("start", sh("am start -n %s/com.pipocket.pipocket.MainActivity" % PKG, timeout=180))
    out["t_app_launch"] = round(time.monotonic() - t0, 2)
    nodes = []
    for i in range(40):
        time.sleep(3)
        nodes = dump("ws-wait-%d" % i)
        named = [n for n in nodes if n["text"] or n["desc"]]
        if len(named) >= 8:
            break
    out["firstFrameSec"] = round(time.monotonic() - t0, 2)
    # make sure we are on the chat tab (composer lives there)
    chat_hits = find(nodes, "聊天", clickable=True)
    composer = find(nodes, "输入消息", cls="android.widget.EditText") or find(
        nodes, "输入消息")
    if not composer and chat_hits:
        rec("tap-chat", tap(chat_hits[0]))
        time.sleep(3)
        nodes = dump("ws-chat")
        composer = find(nodes, "输入消息", cls="android.widget.EditText") or find(
            nodes, "输入消息")
    out["composer"] = composer[:3]
    if not composer:
        out["problems"].append("composer-not-found")
    else:
        rec("tap-composer", tap(composer[0]))
        time.sleep(1)
        text = "/cd " + project
        # adb input text: spaces are %s, no other shell metacharacters in the path
        rec("type-cd", sh("input text '%s'" % text.replace(" ", "%s"), timeout=60))
        time.sleep(1)
        out["screenshotTyped"] = screenshot("s10-cd-typed")
        rec("send-cd", sh("input keyevent 66", timeout=60))
        echo = []
        engine_cwd = None
        for i in range(40):
            time.sleep(3)
            nodes = dump("ws-cd-%d" % i)
            texts = [n["text"] for n in nodes if n["text"]] + [
                n["desc"] for n in nodes if n["desc"]]
            echo = [t for t in texts if any(k in t for k in
                                            ("工作区", "进入", "引擎", "目录", "/cd"))][:20]
            out.setdefault("cdPolls", []).append({"i": i, "echo": echo[:8]})
            log = run_as("cat files/logs/engine-2026-11-06.log 2>/dev/null | grep '引擎启动' | tail -2",
                         timeout=60)
            line = (log.get("stdout") or "").strip()
            if line:
                m = re.search(r"cwd=([^）)]+)", line)
                engine_cwd = m.group(1) if m else None
            if engine_cwd and engine_cwd != "/data/user/0/%s/files" % PKG:
                break
        out["engineCwdAfterCd"] = engine_cwd
        out["cdEcho"] = echo
        out["screenshotAfterCd"] = screenshot("s11-cd-applied")
    # 4. persistence + session dir evidence
    out["prefsFile"] = run_as(
        "cat /data/data/%s/shared_prefs/FlutterSharedPreferences.xml 2>/dev/null || echo NOPREFS"
        % PKG, timeout=60).get("stdout")
    out["sessionDirs"] = run_as("ls files/pihome/sessions 2>/dev/null", timeout=60).get("stdout")
    out["engineLogCwd"] = run_as(
        "cat files/logs/engine-2026-11-06.log 2>/dev/null | grep '引擎启动' | tail -2",
        timeout=60).get("stdout")
    out["enginePids"] = sh("ps -A -o PID,PPID,ARGS", timeout=60).get("stdout")
    out["uiAfter"] = [n["desc"] for n in nodes if n["desc"]][:30]
    out["ok"] = (not out["problems"]) and out.get("engineCwdAfterCd") == out["project"]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps({
        "result": OUT,
        "project": out["project"],
        "extWritable": out["extWritable"],
        "firstFrameSec": out["firstFrameSec"],
        "composer": out["composer"],
        "cdPolls": out.get("cdPolls", [])[-3:],
        "engineCwdAfterCd": out.get("engineCwdAfterCd"),
        "cdEcho": out.get("cdEcho"),
        "prefs": (out["prefsFile"] or "")[-1500:],
        "sessionDirs": out["sessionDirs"],
        "engineLogCwd": out["engineLogCwd"],
        "screenshots": out["screenshots"],
        "problems": out["problems"],
        "ok": out["ok"],
    }, ensure_ascii=False, indent=2))
    sys.exit(0 if out["ok"] else 1)


if __name__ == "__main__":
    main()

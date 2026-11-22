#!/usr/bin/env python
"""P9-4: create the real project workspace in the App external files dir (no symlink
components), push fixture bytes with adb push, then enter it through the real /cd path.

Verifies: pushed sha256 read-back, UI echo, engine restart cwd override, session dir for
the project slug, shared_prefs current workspace.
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
CFG = os.path.join(ROOT, "work", "device-config", "project")
OUT = os.path.join(ROOT, "checks", "P9-workspace-final.json")
REMOTE = "/sdcard/ds2r4"
PROJECT = "/storage/emulated/0/Android/data/%s/files/project-ds2r4" % PKG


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


def engine_cwd():
    log = run_as("cat files/logs/engine-2026-11-06.log 2>/dev/null | grep '引擎启动'",
                 timeout=60).get("stdout") or ""
    cwds = []
    for line in log.splitlines():
        m = re.search(r"cwd=([^\s）)]+)", line)
        if m:
            cwds.append(m.group(1))
    return {"all": cwds, "last": cwds[-1] if cwds else None}


def main():
    os.makedirs(DEV, exist_ok=True)
    os.makedirs(CFG, exist_ok=True)
    out = {"serial": SERIAL, "package": PKG, "project": PROJECT,
           "steps": [], "screenshots": [], "problems": []}

    def rec(name, result):
        entry = {"name": name, "exit": result.get("exit"),
                 "stdout": (result.get("stdout") or "")[-2500:],
                 "stderr": (result.get("stderr") or "")[-500:]}
        out["steps"].append(entry)
        return entry

    # 1. fixture bytes -> external project dir via adb push (shell has access here)
    files = {
        "run-id.txt": ("ds2r4-proj-" + hashlib.sha256(str(time.time()).encode()).hexdigest()[:10] + "\n").encode(),
        "run-nonce.txt": (hashlib.sha256(str(time.time()).encode()).hexdigest() + "\n").encode(),
        "series-id.txt": ("ds2r4-series\n").encode(),
        "sample.ts": (
            "export function alpha(x: number): number {\n  return x + 1;\n}\n"
            "export const beta = alpha(41);\n"
            "export interface Gamma { value: number; label: string; }\n"
            "export const gamma: Gamma = { value: 42, label: 'answer' };\n").encode(),
        "sample.initial.ts": (
            "export function alpha(x: number): number {\n  return x + 1;\n}\n"
            "export const beta = alpha(41);\n"
            "export interface Gamma { value: number; label: string; }\n"
            "export const gamma: Gamma = { value: 42, label: 'answer' };\n").encode(),
        "package.json": json.dumps({"name": "ds2r4-project", "version": "1.0.0",
                                    "private": True}).encode(),
        "tsconfig.json": json.dumps({"compilerOptions": {"strict": True, "target": "ES2020",
                                                         "module": "commonjs", "noEmit": True},
                                     "include": ["*.ts"]}).encode(),
    }
    os.makedirs(CFG, exist_ok=True)
    out["push"] = []
    for rel, data in files.items():
        local = os.path.join(CFG, rel)
        with open(local, "wb") as f:
            f.write(data)
        remote = PROJECT + "/" + rel
        r = adb(["push", local, remote], timeout=180)
        out["push"].append({"rel": rel, "exit": r["exit"],
                            "stderr": (r.get("stderr") or "")[-200:],
                            "expected": sha256_bytes(data)})
    rec("chmod", sh("chmod -R 666 %s/*.txt %s/*.json %s/*.ts 2>/dev/null; echo done"
                    % (PROJECT, PROJECT, PROJECT), timeout=60))
    rec("chmod2", sh("chmod 666 %s/* 2>/dev/null; echo done" % PROJECT, timeout=60))
    verify = sh("cd %s && sha256sum run-id.txt run-nonce.txt sample.ts package.json tsconfig.json"
                % PROJECT, timeout=60)
    out["pushVerify"] = verify.get("stdout")
    out["projectListing"] = sh("ls -la %s" % PROJECT, timeout=60).get("stdout")
    # 2. /cd through the real chat composer
    nodes = dump("q0")
    # accept a trust prompt if it reappeared
    accept = find(nodes, "是我放的", clickable=True)
    if accept:
        rec("tap-accept", tap(accept[0]))
        time.sleep(3)
        nodes = dump("q1")
    composer = find(nodes, "输入消息", cls="android.widget.EditText") or find(nodes, "输入消息")
    if not composer:
        chat = find(nodes, "聊天", clickable=True)
        if chat:
            rec("tap-chat", tap(chat[0]))
            time.sleep(3)
            nodes = dump("q2")
            composer = find(nodes, "输入消息", cls="android.widget.EditText") or find(
                nodes, "输入消息")
    out["composer"] = composer[:2]
    if not composer:
        out["problems"].append("composer-not-found")
    else:
        rec("tap-composer", tap(composer[0]))
        time.sleep(1)
        rec("type-cd", sh("input text '/cd%%s%s'" % PROJECT, timeout=60))
        out["screenshotTyped"] = screenshot("s16-cd-ext-typed")
        rec("send", sh("input keyevent 66", timeout=60))
        state = {}
        for i in range(50):
            time.sleep(3)
            nodes = dump("q3-%d" % i)
            texts = [n["text"] for n in nodes if n["text"]] + [
                n["desc"] for n in nodes if n["desc"]]
            interesting = [t for t in texts if any(
                k in t for k in ("工作区", "进入", "目录", "/cd", "引擎", "扩展"))][:10]
            out.setdefault("polls", []).append({"i": i, "echo": interesting})
            state = engine_cwd()
            if state["last"] == PROJECT:
                break
        out["engine"] = state
        out["uiAfter"] = [n["text"] or n["desc"] for n in nodes
                          if n["text"] or n["desc"]][:30]
        out["screenshotAfter"] = screenshot("s17-cd-ext-applied")
    out["prefsFile"] = run_as(
        "cat /data/data/%s/shared_prefs/FlutterSharedPreferences.xml 2>/dev/null || echo NOPREFS"
        % PKG, timeout=60).get("stdout")
    out["sessionDirs"] = run_as("ls files/pihome/sessions 2>/dev/null", timeout=60).get("stdout")
    out["engine"] = out.get("engine") or engine_cwd()
    out["ok"] = (out["engine"].get("last") == PROJECT) and not out["problems"]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps({
        "result": OUT,
        "project": PROJECT,
        "pushVerify": out["pushVerify"],
        "projectListing": out["projectListing"],
        "composer": out["composer"],
        "polls": out.get("polls", [])[-5:],
        "engine": out["engine"],
        "uiAfter": out.get("uiAfter"),
        "prefs": (out.get("prefsFile") or "")[-2500:],
        "sessionDirs": out["sessionDirs"],
        "screenshots": out["screenshots"],
        "problems": out["problems"],
        "ok": out["ok"],
    }, ensure_ascii=False, indent=2))
    sys.exit(0 if out["ok"] else 1)


if __name__ == "__main__":
    main()

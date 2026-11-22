#!/usr/bin/env python
"""P8-5: install engine assets through the real UI, write App-side config/fixtures,
start the engine through the real UI, and collect engine/lens/P6 evidence.

Safety: every tap is preceded by a fresh uiautomator dump; app-private files are written
with a base64 pipeline (no binary through ADB stdin) and verified with sha256sum; only
this task's own emulator/package is touched.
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
OUT = os.path.join(ROOT, "checks", "P8-engine.json")
REMOTE = "/sdcard/ds2r4"
NONCE = "ds2r4-" + hashlib.sha256(str(time.time()).encode()).hexdigest()[:12]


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
    return {"argv": args, "exit": cp.returncode,
            "stdout": cp.stdout.decode("utf-8", "replace"),
            "stderr": cp.stderr.decode("utf-8", "replace")}


def sh(cmd, timeout=180):
    return adb(["shell", cmd], timeout=timeout)


def run_as(cmd, timeout=180):
    return sh("run-as %s sh -c %s" % (PKG, shell_quote(cmd)), timeout=timeout)


def shell_quote(s):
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


def find(nodes, needle, clickable=True):
    return [n for n in nodes
            if (n["clickable"] or not clickable)
            and needle in (n["text"] + " " + n["desc"] + " " + n["hint"])]


def tap(node):
    b = node["bounds"]
    return sh("input tap %d %d" % ((b[0] + b[2]) // 2, (b[1] + b[3]) // 2), timeout=60)


def screenshot(name):
    os.makedirs(DEV, exist_ok=True)
    sh("screencap -p %s/%s.png" % (REMOTE, name), timeout=120)
    local = os.path.join(DEV, name + ".png")
    adb(["pull", "%s/%s.png" % (REMOTE, name), local], timeout=180)
    return {"name": name, "path": local,
            "bytes": os.path.getsize(local) if os.path.exists(local) else 0,
            "sha256": sha256_file(local) if os.path.exists(local) else None}


def write_remote(rel, data):
    """Write one app-private file via base64 pipeline and verify sha256sum."""
    enc = base64.b64encode(data).decode("ascii")
    parent = os.path.dirname(rel)
    if parent:
        run_as("mkdir -p '%s'" % parent, timeout=60)
    cmd = "printf '%%s' '%s' | base64 -d > '%s'" % (enc, rel)
    res = run_as(cmd, timeout=120)
    verify = run_as("sha256sum '%s'" % rel, timeout=60)
    got = (verify.get("stdout") or "").strip().split(" ")[0] if verify.get("stdout") else ""
    return {"rel": rel, "exit": res["exit"], "expectedSha256": sha256_bytes(data),
            "gotSha256": got, "match": got == sha256_bytes(data),
            "stderr": (res.get("stderr") or "")[-300:]}


def main():
    os.makedirs(DEV, exist_ok=True)
    os.makedirs(CFG, exist_ok=True)
    out = {"serial": SERIAL, "package": PKG, "nonce": NONCE, "steps": [],
           "screenshots": [], "problems": []}

    def rec(name, result):
        entry = {"name": name, "exit": result.get("exit"),
                 "stdout": (result.get("stdout") or "")[-4000:],
                 "stderr": (result.get("stderr") or "")[-600:]}
        out["steps"].append(entry)
        return entry

    # ---------- 1. install engine assets through the real UI ----------
    nodes = dump("e0-engine")
    install_hits = find(nodes, "安装引擎资产")
    out["installHits"] = install_hits[:4]
    if not install_hits:
        out["problems"].append("install-button-not-found")
    else:
        rec("tap-install", tap(install_hits[0]))
        marker = ""
        for i in range(90):
            time.sleep(4)
            r = run_as("cat files/.engine-assets-active.json", timeout=60)
            marker = (r.get("stdout") or "").strip()
            node_names = [n["desc"] for n in dump("e1-wait") if n["desc"]]
            out.setdefault("installPolls", []).append(
                {"i": i, "marker": marker[:200], "hasStart": any("启动引擎" in d for d in node_names)})
            if marker.startswith("{") and "assetVersion" in marker:
                break
        out["markerText"] = marker
        if not marker.startswith("{"):
            out["problems"].append("engine-marker-not-written")
    out["screenshots"].append(screenshot("s6-installed"))
    nodes = dump("e2-installed")
    out["stateAfterInstall"] = {
        "clickable": [n for n in nodes if n["clickable"]][:40],
        "descs": [n["desc"] for n in nodes if n["desc"]][:60],
        "texts": [n["text"] for n in nodes if n["text"]][:60],
    }
    start_hits = find(nodes, "启动引擎")
    out["startHits"] = start_hits[:4]

    # ---------- 2. write App-side config and P9 fixtures (base64, verified) ----------
    files = {
        "files/pihome/settings.json": json.dumps(
            {"defaultThinkingLevel": "off",
             "packages": ["npm:pi-lens@4.4.8"]}).encode(),
        "files/engine_args.json": json.dumps(
            {"diagCompactFrames": True, "env": {"PI_LENS_DEBUG": "1"}}).encode(),
        "files/run-id.txt": (NONCE + "\n").encode(),
        "files/run-nonce.txt": (hashlib.sha256(NONCE.encode()).hexdigest() + "\n").encode(),
        "files/series-id.txt": ("ds2r4-series\n").encode(),
        "files/sample.ts": (
            "export function alpha(x: number): number {\n"
            "  return x + 1;\n"
            "}\n"
            "export const beta = alpha(41);\n"
            "export interface Gamma { value: number; label: string; }\n"
            "export const gamma: Gamma = { value: 42, label: 'answer' };\n"
        ).encode(),
        "files/sample.initial.ts": (
            "export function alpha(x: number): number {\n"
            "  return x + 1;\n"
            "}\n"
            "export const beta = alpha(41);\n"
            "export interface Gamma { value: number; label: string; }\n"
            "export const gamma: Gamma = { value: 42, label: 'answer' };\n"
        ).encode(),
        "files/package.json": json.dumps(
            {"name": "ds2r4-project", "version": "1.0.0", "private": True}).encode(),
        "files/tsconfig.json": json.dumps(
            {"compilerOptions": {"strict": True, "target": "ES2020",
                                 "module": "commonjs", "noEmit": True},
             "include": ["*.ts"]}).encode(),
    }
    local_manifest = {}
    for rel, data in files.items():
        local = os.path.join(CFG, rel.replace("/", "__"))
        with open(local, "wb") as f:
            f.write(data)
        local_manifest[rel] = {"bytes": len(data), "sha256": sha256_bytes(data)}
    out["writes"] = [write_remote(rel, data) for rel, data in files.items()]
    if not all(w["match"] for w in out["writes"]):
        out["problems"].append("config-write-verification-failed")
    out["readBack"] = {
        "settings": run_as("cat files/pihome/settings.json", timeout=60).get("stdout"),
        "engineArgs": run_as("cat files/engine_args.json", timeout=60).get("stdout"),
        "runId": run_as("cat files/run-id.txt", timeout=60).get("stdout"),
        "sha": run_as("sha256sum files/run-id.txt files/sample.ts files/pihome/settings.json",
                      timeout=60).get("stdout"),
    }
    # lens state before engine start (should not be installed yet)
    out["lensBefore"] = {
        "assets": run_as("ls files/ | grep lens || true", timeout=60).get("stdout"),
        "log": run_as("ls files/logs 2>/dev/null || echo NOLOG", timeout=60).get("stdout"),
    }

    # ---------- 3. start engine through the real UI ----------
    nodes = dump("e3-ready")
    start_hits = find(nodes, "启动引擎")
    out["startHits"] = start_hits[:4]
    if not start_hits:
        out["problems"].append("start-button-not-found")
    else:
        rec("tap-start", tap(start_hits[0]))
        engine_log = ""
        engine_pids = []
        for i in range(60):
            time.sleep(5)
            r = run_as("ls files/logs 2>/dev/null", timeout=60)
            listing = (r.get("stdout") or "").strip()
            ps = sh("ps -A -o PID,PPID,ARGS", timeout=60).get("stdout") or ""
            pids = []
            for line in ps.splitlines():
                if ("libnode" in line or "ndk_translation" in line
                        or "pi-apk" in line) and "grep" not in line:
                    parts = line.split()
                    if parts and parts[0].isdigit():
                        pids.append({"pid": parts[0], "line": line.strip()[:300]})
            active = run_as("ls files/engine_active 2>/dev/null || echo NO", timeout=60)
            out.setdefault("startPolls", []).append(
                {"i": i, "logs": listing[-200:], "pids": pids[-4:],
                 "engineActive": (active.get("stdout") or "").strip()})
            if listing and listing != "NOLOG" and pids:
                engine_pids = pids
                break
        out["enginePids"] = engine_pids[-6:]
        # newest engine log
        r = run_as("ls -t files/logs 2>/dev/null | head -3", timeout=60)
        logs = [x for x in (r.get("stdout") or "").splitlines() if x.strip()]
        out["logFiles"] = logs
        if logs:
            engine_log = run_as("cat 'files/logs/%s'" % logs[0].strip(), timeout=120).get("stdout") or ""
            out["engineLogTail"] = engine_log[-12000:]
        # child process cmdline/environ (RPC entry + heap budget evidence)
        out["children"] = []
        for item in engine_pids[-3:]:
            pid = item["pid"]
            cmdline = run_as("tr '\\0' ' ' < /proc/%s/cmdline 2>/dev/null || echo NO" % pid,
                             timeout=60)
            environ = run_as("tr '\\0' '\\n' < /proc/%s/environ 2>/dev/null | grep -E '^(NODE_OPTIONS|PIPOCKET_LENS_TOOLS_DIR|PIPOCKET_LENS_PACKAGE_ROOT|PI_CODING_AGENT_DIR|TMPDIR)=' || echo NO"
                             % pid, timeout=60)
            out["children"].append({"pid": pid,
                                    "cmdline": (cmdline.get("stdout") or "").strip()[:1500],
                                    "environ": (environ.get("stdout") or "").strip()[:2000]})
        # lens managed tree after engine start
        out["lensAfter"] = {
            "assets": run_as("ls -la files/pipocket-lens-assets 2>/dev/null || echo NONE", timeout=60).get("stdout"),
            "bin": run_as("ls -la files/pipocket-lens-assets/tools/node_modules/.bin 2>/dev/null || echo NONE", timeout=60).get("stdout"),
            "marker": run_as("cat files/pipocket-lens-assets/.installed 2>/dev/null || echo NOMARKER", timeout=60).get("stdout"),
            "binLegacy": run_as("ls -la files/pipocket-lens-bin 2>/dev/null || echo NONE", timeout=60).get("stdout"),
        }
        out["screenshots"].append(screenshot("s7-engine-started"))
        nodes = dump("e4-started")
        out["stateAfterStart"] = {
            "descs": [n["desc"] for n in nodes if n["desc"]][:80],
            "texts": [n["text"] for n in nodes if n["text"]][:80],
        }
        out["logcat"] = adb(["logcat", "-d", "-t", "500", "-s", "flutter:V",
                             "AndroidRuntime:E", "ActivityManager:E"], timeout=180)["stdout"][-8000:]
    out["ok"] = not out["problems"]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps({
        "result": OUT,
        "nonce": NONCE,
        "marker": out.get("markerText"),
        "installPolls": out.get("installPolls", [])[-3:],
        "stateAfterInstall": out.get("stateAfterInstall"),
        "startHits": out.get("startHits"),
        "startPolls": out.get("startPolls", [])[-3:],
        "enginePids": out.get("enginePids"),
        "logFiles": out.get("logFiles"),
        "engineLogTail": out.get("engineLogTail", "")[-4000:],
        "children": out.get("children"),
        "lensBefore": out.get("lensBefore"),
        "lensAfter": out.get("lensAfter"),
        "stateAfterStart": out.get("stateAfterStart"),
        "screenshots": out["screenshots"],
        "problems": out["problems"],
    }, ensure_ascii=False, indent=2))
    sys.exit(0 if out["ok"] else 1)


if __name__ == "__main__":
    main()

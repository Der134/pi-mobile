#!/usr/bin/env python
"""P10: pull the project-workspace pi session files and extract real tool results.

The session JSONL is the authoritative record of what the engine actually executed
(independent of the fixture's own event log). Read-only on device.
"""
import hashlib
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
ADB = r"D:\Android\sdk\platform-tools\adb.exe"
SERIAL = "emulator-5608"
PKG = "com.pipocket.pipoc.ds2r4.debug"
DEV = os.path.join(ROOT, "work", "device")
OUT = os.path.join(ROOT, "checks", "P10-session-tools.json")
SLUG_DIR = ("files/pihome/sessions/"
            "--storage-emulated-0-Android-data-com.pipocket.pipoc.ds2r4.debug-files-project-ds2r4--")


def adb(args, timeout=180):
    cp = subprocess.run([ADB, "-s", SERIAL] + args, stdin=subprocess.DEVNULL,
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
    return cp.stdout.decode("utf-8", "replace")


def run_as(cmd, timeout=120):
    return adb(["shell", "run-as %s sh -c '%s'" % (PKG, cmd.replace("'", "'\"'\"'"))],
               timeout=timeout)


def main():
    listing = run_as("ls %s" % SLUG_DIR, timeout=60)
    files = [f.strip() for f in listing.splitlines() if f.strip()]
    out = {"slugDir": SLUG_DIR, "sessionFiles": files, "sessions": {},
           "toolResults": [], "toolCalls": [], "assistantTexts": []}
    os.makedirs(DEV, exist_ok=True)
    for name in files:
        raw = run_as("cat %s/%s" % (SLUG_DIR, name), timeout=120)
        local = os.path.join(DEV, "session-" + name)
        with open(local, "w", encoding="utf-8", newline="\n") as f:
            f.write(raw)
        entries = []
        for line in raw.splitlines():
            line = line.strip()
            if not line.startswith("{"):
                continue
            try:
                entries.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        types = {}
        for e in entries:
            types[e.get("type", "?")] = types.get(e.get("type", "?"), 0) + 1
        out["sessions"][name] = {"bytes": len(raw.encode("utf-8")),
                                 "sha256": hashlib.sha256(raw.encode("utf-8")).hexdigest(),
                                 "entries": len(entries), "types": types,
                                 "localPath": local}
        for e in entries:
            msg = e.get("message") or {}
            mtype = msg.get("type") or e.get("type")
            role = msg.get("role")
            # tool calls from assistant messages
            for block in (msg.get("content") or []) if isinstance(msg.get("content"), list) else []:
                if not isinstance(block, dict):
                    continue
                if block.get("type") == "toolCall":
                    out["toolCalls"].append({"session": name, "tool": block.get("name"),
                                             "id": block.get("id"),
                                             "input": block.get("input")})
                elif block.get("type") == "text" and role == "assistant":
                    text = (block.get("text") or "").strip()
                    if text:
                        out["assistantTexts"].append({"session": name, "text": text[:400]})
            # tool results in any shape
            if mtype == "toolResult" or role == "toolResult":
                content = msg.get("content")
                text = ""
                if isinstance(content, list):
                    text = "\n".join(str(b.get("text", "")) for b in content
                                     if isinstance(b, dict))
                elif isinstance(content, str):
                    text = content
                out["toolResults"].append({
                    "session": name,
                    "tool": msg.get("toolName") or msg.get("name") or e.get("toolName"),
                    "id": msg.get("toolCallId") or msg.get("id") or e.get("id"),
                    "isError": msg.get("isError") if msg.get("isError") is not None else e.get("isError"),
                    "text": (text or "")[:1500],
                    "keys": sorted(msg.keys()),
                })
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps({
        "result": OUT,
        "sessionFiles": files,
        "sessions": {k: {kk: vv for kk, vv in v.items() if kk != "localPath"}
                     for k, v in out["sessions"].items()},
        "toolCalls": out["toolCalls"][:25],
        "toolResults": [{"tool": r["tool"], "isError": r["isError"],
                         "textHead": r["text"][:160]} for r in out["toolResults"]],
        "assistantTexts": out["assistantTexts"][-5:],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

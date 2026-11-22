#!/usr/bin/env python
"""Three consecutive independent-identity matrix attempts via clean app restarts."""
import hashlib
import json
import pathlib
import re
import secrets
import subprocess
import time
import xml.etree.ElementTree as ET

ADB = r"D:\Android\sdk\platform-tools\adb.exe"
ANDROID = r"C:\Users\12648\AppData\AndroidCLI\android.exe"
SER = "emulator-5610"
PKG = "com.pipocket.pipoc.leadrecheck.debug"
PROJ = "/storage/emulated/0/Android/data/%s/files/lead-r8-patched-7f3a9b" % PKG
OUT = pathlib.Path(r"D:\PiAndroidTemp\workspaces\lead-r8-verify-20261107-7f3a9b\patched-4g")
INITIAL = "d68fa6883a3d683bd59304d82c787270756f04fc1a1c3637bed0eadec553e7d6"
LOG = OUT / "emulator-matrix-r8-try2.log"


def log(msg):
    line = "[%s] %s" % (time.strftime("%H:%M:%S"), msg)
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def sh(args, timeout=180):
    return subprocess.run([ADB, "-s", SER] + args, capture_output=True, timeout=timeout)


def shell(cmd, timeout=180):
    raw = sh(["shell", cmd], timeout=timeout).stdout
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode("gbk", "replace")


def guard():
    focus = shell("dumpsys window | grep mCurrentFocus")
    if PKG not in focus:
        log("focus not target: " + focus.strip())
        return False
    png = sh(["exec-out", "screencap", "-p"]).stdout
    m = re.match(rb"\x89PNG\r\n\x1a\n", png)
    dimensions = __import__("struct").unpack(">II", png[16:24]) if m else None
    if dimensions != (1080, 2400):
        log("bad screen size")
        return False
    return True


def nodes():
    for _ in range(3):
        p = subprocess.run([ANDROID, "layout", "--device", SER, "--full"], capture_output=True)
        try:
            text = p.stdout.decode("utf-8")
        except UnicodeDecodeError:
            text = p.stdout.decode("gbk", "replace")
        if not text.strip().startswith("["):
            time.sleep(1)
            continue
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            time.sleep(1)
            continue
        out = []

        def walk(n):
            out.append(n)
            for c in n.get("children") or []:
                walk(c)

        for w in data:
            if w.get("type") == "APPLICATION":
                for item in w.get("content") or []:
                    walk(item)
        return out
    remote = "/sdcard/lead-r8-window.xml"
    if sh(["shell", "uiautomator", "dump", remote]).returncode:
        return []
    raw = sh(["exec-out", "cat", remote])
    if raw.returncode:
        return []
    out = []
    for item in ET.fromstring(raw.stdout).iter("node"):
        attrs = item.attrib
        coords = re.findall(r"\d+", attrs.get("bounds", ""))
        if len(coords) != 4:
            continue
        x1, y1, x2, y2 = map(int, coords)
        out.append({"text": attrs.get("text"), "content-desc": attrs.get("content-desc"),
                    "center": f"[{(x1+x2)//2},{(y1+y2)//2}]",
                    "interactions": ["CLICKABLE"] if attrs.get("clickable") == "true" else []})
    return out


def label(n):
    return ((n.get("content-desc") or "") + " " + (n.get("text") or "")).strip()


def tap_label(needle, timeout=30, contains=False):
    deadline = time.time() + timeout
    while time.time() < deadline:
        for n in nodes():
            text = label(n)
            if (needle in text) if contains else (text.startswith(needle)):
                if n.get("center"):
                    if not guard(): raise RuntimeError("foreground or size changed")
                    cx, cy = [int(x) for x in n["center"].strip("[]").split(",")]
                    log("tap %r at %d,%d" % (needle, cx, cy))
                    shell("input tap %d %d" % (cx, cy))
                    return True
        time.sleep(2)
    return False


def has_label(needle, timeout=0):
    deadline = time.time() + timeout
    while True:
        if any(needle in label(n) for n in nodes()):
            return True
        if time.time() >= deadline:
            return False
        time.sleep(2)


def shot(name):
    shell("mkdir -p /sdcard/ds2r8")
    shell("screencap -p /sdcard/ds2r8/%s.png" % name)
    sh(["pull", "/sdcard/ds2r8/%s.png" % name, str(OUT / (name + ".png"))])
    log("screenshot %s" % (OUT / (name + ".png")))


def pull_events(dst):
    p = subprocess.run([ADB, "-s", SER, "exec-out", "cat", PROJ + "/device-events.jsonl"],
                       capture_output=True, timeout=180)
    dst.write_bytes(p.stdout)
    return p.stdout


def parse(data):
    entries = []
    for line in data.decode("utf-8", "replace").splitlines():
        if line.strip().startswith("{"):
            try:
                entries.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    types, tools, finals, phases, ids, disps, restored = {}, [], [], 0, [], [], []
    run_ids, series = set(), set()
    for e in entries:
        t = e.get("type")
        types[t] = types.get(t, 0) + 1
        if e.get("run_id"):
            run_ids.add(e["run_id"])
        if e.get("series_id"):
            series.add(e["series_id"])
        if t == "tool_result":
            tools.append(e["data"].get("toolName"))
        if t == "fixture_final":
            finals.append(e["data"])
        if t == "phase_end":
            phases += 1
        if t == "identity":
            ids.append(e["data"])
        if t == "disposition":
            disps.append(e["data"])
        if t == "restored":
            restored.append(e["data"])
    final = finals[0] if finals else None
    return {"entries": len(entries), "types": types, "toolCount": len(tools),
            "uniqueTools": sorted({x for x in tools if x}), "phaseEnds": phases,
            "identityCount": len(ids), "dispositionCount": len(disps),
            "restored": restored, "fixtureFinal": final,
            "finalMatches": bool(final and final.get("sampleSha256") == INITIAL),
            "runIds": sorted(run_ids), "seriesIds": sorted(series)}


def prepare(i):
    run_id = secrets.token_hex(16)
    nonce = secrets.token_hex(32)
    series = secrets.token_hex(16)
    shell("am force-stop " + PKG)
    time.sleep(1)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    shell("mv -n %s/device-events.jsonl %s/device-events.before-try2-%s-r%d.jsonl"
          % (PROJ, PROJ, stamp, i))
    shell("cp -f %s/sample.initial.ts %s/sample.ts" % (PROJ, PROJ))
    shell("printf %%s %s > %s/run-id.txt" % (run_id, PROJ))
    shell("printf %%s %s > %s/run-nonce.txt" % (nonce, PROJ))
    shell("printf %%s %s > %s/series-id.txt" % (series, PROJ))
    start_sha = shell("sha256sum %s/sample.ts" % PROJ).split()[0]
    shell("am start -n %s/com.pipocket.pipocket.MainActivity" % PKG)
    for _ in range(45):
        time.sleep(2)
        if guard(): break
    else: raise RuntimeError('app foreground did not become ready')
    return {"runId": run_id, "nonce": nonce, "seriesId": series,
            "sampleStartSha": start_sha, "sampleStartMatches": start_sha == INITIAL}


def ensure_engine_started():
    if not guard():
        return False
    # App may restore chat or engine page; open engine tab if needed.
    if not has_label("启动引擎", 1) and not has_label("停止引擎", 1):
        tapped = False
        for n in nodes():
            if label(n) == "引擎" and n.get("center"):
                cx, cy = [int(x) for x in n["center"].strip("[]").split(",")]
                if not guard(): raise RuntimeError('foreground or size changed')
                log("tap bottom engine tab at %d,%d" % (cx, cy))
                shell("input tap %d %d" % (cx, cy))
                tapped = True
                break
        if not tapped:
            tap_label("引擎", timeout=15)
        time.sleep(3)
    if has_label("停止引擎", timeout=3):
        log("engine already running")
        return True
    if tap_label("启动引擎", timeout=30):
        log("start engine tapped")
        return True
    if has_label("停止引擎", timeout=6):
        log("engine became active during navigation")
        return True
    log("start button not found; labels=" + " | ".join(
        sorted({label(n) for n in nodes() if label(n)})[:15]))
    return False


def wait_final(i, timeout_s=420):
    polls = []
    saw_start = False
    last_tools = -1
    stagnant = 0
    for k in range(timeout_s // 10):
        time.sleep(10)
        ev = shell("cat %s/device-events.jsonl 2>/dev/null" % PROJ)
        tools = ev.count('"toolName"')
        final = '"fixture_final"' in ev
        polls.append({"poll": k, "bytes": len(ev.encode()), "tools": tools, "final": final})
        if '"fixture_start"' in ev:
            saw_start = True
        if k % 3 == 0:
            log("attempt %d: %ds tools=%d bytes=%d final=%s" % (i, (k + 1) * 10, tools,
                                                                len(ev.encode()), final))
        if final:
            break
        if not saw_start and k >= 9:
            log("attempt %d: no fixture_start after 90s -> abort" % i)
            break
        if saw_start and tools == last_tools:
            stagnant += 1
        else:
            stagnant = 0
        last_tools = tools
        if stagnant >= 18:
            log("attempt %d: no new tool for 180s -> abort" % i)
            break
    return polls


def attempt(i):
    log("==== attempt %d: prepare ====" % i)
    ident = prepare(i)
    rec = {"attempt": i, "identity": ident}
    if not ensure_engine_started():
        rec["error"] = "engine start not confirmed"
        shot("emulator-try2-r%d-nostart" % i)
        return rec
    rec["polls"] = wait_final(i)
    dst = OUT / ("emulator-events-try2-r%d.jsonl" % i)
    data = pull_events(dst)
    rec["events"] = {"path": str(dst), "bytes": len(data),
                     "sha256": hashlib.sha256(data).hexdigest()}
    rec["parsed"] = parse(data)
    rec["sampleFinalSha"] = shell("sha256sum %s/sample.ts" % PROJ).split()[0]
    rec["sampleFinalMatches"] = rec["sampleFinalSha"] == INITIAL
    shot("emulator-try2-r%d-final" % i)
    log("attempt %d: final=%s tools=%d unique=%d phases=%d restored=%s" % (
        i, '"fixture_final"' in data.decode("utf-8", "replace"),
        rec["parsed"]["toolCount"], len(rec["parsed"]["uniqueTools"]),
        rec["parsed"]["phaseEnds"], bool(rec["parsed"]["restored"])))
    return rec


def main():
    if LOG.exists():
        LOG.unlink()
    log("start one patched 4G emulator attempt")
    attempts = []
    for i in (1,):
        rec = attempt(i)
        attempts.append(rec)
        ok = ('"fixture_final"' in open(rec["events"]["path"], "rb").read().decode("utf-8", "replace")) \
            if "events" in rec else False
        if not ok:
            log("attempt %d did not finish; evidence retained" % i)
    summary = {"serial": SER, "package": PKG,
               "apk": {"sha256": "d9c529d1f8b6f5abc2b5e0e1b45cae78a293e779d8ab55c4003997a2832dc866"},
               "initialSha": INITIAL, "attempts": attempts}
    (OUT / "EMULATOR-PATCHED-MATRIX.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    log("summary " + json.dumps(
        [{"attempt": r["attempt"], "tools": (r.get("parsed") or {}).get("toolCount"),
          "unique": len((r.get("parsed") or {}).get("uniqueTools") or []),
          "phases": (r.get("parsed") or {}).get("phaseEnds"),
          "finalMatches": (r.get("parsed") or {}).get("finalMatches"),
          "runId": r["identity"]["runId"]} for r in attempts], ensure_ascii=False))
    if guard():
        tap_label("停止引擎", timeout=15)


if __name__ == "__main__":
    main()

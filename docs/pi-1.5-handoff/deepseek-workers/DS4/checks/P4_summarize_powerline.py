#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""P4: summarize powerline RPC matrix raw transcripts into auditable evidence."""
import hashlib, json, os, sys, glob

T = r"C:\Users\12648\AppData\Local\Temp\pi-ds4-20261105-150923"
OUT = os.path.join(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4\checks")
os.makedirs(OUT, exist_ok=True)

def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)

def frames(path):
    d = load(path)
    return d, [e["obj"] for e in d.get("transcript", []) if e.get("dir") == "out"]

def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

def summarize_widgets(fs):
    nonempty = {}
    keys = {}
    for f in fs:
        if f.get("method") == "setWidget" or "widgetKey" in f:
            k = f.get("widgetKey")
            keys.setdefault(k, 0); keys[k] += 1
            if f.get("widgetLines"):
                nonempty[k] = f["widgetLines"]
    return keys, nonempty

def dialogs(fs):
    return [{"method": f["method"], "title": f.get("title"), "options": f.get("options")}
            for f in fs if f.get("type") == "extension_ui_request" and f.get("method") in ("select", "confirm", "input", "editor")]

def editors(fs):
    return [f.get("text") for f in fs if f.get("method") == "set_editor_text"]

def notifies(fs):
    return [f.get("message") for f in fs if f.get("method") == "notify"]

res = {"classification": "FACT", "engine": {}, "scenarios": {}, "boundaries": {}}

# engine binding
pi_pkg = os.path.join(T, r"root\runtime\pi-apk\package.json")
npm_pkg = os.path.join(T, r"root\runtime\npm\node_modules\pi-powerline-footer\index.ts")
res["engine"] = {
    "cli": os.path.join(T, r"root\runtime\pi-apk\dist\cli.js"),
    "cliSha256": sha(os.path.join(T, r"root\runtime\pi-apk\dist\cli.js")),
    "piPackageVersion": json.load(open(pi_pkg, encoding="utf-8")).get("version"),
    "piTgzInputSha256": "65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c",
    "npmTgzInputSha256": "44fdbe6273625af9f9a1abb1d112784686ba9fe1cf4aa0c14c2b09683ebf5dc5",
    "powerlineOriginalSha256": sha(os.path.join(T, r"tools\powerline-original-index.ts")),
    "powerlineAfterSha256": sha(npm_pkg),
    "node": "v24.21.0",
}

def add(name, raw, result=None, expect=None):
    d, fs = frames(raw)
    keys, nonempty = summarize_widgets(fs)
    item = {
        "raw": raw,
        "rawSha256": sha(raw),
        "exit": d.get("exit"),
        "frameCount": d.get("frames"),
        "stderrEmpty": (d.get("stderr") or "").strip() == "",
        "widgetFramesByKey": keys,
        "nonEmptyWidgetKeys": list(nonempty.keys()),
        "nonEmptyWidgetLines": nonempty,
        "dialogs": dialogs(fs),
        "editorText": editors(fs),
        "notify": notifies(fs),
        "expect": expect or {},
    }
    if result and os.path.exists(result):
        r = load(result)
        item["resultFile"] = os.path.basename(result)
        item["resultSha256"] = sha(result)
        item["result"] = r if len(json.dumps(r)) < 20000 else {"keys": list(r.keys())}
    res["scenarios"][name] = item
    return item

# after scenarios
add("queue-stash-after",
    os.path.join(T, r"root\logs\after-raw.json"),
    os.path.join(T, r"root\logs\after-result.json"),
    {"dialogs": 5, "editor": 2, "queueStatus": "sent"})
add("widgets-off-after",
    os.path.join(T, r"root\logs\after-widgets-off-raw.json"),
    os.path.join(T, r"root\logs\after-widgets-off-result.json"),
    {"dialogs": 5, "editor": 2, "nonEmptyWidgets": 0})
add("state-widgets",
    os.path.join(T, r"root\statecase\logs\raw.json"),
    os.path.join(T, r"root\statecase\logs\result.json"),
    {"widgetFields": ["model", "context", "cost", "cwd", "git"], "toggleCleared": True})
add("queue-boundaries",
    os.path.join(T, r"root\logs\queue-boundary-raw.json"),
    os.path.join(T, r"root\logs\queue-boundary-result.json"),
    {"cancelKeepsQueued": True, "sessionSwitchNoSelect": True, "perKeyClear": True})
add("restart",
    os.path.join(T, r"root\logs\queue-restart-raw.json"),
    None,
    {"noSelect": True, "notifyNoQueuedItems": True})
add("disabled-after",
    os.path.join(T, r"root\logs\disabled-after-raw.json"),
    os.path.join(T, r"root\logs\disabled-after-result.json"),
    {"nonEmptyWidgets": 0})
# before red
add("queue-stash-before",
    os.path.join(T, r"root-before\logs\before-raw.json"),
    os.path.join(T, r"root-before\logs\before-result.json"),
    {"expectedRed": True, "dialogs": 0})

# assertions computed
S = res["scenarios"]
res["checks"] = {
    "after_dialogs_5": len(S["queue-stash-after"]["dialogs"]) == 5,
    "after_editor_2": S["queue-stash-after"]["editorText"] == ["probe-C4-queued-text", "probe-C4-stashed-text"],
    "after_queue_status_sent": (S["queue-stash-after"].get("result") or {}).get("queueAfter", {}).get("status") == "sent",
    "state_widget_has_model": any("w1faux/w1-model" in ln for ln in S["state-widgets"]["nonEmptyWidgetLines"].get("powerline-status", [])),
    "state_widget_has_context_cost": any("128000" in ln and "cost $" in ln for ln in S["state-widgets"]["nonEmptyWidgetLines"].get("powerline-status", [])),
    "state_widget_has_cwd": any(ln.startswith("cwd ") for ln in S["state-widgets"]["nonEmptyWidgetLines"].get("powerline-status", [])),
    "state_widget_has_git": any("git probe-C4" in ln for ln in S["state-widgets"]["nonEmptyWidgetLines"].get("powerline-status", [])),
    "queue_widget_has_content": any("probe-C4-queued-text" in ln for ln in sum([v for k, v in S["queue-stash-after"]["nonEmptyWidgetLines"].items() if k == "powerline-queue-preview"], [])),
    "widgets_off_zero_nonempty": len(S["widgets-off-after"]["nonEmptyWidgetKeys"]) == 0,
    "disabled_zero_nonempty": len(S["disabled-after"]["nonEmptyWidgetKeys"]) == 0,
    "before_red_zero_dialogs": len(S["queue-stash-before"]["dialogs"]) == 0,
    "before_red_exit_nonzero": (S["queue-stash-before"]["exit"] or {}).get("code") not in (0, None),
    "after_exit_zero": all((S[k]["exit"] or {}).get("code") == 0 for k in
                           ["queue-stash-after", "widgets-off-after", "state-widgets", "queue-boundaries", "restart", "disabled-after"]),
}
app = res["scenarios"]
# footer/header/editor/custom frames must be absent (RPC protocol boundary)
for name in ["queue-stash-after", "state-widgets", "queue-boundaries", "restart"]:
    _, fs = frames(app[name]["raw"])
    res["boundaries"][name] = {
        "setFooter": sum(1 for f in fs if f.get("method") == "setFooter"),
        "setHeader": sum(1 for f in fs if f.get("method") == "setHeader"),
        "setEditorComponent": sum(1 for f in fs if f.get("method") == "setEditorComponent"),
        "custom": sum(1 for f in fs if f.get("method") == "custom"),
    }
res["boundaries"]["allZero"] = all(v == 0 for k, b in res["boundaries"].items() if k != "allZero" for v in b.values())
res["checks"]["factory_surfaces_no_frames"] = res["boundaries"]["allZero"]

# preference retention: scenario agent settings kept powerline preferences
pref = {}
for p in [os.path.join(T, r"root\agent\settings.json"), os.path.join(T, r"root\statecase\agent\settings.json")]:
    if os.path.exists(p):
        pref[p] = load(p)
res["preferences"] = pref
res["checks"]["preferences_retained"] = all(
    isinstance(v, dict) and v.get("powerline", {}).get("welcome") is False and v.get("powerline", {}).get("workingVibes", {}).get("enabled") is False
    for v in pref.values() if os.path.basename(os.path.dirname(p)) == "agent")

res["pass"] = all(res["checks"].values())
res["failedChecks"] = [k for k, v in res["checks"].items() if not v]
with open(os.path.join(OUT, "P4-powerline-matrix.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
print(json.dumps({"pass": res["pass"], "failed": res["failedChecks"], "checks": res["checks"]}, ensure_ascii=False))
sys.exit(0 if res["pass"] else 1)

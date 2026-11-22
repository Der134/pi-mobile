#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""P4: run the powerline RPC matrix on the fixed pi 1.5.0 engine, capture true
process exit codes, then summarize raw RPC frames into auditable evidence.
Red examples run against an unpatched copy (root-before) in the same TEMP root."""
import hashlib, json, os, subprocess, sys, datetime

T = r"C:\Users\12648\AppData\Local\Temp\pi-ds4-20261105-150923"
SC = os.path.join(T, "tools", "scenarios")
ROOT = os.path.join(T, "root")
RB = os.path.join(T, "root-before")
OUT = os.path.join(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4\checks")
os.makedirs(OUT, exist_ok=True)
NODE = r"D:\Programs\nodejs\node.exe"
CLI = os.path.join(ROOT, r"runtime\pi-apk\dist\cli.js")

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)

def run(label, script_args, root, expect_zero=True):
    env = dict(os.environ)
    env.update(W4_ROOT=root, W4_CLI=CLI, W4_NODE=NODE, TMPDIR=os.path.join(root, "tmp"))
    env.pop("W1_FAUX_SCRIPT", None)
    started = datetime.datetime.now(datetime.timezone.utc).isoformat()
    p = subprocess.run([NODE, os.path.join(SC, script_args[0]), *script_args[1:]],
                       cwd=root, env=env, capture_output=True, text=True, timeout=600)
    rec = {"label": label, "script": script_args, "cwd": root, "startedUtc": started,
           "exitCode": p.returncode, "expectedZero": expect_zero,
           "stdout": p.stdout[-4000:], "stderr": p.stderr[-4000:]}
    print(json.dumps({"label": label, "exit": p.returncode}), flush=True)
    assert (p.returncode == 0) == expect_zero, f"{label}: unexpected exit {p.returncode}"
    return rec

def frames(path):
    d = load(path)
    return d, [e["obj"] for e in d.get("transcript", []) if e.get("dir") == "out"]

def widgets(fs):
    keys, nonempty = {}, {}
    for f in fs:
        if "widgetKey" in f:
            k = f["widgetKey"]
            keys[k] = keys.get(k, 0) + 1
            if f.get("widgetLines"):
                nonempty[k] = f["widgetLines"]
    return keys, nonempty

def dialogs(fs):
    return [{"method": f["method"], "title": f.get("title"), "options": f.get("options")}
            for f in fs if f.get("type") == "extension_ui_request" and f.get("method") in ("select", "confirm", "input", "editor")]

def editors(fs):
    return [f.get("text") for f in fs if f.get("method") == "set_editor_text"]

# ---------- run matrix ----------
runs = []
runs.append(run("queue-stash-after", ["replay-powerline.mjs", "after"], ROOT))
runs.append(run("widgets-off-after", ["replay-powerline.mjs", "after", "--widgets-off"], ROOT))
runs.append(run("state-widgets", ["replay-state.mjs"], ROOT))
runs.append(run("queue-boundaries", ["replay-queue-boundaries.mjs"], ROOT))
runs.append(run("disabled-after", ["replay-disabled.mjs", "after"], ROOT))
runs.append(run("queue-stash-before", ["replay-powerline.mjs", "before"], RB, expect_zero=False))
runs.append(run("state-widgets-before", ["replay-state.mjs"], RB, expect_zero=False))
exits = {r["label"]: r["exitCode"] for r in runs}
json.dump({"generatedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
           "node": NODE, "cli": CLI, "cliSha256": sha(CLI), "runs": runs},
          open(os.path.join(OUT, "P4-run-exits.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# ---------- summarize ----------
raws = {
    "queue-stash-after": os.path.join(ROOT, r"logs\after-raw.json"),
    "widgets-off-after": os.path.join(ROOT, r"logs\after-widgets-off-raw.json"),
    "state-widgets": os.path.join(ROOT, r"statecase\logs\raw.json"),
    "queue-boundaries": os.path.join(ROOT, r"logs\queue-boundary-raw.json"),
    "restart": os.path.join(ROOT, r"logs\queue-restart-raw.json"),
    "disabled-after": os.path.join(ROOT, r"logs\disabled-after-raw.json"),
    "queue-stash-before": os.path.join(RB, r"logs\before-raw.json"),
    "state-widgets-before": os.path.join(RB, r"statecase\logs\raw.json"),
}
results = {
    "queue-stash-after": os.path.join(ROOT, r"logs\after-result.json"),
    "widgets-off-after": os.path.join(ROOT, r"logs\after-widgets-off-result.json"),
    "state-widgets": os.path.join(ROOT, r"statecase\logs\result.json"),
    "queue-boundaries": os.path.join(ROOT, r"logs\queue-boundary-result.json"),
    "disabled-after": os.path.join(ROOT, r"logs\disabled-after-result.json"),
    "queue-stash-before": os.path.join(RB, r"logs\before-result.json"),
}
res = {"classification": "FACT", "engine": {
    "cli": CLI, "cliSha256": sha(CLI),
    "piPackage": load(os.path.join(ROOT, r"runtime\pi-apk\package.json")).get("version"),
    "piTgzInputSha256": "65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c",
    "npmTgzInputSha256": "44fdbe6273625af9f9a1abb1d112784686ba9fe1cf4aa0c14c2b09683ebf5dc5",
    "powerlineOriginalSha256": sha(os.path.join(T, r"tools\powerline-original-index.ts")),
    "powerlineAfterSha256": sha(os.path.join(ROOT, r"runtime\npm\node_modules\pi-powerline-footer\index.ts")),
    "nodeVersion": "v24.21.0", "processExitCodes": exits,
}, "scenarios": {}}

for name, raw in raws.items():
    d, fs = frames(raw)
    keys, nonempty = widgets(fs)
    item = {"raw": raw, "rawSha256": sha(raw), "piExit": d.get("exit"),
            "widgetFramesByKey": keys, "nonEmptyWidgetKeys": list(nonempty.keys()),
            "nonEmptyWidgetLines": nonempty, "dialogs": dialogs(fs),
            "editorText": editors(fs),
            "notify": [f.get("message") for f in fs if f.get("method") == "notify"]}
    if name in results and os.path.exists(results[name]):
        r = load(results[name])
        item["resultSha256"] = sha(results[name])
        item["resultFile"] = os.path.basename(results[name])
        item["result"] = r if len(json.dumps(r)) < 30000 else {"keys": list(r.keys())}
    res["scenarios"][name] = item

S = res["scenarios"]
after = S["queue-stash-after"].get("result", {})
qres = S["queue-boundaries"].get("result", {})
restart = S["restart"]
disabled = S["disabled-after"].get("result", {})
state_status = S["state-widgets"]["nonEmptyWidgetLines"].get("powerline-status", [])
queue_widget_lines = S["queue-stash-after"]["nonEmptyWidgetLines"].get("powerline-queue-preview", [])
checks = {
    "after_dialogs_5": len(S["queue-stash-after"]["dialogs"]) == 5,
    "after_editor_exact": S["queue-stash-after"]["editorText"] == ["probe-C4-queued-text", "probe-C4-stashed-text"],
    "after_queue_status_sent": (after.get("queueAfter") or {}).get("status") == "sent",
    "state_widget_fields_model_context_cost_cwd_git": (
        any("w1faux/w1-model" in ln for ln in state_status)
        and any("128000" in ln and "cost $" in ln for ln in state_status)
        and any(ln.startswith("cwd ") for ln in state_status)
        and any("git probe-C4" in ln for ln in state_status)),
    "queue_widget_key_independent_and_content": (
        "powerline-queue-preview" in S["queue-stash-after"]["nonEmptyWidgetKeys"]
        and any("probe-C4-queued-text" in ln for ln in queue_widget_lines)),
    "widgets_off_zero_nonempty": len(S["widgets-off-after"]["nonEmptyWidgetKeys"]) == 0,
    "queue_cancel_keeps_queued": (qres.get("cancelledItem") or {}).get("status") == "queued",
    "session_switch_hides_session_items": not any(f.get("method") == "select" for f in (qres.get("afterSwitchFrames") or [])),
    "per_key_clear_after_switch": (any(f.get("method") == "notify" and f.get("message") == "No queued items" for f in (qres.get("afterSwitchFrames") or []))
                                   and any(f.get("method") == "setWidget" and f.get("widgetKey") == "powerline-queue-preview" and not f.get("widgetLines") for f in (qres.get("afterSwitchFrames") or []))),
    "restart_no_select": not any(d["method"] == "select" for d in restart["dialogs"]),
    "restart_notify_no_queued": any("No queued items" in n for n in restart["notify"]),
    "restart_no_leaked_session_item": not any("probe-C4-old-session-queue" in ln for ln in
                                             sum(restart["nonEmptyWidgetLines"].values(), [])),
    "disabled_after_zero_leaked": len(disabled.get("leaked", [])) == 0,
    "before_red_zero_dialogs": len(S["queue-stash-before"]["dialogs"]) == 0,
    "before_red_editor_zero": len(S["queue-stash-before"]["editorText"]) == 0,
    "before_red_exit_1": exits["queue-stash-before"] == 1,
    "before_state_red_exit_1": exits["state-widgets-before"] == 1,
    "after_all_exit_0": all(exits[k] == 0 for k in ["queue-stash-after", "widgets-off-after", "state-widgets", "queue-boundaries", "disabled-after"]),
}
# protocol boundary: factory surfaces must never emit frames
bound = {}
for name in ["queue-stash-after", "state-widgets", "queue-boundaries", "restart"]:
    fs = frames(raws[name])[1]
    bound[name] = {m: sum(1 for f in fs if f.get("method") == m) for m in ("setFooter", "setHeader", "setEditorComponent", "custom")}
checks["factory_surfaces_no_frames"] = all(v == 0 for b in bound.values() for v in b.values())
res["boundaries"] = bound
# preference retention: isolated agent settings kept powerline prefs
prefs = {}
for p in [os.path.join(ROOT, r"agent\settings.json"), os.path.join(ROOT, r"statecase\agent\settings.json")]:
    prefs[p] = load(p)
res["preferences"] = prefs
checks["preferences_retained"] = all(
    v.get("powerline", {}).get("welcome") is False and
    v.get("powerline", {}).get("workingVibes", {}).get("enabled") is False for v in prefs.values())
res["checks"] = checks
res["pass"] = all(checks.values())
res["failedChecks"] = [k for k, v in checks.items() if not v]
json.dump(res, open(os.path.join(OUT, "P4-powerline-matrix.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps({"pass": res["pass"], "failed": res["failedChecks"]}, ensure_ascii=False))
sys.exit(0 if res["pass"] else 1)

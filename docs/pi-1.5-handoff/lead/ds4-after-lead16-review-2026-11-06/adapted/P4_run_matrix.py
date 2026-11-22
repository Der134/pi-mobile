#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""P4 (DS4-after-lead16): powerline 0.22.0 final index (ffb03250) RPC matrix on
the fixed pi 1.5.0 asset from candidate-source.zip (7deca59b...).
Red examples use the SAME package tree with only index.ts replaced by the
original 0.22.0 file (17a0223e...), proving the green frames come from the
patched extension. Real process exit codes are captured per scenario."""
import hashlib, json, os, subprocess, sys, datetime

T = 'C:\\Users\\12648\\AppData\\Local\\Temp\\pipocket-ds4-lead-review-20261106-w87iz23t'
SC = os.path.join(T, "tools", "scenarios")
ROOT = os.path.join(T, "root")
RB_PKG = os.path.join(T, "tools", "powerline-original")
OUT = 'F:\\workspace\\pi-mobile\\docs\\pi-1.5-handoff\\lead\\ds4-after-lead16-review-2026-11-06\\checks'
os.makedirs(OUT, exist_ok=True)
NODE = r"D:\Programs\nodejs\node.exe"
CLI = os.path.join(ROOT, "runtime", "pi-apk", "dist", "bundle", "cli.js")
FINAL_INDEX = os.path.join(ROOT, r"runtime\npm\pipocket-extensions\node_modules\pi-powerline-footer\index.ts")

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)

def run(label, script_args, expect_zero=True, pkg=None, env_extra=None):
    env = dict(os.environ)
    env.update(W4_ROOT=ROOT, W4_CLI=CLI, W4_NODE=NODE, TMPDIR=os.path.join(ROOT, "tmp"))
    env.pop("W1_FAUX_SCRIPT", None)
    env.pop("W4_POWERLINE_PKG", None)
    env.pop("W4_CASE", None)
    if pkg:
        env["W4_POWERLINE_PKG"] = pkg
    if env_extra:
        env.update(env_extra)
    started = datetime.datetime.now(datetime.timezone.utc).isoformat()
    p = subprocess.run([NODE, os.path.join(SC, script_args[0]), *script_args[1:]],
                       cwd=ROOT, env=env, capture_output=True, text=True, timeout=600)
    rec = {"label": label, "script": script_args, "cwd": ROOT,
           "envOverrides": {k: v for k, v in (env_extra or {}).items()},
           "powerlinePackageRoot": pkg or "<final bundled>",
           "startedUtc": started, "exitCode": p.returncode, "expectedZero": expect_zero,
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

runs = []
runs.append(run("queue-stash-after", ["replay-powerline.mjs", "after"], ROOT and True))
runs.append(run("widgets-off-after", ["replay-powerline.mjs", "after", "--widgets-off"], True))
runs.append(run("state-widgets", ["replay-state.mjs"], True, env_extra={"W4_CASE": "statecase"}))
runs.append(run("queue-boundaries", ["replay-queue-boundaries.mjs"], True))
runs.append(run("disabled-after", ["replay-disabled.mjs", "after"], True))
runs.append(run("queue-stash-before", ["replay-powerline.mjs", "before"], False, pkg=RB_PKG))
runs.append(run("state-widgets-before", ["replay-state.mjs"], False, pkg=RB_PKG, env_extra={"W4_CASE": "statecase-before"}))
exits = {r["label"]: r["exitCode"] for r in runs}
json.dump({"generatedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
           "node": NODE, "cli": CLI, "cliSha256": sha(CLI), "runs": runs},
          open(os.path.join(OUT, "P4-run-exits.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

raws = {
    "queue-stash-after": os.path.join(ROOT, r"logs\after-raw.json"),
    "widgets-off-after": os.path.join(ROOT, r"logs\after-widgets-off-raw.json"),
    "state-widgets": os.path.join(ROOT, r"statecase\logs\raw.json"),
    "queue-boundaries": os.path.join(ROOT, r"logs\queue-boundary-raw.json"),
    "restart": os.path.join(ROOT, r"logs\queue-restart-raw.json"),
    "disabled-after": os.path.join(ROOT, r"logs\disabled-after-raw.json"),
    "queue-stash-before": os.path.join(ROOT, r"logs\before-raw.json"),
    "state-widgets-before": os.path.join(ROOT, r"statecase-before\logs\raw.json"),
}
results = {
    "queue-stash-after": os.path.join(ROOT, r"logs\after-result.json"),
    "widgets-off-after": os.path.join(ROOT, r"logs\after-widgets-off-result.json"),
    "state-widgets": os.path.join(ROOT, r"statecase\logs\result.json"),
    "queue-boundaries": os.path.join(ROOT, r"logs\queue-boundary-result.json"),
    "disabled-after": os.path.join(ROOT, r"logs\disabled-after-result.json"),
    "queue-stash-before": os.path.join(ROOT, r"logs\before-result.json"),
}
res = {"classification": "FACT", "engine": {
    "cli": CLI, "cliSha256": sha(CLI),
    "piPackage": load(os.path.join(ROOT, r"runtime\pi-apk\package.json")).get("version"),
    "piTgzInputSha256": "0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505",
    "npmTgzInputSha256": "cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866",
    "powerlineOriginalSha256": sha(os.path.join(T, r"tools\powerline-original\index.ts")),
    "powerlineAfterSha256": sha(FINAL_INDEX),
    "powerlinePackageVersion": load(os.path.join(ROOT, r"runtime\npm\pipocket-extensions\node_modules\pi-powerline-footer\package.json")).get("version"),
    "nodeVersion": "v24.21.0", "processExitCodes": exits}, "scenarios": {}}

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
    "state_widget_has_five_field_groups": (
        len(state_status) == 4 and any("thinking" in ln for ln in state_status)),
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
bound = {}
for name in ["queue-stash-after", "state-widgets", "queue-boundaries", "restart"]:
    fs = frames(raws[name])[1]
    bound[name] = {m: sum(1 for f in fs if f.get("method") == m) for m in ("setFooter", "setHeader", "setEditorComponent", "custom")}
checks["factory_surfaces_no_frames"] = all(v == 0 for b in bound.values() for v in b.values())
res["boundaries"] = bound
prefs = {}
for p in [os.path.join(ROOT, r"agent\settings.json"), os.path.join(ROOT, r"statecase\agent\settings.json")]:
    prefs[p] = load(p)
res["preferences"] = prefs
checks["preferences_retained"] = all(
    v.get("powerline", {}).get("welcome") is False and
    v.get("powerline", {}).get("workingVibes", {}).get("enabled") is False for v in prefs.values())
# extension source-outlet -> App consumer pointers (source file:line of the real App tree)
res["appConsumerPointers"] = {
    "parser": "app/lib/extension_ui.dart ExtensionUiBridge.parse (SetWidgetRequest/SetEditorTextRequest)",
    "widgetRender": "app/lib/ui/engine_page.dart _EnginePageState build: bridge.statusText / bridge.widgets entries rendered by widgetKey with stripAnsi",
    "editorTextConsumer": "app/lib/extension_ui.dart takeEditorText (one-shot) / discardEditorText on engine switch",
    "bundledRootContract": "app/lib/engine_service.dart:702 and :1558 PIPOCKET_BUNDLED_PACKAGES_ROOT=<support>/npm/pipocket-extensions/node_modules",
    "appStatsNotUsed": "powerline widget lines originate from the extension's own buildSegmentContext; App get_session_stats/get_state are captured separately, not substituted",
}
res["checks"] = checks
res["pass"] = all(checks.values())
res["failedChecks"] = [k for k, v in checks.items() if not v]
json.dump(res, open(os.path.join(OUT, "P4-powerline-matrix.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps({"pass": res["pass"], "failed": res["failedChecks"]}, ensure_ascii=False))
sys.exit(0 if res["pass"] else 1)

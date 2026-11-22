#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""P8: rpiv-ask dialog round-trips (select/input/cancel), four RPC dialog
primitives (select/confirm/input/editor) plus concurrency and timeout via own
fixture, and rpiv-todo create/list/update/delete on the fixed pi 1.5.0 engine."""
import hashlib, json, os, subprocess, sys, time

T = 'C:\\Users\\12648\\AppData\\Local\\Temp\\pipocket-ds4-lead-review-20261106-w87iz23t'
ROOT = os.path.join(T, "root")
SC = os.path.join(T, "tools", "scenarios")
NODE = r"D:\Programs\nodejs\node.exe"
CLI = os.path.join(ROOT, "runtime", "pi-apk", "dist", "bundle", "cli.js")
OUT = os.path.join('F:\\workspace\\pi-mobile\\docs\\pi-1.5-handoff\\lead\\ds4-after-lead16-review-2026-11-06\\checks')
os.makedirs(OUT, exist_ok=True)

def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

def run(label, script_args, expect_zero=True):
    env = dict(os.environ, W4_ROOT=ROOT, W4_CLI=CLI, W4_NODE=NODE, TMPDIR=os.path.join(ROOT, "tmp"))
    for k in list(env):
        if any(x in k.upper() for x in ("API_KEY", "TOKEN", "SECRET")):
            env.pop(k, None)
    started = time.time()
    p = subprocess.run([NODE, os.path.join(SC, script_args[0]), *script_args[1:]],
                       cwd=ROOT, env=env, capture_output=True, text=True, timeout=600)
    rec = {"label": label, "argv": [NODE, os.path.join(SC, script_args[0]), *script_args[1:]],
           "exit": p.returncode, "seconds": round(time.time() - started, 3),
           "stdoutTail": p.stdout[-3000:], "stderrTail": p.stderr[-2000:]}
    print(json.dumps({"label": label, "exit": p.returncode}), flush=True)
    assert (p.returncode == 0) == expect_zero, f"{label} exit {p.returncode}"
    return rec

runs = []
runs.append(run("ask-todo", ["replay-ask-todo.mjs"]))
runs.append(run("dialogs", ["replay-dialogs.mjs"]))

ask = json.load(open(os.path.join(ROOT, r"askcase\logs\result.json"), encoding="utf-8"))
dlg = json.load(open(os.path.join(ROOT, r"dialogcase\logs\result.json"), encoding="utf-8"))
ask_raw = os.path.join(ROOT, r"askcase\logs\raw.json")
dlg_raw = os.path.join(ROOT, r"dialogcase\logs\raw.json")

def text(m):
    return "".join(c.get("text", "") for c in (m.get("content") or []) if c.get("type") == "text")

tool_msgs = [m for m in ask["messages"] if m.get("role") == "toolResult"]
by_kind = {s["kind"]: s for s in dlg["steps"]}
checks = {
    "askThreeToolResults": len([m for m in tool_msgs if m["toolName"] == "ask_user_question"]) == 3,
    "askSelectAnswered": "Alpha" in text(tool_msgs[0]),
    "askMultiInputAnswered": "One" in text(tool_msgs[1]) and "Three" in text(tool_msgs[1]),
    "askCancelDeclined": any(k in text(tool_msgs[2]).lower() for k in ("declin", "cancel")),
    "todoFourToolResults": len([m for m in tool_msgs if m["toolName"] == "todo"]) == 4,
    "todoCreated": "Created #1" in text(tool_msgs[3]),
    "todoListed": "DS4 probe task" in text(tool_msgs[4]),
    "todoUpdatedCompleted": "completed" in text(tool_msgs[5]).lower(),
    "todoDeleted": "delet" in text(tool_msgs[6]).lower(),
    "todosCommandNoTodos": any("No todos yet" in n for n in ask["notify"]),
    "todoStateEntries": any(e == "rpiv-todo-state" for e in ask["entryAppended"]),
    "dialogFourKinds": all(k in by_kind for k in ("select", "confirm", "input", "editor")),
    "dialogSelectValue": by_kind["select"]["value"] == "Beta",
    "dialogConfirmValue": by_kind["confirm"]["value"] is True,
    "dialogInputValue": by_kind["input"]["value"] == "ds4-input",
    "dialogEditorValue": by_kind["editor"]["value"] == "edited-ds4",
    "concurrentBothDelivered": by_kind["concurrent"]["select"] == "Two" and by_kind["concurrent"]["confirm"] is False,
    "timeoutResolvesUndefined": by_kind["timeout"]["value"] is None,
    "timeoutElapsedNearConfigured": 550 <= by_kind["timeout"]["elapsedMs"] < 6000,
    "timeoutFieldInFrame": (dlg.get("timeoutFrame") or {}).get("timeout") == 600,
    "sevenDialogRequests": len(dlg["dialogRequests"]) == 7,
}
res = {
    "classification": "FACT",
    "engine": {"cli": CLI, "cliSha256": sha(CLI), "node": "v24.21.0",
               "piVersion": json.load(open(os.path.join(ROOT, r"runtime\pi-apk\package.json"), encoding="utf-8"))["version"]},
    "askTodo": {
        "packages": {"ask": "2.15.0", "todo": "2.15.0"},
        "toolResults": [{"toolName": m["toolName"], "isError": m.get("isError"), "textHead": text(m)[:300]} for m in tool_msgs],
        "notify": ask["notify"], "entryAppended": ask["entryAppended"],
        "dialogRequests": ask["dialogRequests"],
        "raw": ask_raw, "rawSha256": sha(ask_raw),
        "boundary": "rpiv-ask 2.15.0 RPC fallback uses only select/input (source rpc-fallback.ts:88-98); "
                    "confirm/editor are not produced by this package under RPC",
    },
    "fourDialogPrimitives": {
        "fixture": os.path.join(T, r"tools\ds4-dialog-probe.ts"), "fixtureSha256": sha(os.path.join(T, r"tools", "ds4-dialog-probe.ts")),
        "steps": dlg["steps"], "dialogRequests": dlg["dialogRequests"], "responses": dlg["responses"],
        "timeoutFrame": dlg.get("timeoutFrame"),
        "raw": dlg_raw, "rawSha256": sha(dlg_raw),
        "boundary": "select/confirm/input support opts.timeout; editor has no timeout option in rpc-mode createExtensionUIContext; "
                    "custom/setFooter/setHeader/setEditorComponent are no-ops (see P4 boundaries)",
    },
    "attributionBoundary": {
        "subagents": "real fg/bg/cancel/state owned by C3/DS6 (not re-run here); registration only in P2",
        "lens13": "13 tool real use owned by DS2/DS6; registration only in P2",
    },
    "runs": runs,
    "checks": checks,
}
res["pass"] = all(checks.values())
res["failedChecks"] = [k for k, v in checks.items() if not v]
json.dump(res, open(os.path.join(OUT, "P8-ask-todo-dialogs.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps({"pass": res["pass"], "failed": res["failedChecks"]}, ensure_ascii=False))
sys.exit(0 if res["pass"] else 1)

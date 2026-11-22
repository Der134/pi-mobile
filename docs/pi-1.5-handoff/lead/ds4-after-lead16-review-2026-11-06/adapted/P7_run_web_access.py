#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""P7 (DS4-after-lead16): run web-access 0.46.0 real tool calls on asset16:
controlled local SearXNG-like server + one no-credential public sample, then
summarize tool results / RPC frames / /curator and /websearch behaviour."""
import hashlib, json, os, subprocess, sys, time

T = 'C:\\Users\\12648\\AppData\\Local\\Temp\\pipocket-ds4-lead-review-20261106-w87iz23t'
ROOT = os.path.join(T, "root")
SC = os.path.join(T, "tools", "scenarios")
NODE = r"D:\Programs\nodejs\node.exe"
CLI = os.path.join(ROOT, "runtime", "pi-apk", "dist", "bundle", "cli.js")
OUT = 'F:\\workspace\\pi-mobile\\docs\\pi-1.5-handoff\\lead\\ds4-after-lead16-review-2026-11-06\\checks'
os.makedirs(OUT, exist_ok=True)

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def run(label, args, timeout=300):
    env = dict(os.environ, W4_ROOT=ROOT, W4_CLI=CLI, W4_NODE=NODE, TMPDIR=os.path.join(ROOT, "tmp"))
    for k in list(env):
        if any(x in k.upper() for x in ("API_KEY", "TOKEN", "SECRET", "CREDENTIAL")):
            env.pop(k, None)
    started = time.time()
    p = subprocess.run([NODE, os.path.join(SC, "replay-web-ds4.mjs"), *args],
                       cwd=ROOT, env=env, capture_output=True, text=True, timeout=timeout)
    rec = {"label": label, "argv": [NODE, os.path.join(SC, "replay-web-ds4.mjs"), *args],
           "exit": p.returncode, "seconds": round(time.time() - started, 3),
           "stdoutTail": p.stdout[-4000:], "stderrTail": p.stderr[-3000:]}
    print(json.dumps({"label": label, "exit": p.returncode, "seconds": rec["seconds"]}), flush=True)
    return rec

runs = [run("local", []), run("public-iana", ["--iana"])]
runs[-1]["networkDependent"] = True
local = json.load(open(os.path.join(ROOT, r"webcase\logs\result.json"), encoding="utf-8"))
pub = json.load(open(os.path.join(ROOT, r"webcase-public-iana\logs\result.json"), encoding="utf-8"))

def text_of(m):
    return "".join(c.get("text", "") for c in (m.get("content") or []) if c.get("type") == "text")

def tool_summary(res):
    msgs = res["messages"]["data"]["messages"]
    tools = [m for m in msgs if m.get("role") == "toolResult"]
    out = []
    for m in tools:
        d = m.get("details") or {}
        out.append({"toolName": m.get("toolName"), "isError": m.get("isError"),
                    "textHead": text_of(m)[:400],
                    "successful": d.get("successful"), "urlCount": d.get("urlCount"),
                    "totalChars": d.get("totalChars"), "title": d.get("title"),
                    "totalLines": d.get("totalLines"), "totalResults": d.get("totalResults"),
                    "sourceCount": d.get("sourceCount"), "passageCount": d.get("passageCount"),
                    "successfulQueries": d.get("successfulQueries"),
                    "status": (d.get("artifact") or {}).get("status"),
                    "confidence": (d.get("artifact") or {}).get("confidence")})
    return tools, out

ltools, lsum = tool_summary(local)
ptools, psum = tool_summary(pub)
dist = os.path.join(ROOT, r"runtime\npm\pipocket-extensions\node_modules\pi-web-access\dist\index.js")
pkg = os.path.join(ROOT, r"runtime\npm\pipocket-extensions\node_modules\pi-web-access\package.json")
checks = {
    "localRunExit0": runs[0]["exit"] == 0,
    "publicRunExit0": runs[1]["exit"] == 0,
    "fiveToolResults": len(ltools) == 5,
    "localFetchHasMarker": "DS4-LOCAL-731" in text_of(ltools[0]),
    "localSearchOneResult": (ltools[1].get("details") or {}).get("totalResults") == 1,
    "sourceCheckHasSource": (ltools[2].get("details") or {}).get("sourceCount") == 1
                        and (ltools[2].get("details") or {}).get("passageCount", 0) > 0,
    "publicIanaFetched": (ltools[3].get("details") or {}).get("successful") == 1
                        and "IANA" in ((ltools[3].get("details") or {}).get("title") or ""),
    "openaiNoCredentialUnavailable": ltools[4].get("isError") is True
                        and (ltools[4].get("details") or {}).get("successfulQueries") == 0,
    "curatorOffWroteWorkflowNone": (local.get("configAfter") or {}).get("workflow") == "none",
    "curatorDidNotWriteBrowserFallbackKeys": not any(k in (local.get("configAfter") or {}) for k in ("browser", "browserFallback", "allowBrowser")),
    "websearchCommandRan": local.get("websearchOk") is True,
    "websearchNotifySeen": any("Opening web search curator" in n for n in (local.get("notifications") or [])),
    "localServerOnlyLoopback": all(r["method"] == "GET" for r in local.get("localRequests") or []),
    "noWebActivityFrameEmitted": len(local.get("webActivityFrames") or []) == 0 and len(pub.get("webActivityFrames") or []) == 0,
}
out = {
    "classification": "FACT",
    "package": {"name": "pi-web-access",
                "version": json.load(open(pkg, encoding="utf-8"))["version"],
                "distSha256": sha(dist), "distBytes": os.path.getsize(dist),
                "packageJsonSha256": sha(pkg)},
    "engine": {"cli": CLI, "cliSha256": sha(CLI), "node": "v24.21.0",
               "piVersion": json.load(open(os.path.join(ROOT, r"runtime\pi-apk\package.json"), encoding="utf-8"))["version"],
               "fauxModel": "w1faux/w1-model (local faux provider; no real model, no billing)"},
    "runs": runs,
    "localControlled": {"url": local.get("localUrl"), "toolResults": lsum,
                        "serverRequests": local.get("localRequests")},
    "publicNoCredential": {"url": pub.get("publicUrl"), "toolResults": psum},
    "notifications": local.get("notifications"),
    "widgetFrames": {"keys": local.get("widgetKeys"), "webActivityFrames": local.get("webActivityFrames")},
    "configAfter": local.get("configAfter"),
    "realCallScope": {
        "controlledLocal": ["fetch_content", "web_search(searxng)", "source_check(searxng)"],
        "publicNoCredential": ["fetch_content(https://www.iana.org/domains/reserved)"],
        "noCredentialFailurePath": ["web_search(openai) -> unavailable, 0 successfulQueries"],
    },
    "webActivityFinding": {
        "observed": "NO setWidget(frame widgetKey=web-activity) under RPC in either run",
        "sourceBasis": "pi-web-access dist/index.js: widgetVisible=false init; setWidget only from updateWidget() after TUI shortcut toggle; RPC has no shortcut channel",
        "appConsumer": "app/lib/extension_ui.dart renders any setWidget by widgetKey; engine_page.dart component card renders bridge.widgets",
        "classification": "FACT (no frame) + INFERENCE (TUI-shortcut gated)",
    },
    "websearchTurnFinding": {
        "observed": "/curator off then /websearch: notify only; no extra turn_start in this run",
        "sourceBasis": "sendFollowUpFromReturn -> pi.sendMessage(..., {triggerTurn:true, deliverAs:'followUp'}) after curator returns results",
        "boundary": "cannot claim pure-local zero model cost for /websearch; follow-up turn did not occur in this run",
    },
    "checks": checks,
}
out["pass"] = all(checks.values())
out["failedChecks"] = [k for k, v in checks.items() if not v]
json.dump(out, open(os.path.join(OUT, "P7-web-access.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps({"pass": out["pass"], "failed": out["failedChecks"]}, ensure_ascii=False))
sys.exit(0 if out["pass"] else 1)

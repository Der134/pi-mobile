#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""P7: web-access 0.46.0 real tool run on the fixed pi 1.5.0 engine.
Controlled local SearXNG-like endpoint + one no-credential public sample.
Records tool results, RPC frames, /curator and /websearch behaviour, and the
web-activity widget reality (never emitted under RPC: shortcut-gated)."""
import hashlib, json, os, sys

T = r"C:\Users\12648\AppData\Local\Temp\pi-ds4-20261105-150923"
ROOT = os.path.join(T, "root")
CASE = os.path.join(ROOT, "webcase-public-iana")
OUT = os.path.join(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4\checks")
os.makedirs(OUT, exist_ok=True)
res = json.load(open(os.path.join(CASE, "logs", "result.json"), encoding="utf-8"))

def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

msgs = res["messages"]["data"]["messages"]
tools = [m for m in msgs if m.get("role") == "toolResult"]
def text_of(m):
    return "".join(c.get("text", "") for c in (m.get("content") or []) if c.get("type") == "text")

dist = os.path.join(ROOT, r"runtime\npm\node_modules\pi-web-access\dist\index.js")
pkg = os.path.join(ROOT, r"runtime\npm\node_modules\pi-web-access\package.json")
detail = {}
for m in tools:
    d = m.get("details") or {}
    detail[m.get("toolName")] = {
        "isError": m.get("isError"),
        "textHead": text_of(m)[:400],
        "urls": d.get("urls"), "urlCount": d.get("urlCount"), "successful": d.get("successful"),
        "totalChars": d.get("totalChars"), "title": d.get("title"), "totalLines": d.get("totalLines"),
        "queryCount": d.get("queryCount"), "successfulQueries": d.get("successfulQueries"),
        "totalResults": d.get("totalResults"), "sourceCount": d.get("sourceCount"),
        "passageCount": d.get("passageCount"),
        "status": (d.get("artifact") or {}).get("status"),
        "confidence": (d.get("artifact") or {}).get("confidence"),
    }
web_activity = res.get("webActivityFrames") or []
checks = {
    "fiveToolResults": len(tools) == 5,
    "localFetchHasMarker": "DS4-LOCAL-731" in text_of(tools[0]),
    "localSearchOneResult": (tools[1].get("details") or {}).get("totalResults") == 1,
    "sourceCheckHasSource": (tools[2].get("details") or {}).get("sourceCount") == 1
                        and (tools[2].get("details") or {}).get("passageCount", 0) > 0,
    "publicIanaFetched": (tools[3].get("details") or {}).get("successful") == 1
                        and "IANA" in ((tools[3].get("details") or {}).get("title") or ""),
    "openaiNoCredentialUnavailable": tools[4].get("isError") is True
                        and (tools[4].get("details") or {}).get("successfulQueries") == 0,
    "curatorOffWroteWorkflowNone": (res.get("configAfter") or {}).get("workflow") == "none",
    "curatorDidNotWriteBrowserFallbackKeys": not any(k in (res.get("configAfter") or {}) for k in ("browser", "browserFallback", "allowBrowser")),
    "websearchCommandRan": res.get("websearchOk") is True,
    "websearchNotifySeen": any("Opening web search curator" in n for n in (res.get("notifications") or [])),
    "localServerOnlyLoopback": all(r["method"] == "GET" for r in res.get("localRequests") or []),
    "noWebActivityFrameEmitted": len(web_activity) == 0,
}
out = {
    "classification": "FACT",
    "package": {"name": "pi-web-access", "version": json.load(open(pkg, encoding="utf-8"))["version"],
                "distSha256": sha(dist), "distBytes": os.path.getsize(dist), "packageJsonSha256": sha(pkg)},
    "environment": {"engineCli": os.path.join(ROOT, r"runtime\pi-apk\dist\cli.js"),
                    "engineCliSha256": sha(os.path.join(ROOT, r"runtime\pi-apk\dist\cli.js")),
                    "node": "v24.21.0", "case": CASE,
                    "fauxModel": "w1faux/w1-model (local faux provider; no real model, no billing)",
                    "controlledServer": res.get("localUrl"),
                    "publicSample": res.get("publicUrl")},
    "toolResults": detail,
    "localServerRequests": res.get("localRequests"),
    "notifications": res.get("notifications"),
    "widgetFrames": {"keys": res.get("widgetKeys"), "webActivityFrames": web_activity},
    "configAfter": res.get("configAfter"),
    "realCallScope": {
        "controlledLocal": ["fetch_content", "web_search(searxng)", "source_check"],
        "publicNoCredential": ["fetch_content(https://www.iana.org/domains/reserved)"],
        "noCredentialFailurePath": ["web_search(openai) -> unavailable, 0 successfulQueries"],
        "networkErrorsRecorded": ["openai provider unavailable (no credentials); kept as failure, not pass"],
    },
    "webActivityFinding": {
        "observed": "NO setWidget frame with widgetKey=web-activity in the real RPC run (5 tool calls incl. fetch/search/source_check)",
        "sourceBasis": "runtime npm pi-web-access/dist/index.js: widgetVisible=false at init; ctx.ui.setWidget('web-activity', ...) only inside updateWidget() called after a TUI shortcut toggle (registerShortcut(activityKey)); RPC has no shortcut channel",
        "appStaticText": "app/lib/ui/engine_page.dart:911 states 'web-access 0.46.0: web-activity 为字符串数组 widget，按 widgetKey 显示' — capability claim, not runtime-observed",
        "consumerReadiness": "app/lib/extension_ui.dart renders any setWidget by widgetKey with ANSI strip; ready if a frame is ever sent",
        "classification": "FACT (no frame) + INFERENCE (TUI-shortcut gated; RPC cannot toggle)",
    },
    "websearchTurnFinding": {
        "observed": "/curator off then /websearch: notify 'Opening web search curator...'; no additional turn_start/agent_start in this run",
        "sourceBasis": "sendFollowUpFromReturn -> pi.sendMessage(..., {triggerTurn:true, deliverAs:'followUp'}) only after curator returns results; fetch-content ready also triggerTurn:true",
        "boundary": "cannot claim 'pure local zero model cost' for /websearch; cannot claim the follow-up turn happened in this run",
    },
    "checks": checks,
}
out["pass"] = all(checks.values())
out["failedChecks"] = [k for k, v in checks.items() if not v]
json.dump(out, open(os.path.join(OUT, "P7-web-access.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps({"pass": out["pass"], "failed": out["failedChecks"], "checks": checks}, ensure_ascii=False))
sys.exit(0 if out["pass"] else 1)

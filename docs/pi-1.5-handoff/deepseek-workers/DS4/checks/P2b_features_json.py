#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""P2b: FEATURES.json - per-package five-layer state (package / load /
registration / real call / RPC frames / App visible / device / gap).
All facts come from DS4's own runs in this TEMP root or from source re-reads;
external-service and device layers stay UNKNOWN with the owner named."""
import hashlib, json, os, re, sys

T = r"C:\Users\12648\AppData\Local\Temp\pi-ds4-20261105-150923"
ROOT = os.path.join(T, "root")
REPO = os.path.join(T, "repo")
OUT = r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4"
CHK = os.path.join(OUT, "checks")

def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

def load(p):
    return json.load(open(p, encoding="utf-8"))

p2 = load(os.path.join(CHK, "P2-six-load.json"))
p4 = load(os.path.join(CHK, "P4-powerline-matrix.json"))
p7 = load(os.path.join(CHK, "P7-web-access.json"))
p8 = load(os.path.join(CHK, "P8-ask-todo-dialogs.json"))
p5 = load(os.path.join(CHK, "P5b-gates.json"))
p6 = load(os.path.join(CHK, "P6-fields44-verification.json"))

def app_lines(rel, pattern, limit=8):
    p = os.path.join(REPO, rel)
    rx = re.compile(pattern)
    out = []
    for i, ln in enumerate(open(p, encoding="utf-8").read().splitlines()):
        if rx.search(ln):
            out.append(f"{rel.replace(chr(92), '/')}:{i + 1}")
            if len(out) >= limit:
                break
    return out

ev = {
    "P2-six-load": os.path.join(CHK, "P2-six-load.json"),
    "P4-powerline-matrix": os.path.join(CHK, "P4-powerline-matrix.json"),
    "P7-web-access": os.path.join(CHK, "P7-web-access.json"),
    "P8-ask-todo-dialogs": os.path.join(CHK, "P8-ask-todo-dialogs.json"),
    "P5b-gates": os.path.join(CHK, "P5b-gates.json"),
    "P6-fields44-verification": os.path.join(CHK, "P6-fields44-verification.json"),
}
evidence_hashes = {k: {"path": v, "sha256": sha(v)} for k, v in ev.items()}

def pkg(name):
    return p2["packages"][name]

packages = {
    "pi-web-access": {
        "package": {"version": pkg("pi-web-access")["version"], "piField": pkg("pi-web-access")["piField"],
                    "entry": pkg("pi-web-access")["entryRelative"], "entrySha256": pkg("pi-web-access")["entrySha256"],
                    "packageJsonSha256": pkg("pi-web-access")["packageJsonSha256"],
                    "lockIntegrity": p2["lockIntegrity"].get("pi-web-access")},
        "coreOperations": ["web_search", "source_check", "fetch_content", "get_search_content", "web_enable (dynamic)",
                           "/websearch", "/curator", "/google-account", "/search", "web-activity widget (TUI shortcut)"],
        "layer1_load": {"status": "PASS", "evidence": "P2 six-load: single-package run exit 0, stderr empty, 5 tools + 4 commands attributed",
                        "tools": p2["perPackageAdded"]["pi-web-access"]["tools"],
                        "commands": p2["perPackageAdded"]["pi-web-access"]["commands"]},
        "layer2_registration": {"status": "PASS", "source": "runtime registry diff vs no-extension baseline"},
        "layer3_realCall": {
            "status": "PASS (controlled + one no-credential public sample)",
            "controlledLocal": "fetch_content 222 chars marker DS4-LOCAL-731; web_search(searxng) 1 source; source_check 1 source/1 passage status unclear 0.30",
            "publicNoCredential": "fetch_content https://www.iana.org/domains/reserved 3200 chars / 154 lines / 'IANA-managed Reserved Domains'",
            "noCredentialFailure": "web_search(openai) -> unavailable, 0 successfulQueries (kept as failure, not pass)",
            "evidence": "P7-web-access.json",
        },
        "layer4_rpcFrames": {
            "status": "PARTIAL",
            "observed": ["tool_execution_start/end x5", "notify 'Opening web search curator...'"],
            "notObserved": ["setWidget widgetKey=web-activity (0 frames)"],
            "why": "pi-web-access dist: widgetVisible=false at init; updateWidget() only after TUI shortcut toggle; RPC has no shortcut channel",
            "appVisibleConsumer": app_lines(r"app\lib\ui\engine_page.dart", r"web-activity") + app_lines(r"app\lib\local_commands.dart", r"webAccessAndroidHint|curator|websearch"),
        },
        "layer5_appVisible": {
            "status": "PARTIAL",
            "toolCardsAndHint": "real tool results render as tool cards; /websearch Android hint via local_commands.dart:131-141 + chat_page.dart:1023-1036 forwarding",
            "widget": "generic widget renderer by widgetKey exists (engine_page.dart:930-938) but no web-activity frame is ever sent under RPC, so the static text at engine_page.dart:911 is not exercised",
        },
        "layer6_device": {"status": "UNKNOWN", "owner": "DS6", "needs": "same final asset package; Android xdg-open absence + LAN/proxy conditions"},
        "gaps": [
            "web-activity widget never emitted under RPC (TUI-shortcut gated): App static text overstates what RPC will show",
            "Android has no browser-open channel for /websearch curator page (xdg-open ENOENT/EACCES); App hint explains, no in-app browser",
            "real paid/commercial search provider branch and real OAuth flows are UNKNOWN (no authorization in this round)",
        ],
        "evidence": evidence_hashes,
    },
    "@juicesharp/rpiv-ask-user-question": {
        "package": {"version": pkg("@juicesharp/rpiv-ask-user-question")["version"],
                    "piField": pkg("@juicesharp/rpiv-ask-user-question")["piField"],
                    "entry": pkg("@juicesharp/rpiv-ask-user-question")["entryRelative"],
                    "entrySha256": pkg("@juicesharp/rpiv-ask-user-question")["entrySha256"],
                    "packageJsonSha256": pkg("@juicesharp/rpiv-ask-user-question")["packageJsonSha256"],
                    "lockIntegrity": p2["lockIntegrity"].get("@juicesharp/rpiv-ask-user-question")},
        "coreOperations": ["ask_user_question tool (model-only)", "RPC fallback: one select/input dialog per question", "cancel/decline path"],
        "layer1_load": {"status": "PASS", "evidence": "P2: 1 tool attributed", "tools": p2["perPackageAdded"]["@juicesharp/rpiv-ask-user-question"]["tools"]},
        "layer2_registration": {"status": "PASS"},
        "layer3_realCall": {
            "status": "PASS",
            "selectRoundTrip": "select 'DS4 single select question?' -> response option line -> tool result contains Alpha",
            "multiSelectDegradedInput": "multiSelect question -> input dialog -> '1,3' -> tool result contains One and Three",
            "cancel": "select responded {cancelled:true} -> questionnaire cancelled/declined result",
            "evidence": "P8-ask-todo-dialogs.json (askTodo.toolResults, dialogRequests)",
        },
        "layer4_rpcFrames": {"status": "PASS", "observed": ["extension_ui_request select with id/title/options", "extension_ui_request input with placeholder", "extension_ui_response correlation", "tool_execution_end with answer text"]},
        "layer5_appVisible": {"status": "PASS (host-side)", "consumer": app_lines(r"app\lib\extension_ui.dart", r"case 'select'|case 'confirm'|case 'input'|case 'editor'|selectDialog|confirmDialog|inputDialog|editorDialog")},
        "layer6_device": {"status": "UNKNOWN", "owner": "DS6", "needs": "real device dialog rendering + IME"},
        "gaps": ["package RPC path does not use confirm/editor (select+input only, source rpc-fallback.ts:88-98)",
                 "multiSelect is a text-number fallback by design (documented parity trade-off)"],
        "evidence": evidence_hashes,
    },
    "@juicesharp/rpiv-todo": {
        "package": {"version": pkg("@juicesharp/rpiv-todo")["version"], "piField": pkg("@juicesharp/rpiv-todo")["piField"],
                    "entry": pkg("@juicesharp/rpiv-todo")["entryRelative"], "entrySha256": pkg("@juicesharp/rpiv-todo")["entrySha256"],
                    "packageJsonSha256": pkg("@juicesharp/rpiv-todo")["packageJsonSha256"],
                    "lockIntegrity": p2["lockIntegrity"].get("@juicesharp/rpiv-todo")},
        "coreOperations": ["todo tool create/list/update/delete (also get/clear)", "/todos command", "aboveEditor overlay widget (TUI factory)"],
        "layer1_load": {"status": "PASS", "evidence": "P2: 1 tool + 1 command", "tools": p2["perPackageAdded"]["@juicesharp/rpiv-todo"]["tools"],
                        "commands": p2["perPackageAdded"]["@juicesharp/rpiv-todo"]["commands"]},
        "layer2_registration": {"status": "PASS"},
        "layer3_realCall": {"status": "PASS", "evidence": "P8: create -> 'Created #1', list shows DS4 probe task, update -> completed, delete -> deleted; /todos -> 'No todos yet'",
                            "stateEntries": "entry_appended customType=rpiv-todo-state x3 (create/update/delete)"},
        "layer4_rpcFrames": {"status": "PARTIAL", "observed": ["tool_execution_end", "entry_appended rpiv-todo-state", "setWidget rpiv-todos clear-only frames x2 (no widgetLines)"],
                             "why": "overlay renderer is a closure factory; RPC only supports string arrays"},
        "layer5_appVisible": {"status": "PARTIAL", "toolCards": "todo tool results render as tool cards",
                              "staticText": app_lines(r"app\lib\ui\engine_page.dart", r"rpiv-todo"),
                              "noOverlayPanel": True},
        "layer6_device": {"status": "UNKNOWN", "owner": "DS6"},
        "gaps": ["overlay cannot be displayed under RPC (factory not transmittable); no derived App todo panel implemented (optional, not added)"],
        "evidence": evidence_hashes,
    },
    "pi-lens": {
        "package": {"version": pkg("pi-lens")["version"], "piField": pkg("pi-lens")["piField"],
                    "entry": pkg("pi-lens")["entryRelative"], "entrySha256": pkg("pi-lens")["entrySha256"],
                    "packageJsonSha256": pkg("pi-lens")["packageJsonSha256"],
                    "lockIntegrity": p2["lockIntegrity"].get("pi-lens")},
        "coreOperations": ["13 tools (ast_grep_search/replace/outline, lsp_navigation, lens_diagnostics, symbol_search, effective_config, ...)",
                           "9 commands", "status pi-lens-lsp", "TUI diagnostics widget (mode-gated by package)"],
        "layer1_load": {"status": "PASS", "evidence": "P2: 13 tools + 9 commands attributed",
                        "tools": p2["perPackageAdded"]["pi-lens"]["tools"], "commands": p2["perPackageAdded"]["pi-lens"]["commands"]},
        "layer2_registration": {"status": "PASS"},
        "layer3_realCall": {"status": "DEFERRED", "owner": "DS2 (Android/lens tool matrix) + DS6 (device)",
                            "note": "DS4 only establishes clean load/registration; per-tool real use not re-run here (W1 E1 ast_grep_outline was Windows desktop)"},
        "layer4_rpcFrames": {"status": "PARTIAL", "observed": ["setStatus pi-lens-lsp (with ANSI)", "setWidget suppressed by package own mode gate"],
                             "basis": "W1 E1 + fixed package source; DS4 has not re-emitted in this round"},
        "layer5_appVisible": {"status": "PARTIAL", "statusRender": app_lines(r"app\lib\ui\engine_page.dart", r"statusText|stripAnsi"),
                              "staticText": app_lines(r"app\lib\ui\engine_page.dart", r"pi-lens")},
        "layer6_device": {"status": "UNKNOWN", "owner": "DS2/DS6",
                          "nativeGap": "@ast-grep/napi and @ast-grep/cli have no android platform packages (fixed npm tree optionalDependencies)"},
        "gaps": ["Android native AST/LSP closure unresolved (DS2 decision point)", "per-tool availability on Android UNKNOWN"],
        "evidence": evidence_hashes,
    },
    "pi-powerline-footer": {
        "package": {"version": pkg("pi-powerline-footer")["version"], "piField": pkg("pi-powerline-footer")["piField"],
                    "entry": pkg("pi-powerline-footer")["entryRelative"], "afterImageSha256": p4["engine"]["powerlineAfterSha256"],
                    "originalSha256": p4["engine"]["powerlineOriginalSha256"],
                    "packageJsonSha256": pkg("pi-powerline-footer")["packageJsonSha256"],
                    "lockIntegrity": p2["lockIntegrity"].get("pi-powerline-footer"),
                    "acceptedPatch": "C4-R1/main-task/powerline-rpc.patch (SHA 52fc1d0c...) applies cleanly to fixed 0.22.0, after-image 006a9b6d..."},
        "coreOperations": ["footer/header/editor/custom (terminal-only, RPC no-op)", "9 commands incl /queue /stash-history /powerline",
                           "RPC adaptation: select dialogs, set_editor_text, powerline-status and powerline-queue-preview string widgets"],
        "layer1_load": {"status": "PASS", "evidence": "P2: 0 tools + 9 commands", "commands": p2["perPackageAdded"]["pi-powerline-footer"]["commands"]},
        "layer2_registration": {"status": "PASS"},
        "layer3_realCall": {
            "status": "PASS (patched after-image)",
            "queueStash": "5 real select round-trips; editorText ['probe-C4-queued-text','probe-C4-stashed-text']; queue status sent",
            "stateWidgetFields": "model/context/cost/cwd/git lines from the package's own buildSegmentContext",
            "queueWidgetIndependentKey": "powerline-queue-preview carries the active queue item text",
            "cancelSessionSwitchRestart": "dialog cancel keeps queued; new_session hides session items; restart shows no stale item; per-key clear",
            "disabledGate": "after /powerline disable, opening /queue republishes 0 non-empty widgets",
            "widgetsOff": "editorPerf.options.widgets=false => 0 non-empty widget frames",
            "preferencesRetained": "isolated agent settings keep powerline.welcome/workingVibes values; package patch does not write settings",
            "redExample": "unpatched original: 0 dialogs, 0 editorText, no state widget (both queue and state scripts exit 1)",
            "evidence": "P4-powerline-matrix.json",
        },
        "layer4_rpcFrames": {"status": "PASS", "observed": ["extension_ui_request select", "set_editor_text", "setWidget powerline-status", "setWidget powerline-queue-preview", "setStatus clears"],
                             "footerHeaderEditorCustomFrames": 0,
                             "boundaryNote": "footer/header/editor/custom are no-op in RPC for both pi 1.3.0 and 1.5.0; App cannot detect content that was never sent"},
        "layer5_appVisible": {"status": "PASS (host renderer)", "widgets": app_lines(r"app\lib\ui\engine_page.dart", r"widgetKey|组件 "),
                              "editorText": app_lines(r"app\lib\chat_page.dart", r"takeEditorText|set_editor_text"),
                              "status": app_lines(r"app\lib\ui\engine_page.dart", r"Status |状态 ")},
        "layer6_device": {"status": "UNKNOWN", "owner": "DS6"},
        "gaps": ["terminal editor/reply/bash-mode have no full RPC equivalent (declared boundary)",
                 "powerline settings writer overlaps DS1 common-lock work: DS4 must NOT touch it (DS1 owns writer)",
                 "DS5 must rebuild the engine asset with this after-image (not just a manifest change)"],
        "evidence": evidence_hashes,
    },
    "pi-subagents": {
        "package": {"version": pkg("pi-subagents")["version"], "piField": pkg("pi-subagents")["piField"],
                    "entry": pkg("pi-subagents")["entryRelative"], "entrySha256": pkg("pi-subagents")["entrySha256"],
                    "packageJsonSha256": pkg("pi-subagents")["packageJsonSha256"],
                    "lockIntegrity": p2["lockIntegrity"].get("pi-subagents")},
        "coreOperations": ["subagent/contact_supervisor/bg_wait/subagents_enable tools", "19 commands", "async status snapshot widget with PI_SUBAGENT_ASYNC_JSON: prefix"],
        "layer1_load": {"status": "PASS", "evidence": "P2: 4 tools + 19 commands",
                        "tools": p2["perPackageAdded"]["pi-subagents"]["tools"], "commands": p2["perPackageAdded"]["pi-subagents"]["commands"]},
        "layer2_registration": {"status": "PASS"},
        "layer3_realCall": {"status": "DEFERRED", "owner": "C3 (foreground/background/cancel) + DS6 (device)",
                            "note": "DS4 only establishes clean load/registration; delegation matrix not re-run here"},
        "layer4_rpcFrames": {"status": "PARTIAL", "observed": ["tool frames only (registration run)"],
                             "asyncSnapshot": "package defines ASYNC_STATUS_SNAPSHOT_WIDGET_PREFIX='PI_SUBAGENT_ASYNC_JSON:' for widget lines; App has no parser for that prefix (1 hit = static text only)"},
        "layer5_appVisible": {"status": "PARTIAL",
                              "delegateView": app_lines(r"app\lib\chat_page.dart", r"委派|subagent"),
                              "asyncRunsFilesystem": app_lines(r"app\lib\async_runs.dart", r"status\.json|subagent-log|async-subagent"),
                              "staticText": app_lines(r"app\lib\ui\engine_page.dart", r"PI_SUBAGENT_ASYNC_JSON")},
        "layer6_device": {"status": "UNKNOWN", "owner": "C3/DS6"},
        "gaps": ["RPC async snapshot frames (PI_SUBAGENT_ASYNC_JSON:) are not consumed by App; App reads run dirs instead (works, but static text implies frame parsing)",
                 "Android async runner support UNKNOWN (C3/DS6)"],
        "evidence": evidence_hashes,
    },
}
out = {
    "classification": "FACT",
    "task": "DS4 step 1 - fixed six packages per-package five-layer state",
    "generatedFrom": "DS4 own runs on fixed pi 1.5.0 asset (W3 pi.tgz) + fixed npm tree (C3 fixed-npm.tgz) in own TEMP; App consumers re-read from rebuilt 602-file source",
    "notIncluded": "7th local magpie.ts instance is explicitly outside the six-package scope and was not loaded/measured",
    "versionMatrix": {"pi-web-access": "0.46.0", "rpiv-ask-user-question": "2.15.0", "rpiv-todo": "2.15.0",
                      "pi-lens": "4.4.8", "pi-powerline-footer": "0.22.0 (C4 RPC after-image)", "pi-subagents": "0.84.0"},
    "engine": p2["engine"],
    "environment": {"isolated": True, "packages": [], "credentialsRead": False, "deviceActions": 0,
                    "realPaidCalls": 0, "fauxModel": "w1faux/w1-model (local script-driven provider)"},
    "sharedGates": {"analyze": p5["checks"]["analyzeTextNoIssues"], "widgetTests": p5["checks"]["widgetTestsAllPassed"],
                    "fields44Pointers": p6["checks"]["allPointersResolveWithSameCategory"]},
    "packages": packages,
    "deviceLayer": "UNKNOWN for all six: DS6 owns same-final-package device acceptance (see DS6-DEVICE-STEPS.md)",
}
json.dump(out, open(os.path.join(OUT, "FEATURES.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
checks = {
    "sixPackages": len(packages) == 6,
    "allHaveFiveLayers": all(all(k in v for k in ("layer1_load", "layer2_registration", "layer3_realCall",
                                                  "layer4_rpcFrames", "layer5_appVisible", "layer6_device"))
                             for v in packages.values()),
    "magpieExcluded": "magpie" not in [k for k in packages] and "magpie" not in json.dumps(out["versionMatrix"]),
    "powerlinePass": p4["pass"],
    "webAccessPass": p7["pass"],
    "askTodoDialogsPass": p8["pass"],
    "sixLoadPass": p2["pass"],
}
out["checks"] = checks
out["pass"] = all(checks.values())
json.dump(out, open(os.path.join(OUT, "FEATURES.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps({"pass": out["pass"], "checks": checks}, ensure_ascii=False))
sys.exit(0 if out["pass"] else 1)

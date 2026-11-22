# DS6 handoff from DS2 R1 (device matrix + public reset)

**Fixed package**: pipocket-engine16-lead-debug.apk sha256 59617510bb8e5b742cbfb54b30e80d1c126766c304e96c7aa1df3f6d0c34555a; package com.pipocket.pipoc.lead.debug; real tablet installs remain DS6 scope.

## A. 13-tool matrix on Android (what DS2 proved on its own emulator)

1. Use a project workspace, not the App support/home dir: symbol_search refuses a root at/above home (/data/data/<pkg>/files) with "Word index build was refused for safety". DS6 must select a workspace subdirectory in the App before starting the engine.
2. Enable lens: global pihome/settings.json packages: ["npm:pi-lens@4.4.8"] (bare "pi-lens" is parsed by pi as a local path and loads nothing).
3. Fixed matrix fixture limitation (FACT, emulator): pi_lens_activate_tools performs a deferred tool-set mutation; after its tool result the agent loop did not resume (run5 raw logs: checks/DEVICE-EVENTS-RUN5-STALL.jsonl, checks/PI-SESSION-RUN5-STALL.jsonl, UI screenshot in logs/android-shots/r5-*). For DS2 R1 device evidence the harness pre-activated the situational tools at session_start through the public extension API pi.setActiveTools([...]) (fixture diff sha 8ea6f4c5...); the activate tool is still exercised as tool #1.
4. Android evidence already obtained (own emulator, own debug package): 13/13 tools invoked; real typescript language server confirmed TS2322 (lspFilesConfirmed=1, blocking rule typescript:2322) and TS6133 advisory; lens_diagnostic_mark defer left bytes unchanged and suppress wrote an inline pi-lens-ignore comment (sha d68fa688 -> 50c1709); refresh after suppress reported only TS2322 with no 6133. Data: checks/MATRIX-SUMMARY.json, checks/TOOL-SCHEMAS.json, checks/DEVICE-EVENTS-RUN7.jsonl, checks/PI-SESSION-RUN7.jsonl.
5. Known failures to re-check on frozen package/device: ast_grep_search/replace/outline returned "ast-grep CLI not found" although files/pipocket-lens-bin/ast-grep is an executable symlink printing ast-grep 0.51.0 when run directly (pi-lens CLI discovery limitation, open item); project_report returned "No review graph cached...retry shortly" in the home-dir workspace.
6. Set engine_args.json env NODE_OPTIONS=--max-old-space-size=1536 (or larger): the default heap OOMs while loading pi-lens 4.4.8 (raw crash log: checks/ANDROID-MATRIX-RUN1-OOM.json).

## B. Public reset / hidden residue readback

DS2 R1 staged residue + canaries on the emulator (files recorded in checks/ANDROID-RESET-REPAIR.json), but the engine page stayed in a cleanup/force-reset state and the public "reset engine assets" tap was not reached before the run window ended; prior-round claims that lacked raw hidden-item readback are corrected to UNKNOWN in docs/CORRECTIONS.md with the exact missing evidence and reproduction steps. DS6 must produce on the frozen package: quarantine listing including hidden .pipocket-lens-assets-old-*/-staging-* with content sha256, canary hashes unchanged, and .installed.installedAt before/after a missing-file repair read directly from the device.

## C. Cleanup discipline

Only own debug package/emulator; no tablet/phone commands from DS2; DS6 remains responsible for its own device cleanup and real-tablet visual gates.

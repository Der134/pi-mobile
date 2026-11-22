# 异步子代理可行性探针 v2

## 0 基础
- execPath = `/data/app/~~Jt4mlODGNe0-kmMbVNUNZg==/com.pipocket.pipoc-geP1VLy6VFNJmQXVj2LvJg==/lib/arm64/libnode.so`
- node v26.4.0 · uid=10304 · TMPDIR=/data/user/0/com.pipocket.pipoc/cache

## 1 符号链接 `/data/user/0/com.pipocket.pipoc/files/bin/node` → libnode.so
- created=true err=- x_ok=true x_err=-

## 2 exec 实验
- **directExecPath** status=0 err=- stdout="A-OK" stderr=""
- **symlinkFullPath** status=0 err=- stdout="B1-OK" stderr=""
- **symlinkViaPath** status=0 err=- stdout="B2-OK" stderr=""
- **nodejsViaPath** status=0 err=- stdout="B3-OK" stderr=""
- **symlinkRunScript** status=0 err=- stdout="SCRIPT-OK /data/app/~~Jt4mlODGNe0-kmMbVNUNZg==/com.pipocket.pipoc-geP1VLy6VFNJmQXVj2LvJg==/lib/arm64/libnode.so /data/user/0/com.pipocket.pipoc/files/bin/probe-script.js" stderr=""
- **privateCopy** status=- err=EACCES(spawnSync /data/user/0/com.pipocket.pipoc/files/bin/nodecopy EACCES) stdout="" stderr="" copy{x_ok=true,x_err=null}
- **bareNodeNoPath** status=0 err=- stdout="D-OK" stderr=""

## 3 pi-subagents 宿主解析
- piPackageRoot = "/data/data/com.pipocket.pipoc/files/pi-apk"
- installedRoot = null
- isAsyncAvailable = true
- resolveNodeExecutable() = "node"（现进程）
- resolveNodeExecutable(<link>) = "/data/user/0/com.pipocket.pipoc/files/bin/node"（模拟：引擎经符号链接启动）
- peer 别名：resolved=12 missing=0 

## 4 其它
- `readdirApp` = "EACCES"
- `tmpWrite` = "EACCES"
- `pihomeBin` = ["node","nodejs","probe-script.js"]

## 4b 异步 run 目录布局
- os.tmpdir() = "/data/user/0/com.pipocket.pipoc/cache"
- pi-subagents-* 根目录 = ["<tmp>/pi-subagents-uid-10304"]
- 📄 <tmp>/pi-subagents-uid-10304/.async-retention-cursor.json (394B) head="{\n  \"version\": 1,\n  \"runAfter\": \"aa8ef3bc-5b2b-4020-826e-53d683fdf10f\",\n  \"resultPublicAfter\": \"foreground-history.json\",\n  \"resultReplayAfter\": \"completion-replay/a1b3ef95-986f-4752-a0a5-1d0a75a42de7.json\",\n  \"resultArchiveAfter\": \"output-"
- 📄 <tmp>/pi-subagents-uid-10304/async-cfg-aa8ef3bc-5b2b-4020-826e-53d683fdf10f.json (35994B) head="{\n  \"id\": \"aa8ef3bc-5b2b-4020-826e-53d683fdf10f\",\n  \"toolCallId\": \"call_00_hl9Ezu39ndjl9PflqZUz1524\",\n  \"steps\": [\n    {\n      \"parentSessionId\": \"01a12850-446e-733d-bc89-f920d4a5e735\",\n      \"parentSessionFile\": \"/data/user/0/com.pipocket."
- 📄 <tmp>/pi-subagents-uid-10304/async-retention-maintenance.jsonl (7383B) 
- 📁 <tmp>/pi-subagents-uid-10304/async-subagent-results
- 📁 <tmp>/pi-subagents-uid-10304/async-subagent-results/completion-replay
- 📄 <tmp>/pi-subagents-uid-10304/async-subagent-results/completion-replay/a1b3ef95-986f-4752-a0a5-1d0a75a42de7.json (2406B) head="{\n  \"version\": 1,\n  \"runId\": \"a1b3ef95-986f-4752-a0a5-1d0a75a42de7\",\n  \"sessionId\": \"/data/user/0/com.pipocket.pipoc/files/pihome/sessions/--storage-emulated-0-pi agent-default--/2026-10-11T03-45-43-766Z_01a12911-0555-7359-ac6d-8756c5219862"
- 📄 <tmp>/pi-subagents-uid-10304/async-subagent-results/foreground-history.json (38202B) head="{\n  \"version\": 1,\n  \"runs\": [\n    {\n      \"runId\": \"650e9b2d-6d5e-417c-bc73-4be2133195a8\",\n      \"mode\": \"single\",\n      \"cwd\": \"/storage/emulated/0/pi agent/default\",\n      \"sessionId\": \"/data/user/0/com.pipocket.pipoc/files/pihome/session"
- 📁 <tmp>/pi-subagents-uid-10304/async-subagent-results/output-archives
- 📄 <tmp>/pi-subagents-uid-10304/async-subagent-results/output-archives/a1b3ef95-986f-4752-a0a5-1d0a75a42de7.json (396B) head="{\n  \"version\": 1,\n  \"runId\": \"a1b3ef95-986f-4752-a0a5-1d0a75a42de7\",\n  \"createdAt\": 1791690389904,\n  \"entries\": [\n    {\n      \"agent\": \"scout\",\n      \"resultIndex\": 0,\n      \"source\": \"output-artifact\",\n      \"path\": \"/data/user/0/com.pipoc"
- 📁 <tmp>/pi-subagents-uid-10304/async-subagent-results/result-index
- 📁 <tmp>/pi-subagents-uid-10304/async-subagent-results/result-index/observers
- 📁 <tmp>/pi-subagents-uid-10304/async-subagent-results/result-index/runs
- 📁 <tmp>/pi-subagents-uid-10304/async-subagent-results/result-index/sessions
- 📁 <tmp>/pi-subagents-uid-10304/async-subagent-results/result-index/tool-calls
- 📁 <tmp>/pi-subagents-uid-10304/async-subagent-results/result-leases
- 📁 <tmp>/pi-subagents-uid-10304/async-subagent-results/result-pending
- 📁 <tmp>/pi-subagents-uid-10304/async-subagent-results/result-pending/~sha256-96155ff483f2fc2f8a80573c2deedc69943bdd9ae8261347710ca32ddc76dc72
- 📁 <tmp>/pi-subagents-uid-10304/async-subagent-runs
- 📁 <tmp>/pi-subagents-uid-10304/async-subagent-runs/.active-runs
- 📁 <tmp>/pi-subagents-uid-10304/async-subagent-runs/.active-runs/tool-calls
- 📁 <tmp>/pi-subagents-uid-10304/async-subagent-runs/.terminal-runs
- 📁 <tmp>/pi-subagents-uid-10304/async-subagent-runs/.terminal-runs/@tool-calls
- 📁 <tmp>/pi-subagents-uid-10304/async-subagent-runs/.terminal-runs/~sha256-96155ff483f2fc2f8a80573c2deedc69943bdd9ae8261347710ca32ddc76dc72
- 📁 <tmp>/pi-subagents-uid-10304/async-subagent-runs/a1b3ef95-986f-4752-a0a5-1d0a75a42de7
- 📁 <tmp>/pi-subagents-uid-10304/async-subagent-runs/a1b3ef95-986f-4752-a0a5-1d0a75a42de7/control
- 📄 <tmp>/pi-subagents-uid-10304/async-subagent-runs/a1b3ef95-986f-4752-a0a5-1d0a75a42de7/events.jsonl (64529B) 
- 📄 <tmp>/pi-subagents-uid-10304/async-subagent-runs/a1b3ef95-986f-4752-a0a5-1d0a75a42de7/mission.json (394B) head="{\n  \"schemaVersion\": 1,\n  \"missionId\": \"e4e9542b-4e91-4706-80aa-07f8a3946322\",\n  \"projectRoot\": \"/storage/emulated/0/pi agent/default\",\n  \"missionDir\": \"/data/user/0/com.pipocket.pipoc/files/pihome/missions/projects/ae4b7e96dfdd745cf4db1489"
- 📄 <tmp>/pi-subagents-uid-10304/async-subagent-runs/a1b3ef95-986f-4752-a0a5-1d0a75a42de7/output-0.log (2010B) head="Task: Read-only reconnaissance of ./fx6 directory. Read the 2 files bg1.txt and bg2.txt and report each MARKER string found in them. The files are small (24 bytes each). Return just the MARKER strings.\n---\n**Output:**\nWrite your findings to"
- 📄 <tmp>/pi-subagents-uid-10304/async-subagent-runs/a1b3ef95-986f-4752-a0a5-1d0a75a42de7/process-terminal-candidate.json (209B) head="{\n  \"version\": 1,\n  \"runId\": \"a1b3ef95-986f-4752-a0a5-1d0a75a42de7\",\n  \"runnerProcessInstanceId\": \"c4068177-67cd-42f7-bcbf-2572cde92c16\",\n  \"writers\": {\n    \"0\": []\n  },\n  \"expectedWriters\": {\n    \"0\": 0\n  }\n}"
- 📄 <tmp>/pi-subagents-uid-10304/async-subagent-runs/a1b3ef95-986f-4752-a0a5-1d0a75a42de7/process-terminal.json (435B) head="{\n  \"version\": 1,\n  \"state\": \"observed\",\n  \"runId\": \"a1b3ef95-986f-4752-a0a5-1d0a75a42de7\",\n  \"runnerProcessInstanceId\": \"c4068177-67cd-42f7-bcbf-2572cde92c16\",\n  \"observedAt\": 1791690389912,\n  \"instances\": [\n    {\n      \"kind\": \"runner\",\n "
- 📄 <tmp>/pi-subagents-uid-10304/async-subagent-runs/a1b3ef95-986f-4752-a0a5-1d0a75a42de7/recovery-descriptor.json (4376B) head="{\n  \"version\": 1,\n  \"launchContractDigest\": \"bf7ebf425d1465235bb960e56a301972c796dfbe930fd1b70b856d1be1447fbc\",\n  \"runFanoutBudget\": {\n    \"version\": 1,\n    \"rootRunId\": \"c17aa2df-b423-4d98-88c8-7dc1b3f81efd\",\n    \"directory\": \"/data/user/0"
- 📄 <tmp>/pi-subagents-uid-10304/async-subagent-runs/a1b3ef95-986f-4752-a0a5-1d0a75a42de7/run-fanout-budget.json (242B) head="{\"version\":1,\"rootRunId\":\"c17aa2df-b423-4d98-88c8-7dc1b3f81efd\",\"directory\":\"/data/data/com.pipocket.pipoc/cache/pi-subagents-uid-10304/run-fanout-budgets/c17aa2df-b423-4d98-88c8-7dc1b3f81efd-a43026b3-1fd9-4848-958c-7a96ddf312bd\",\"limit\":64"
- 📄 <tmp>/pi-subagents-uid-10304/async-subagent-runs/a1b3ef95-986f-4752-a0a5-1d0a75a42de7/runner.stderr.log (0B) head=""
- 📄 <tmp>/pi-subagents-uid-10304/async-subagent-runs/a1b3ef95-986f-4752-a0a5-1d0a75a42de7/runner.stdout.log (0B) head=""
- 📄 <tmp>/pi-subagents-uid-10304/async-subagent-runs/a1b3ef95-986f-4752-a0a5-1d0a75a42de7/status.json (8051B) head="{\n  \"lifecycleArtifactVersion\": 3,\n  \"runId\": \"a1b3ef95-986f-4752-a0a5-1d0a75a42de7\",\n  \"toolCallId\": \"call_00_egCA8Jt5uw4GihJHhs7m2735\",\n  \"sessionId\": \"/data/user/0/com.pipocket.pipoc/files/pihome/sessions/--storage-emulated-0-pi agent-de"
- 📄 <tmp>/pi-subagents-uid-10304/async-subagent-runs/a1b3ef95-986f-4752-a0a5-1d0a75a42de7/subagent-log-a1b3ef95-986f-4752-a0a5-1d0a75a42de7.md (1050B) head="# Subagent run a1b3ef95-986f-4752-a0a5-1d0a75a42de7\n\n- **Mode:** single\n- **CWD:** /storage/emulated/0/pi agent/default\n- **Started:** 2026-10-11T03:46:22.523Z\n- **Ended:** 2026-10-11T03:46:29.871Z\n- **Duration:** 7.3s\n- **Session:** /data/"
- 📁 <tmp>/pi-subagents-uid-10304/async-subagent-runs/aa8ef3bc-5b2b-4020-826e-53d683fdf10f
- 📄 <tmp>/pi-subagents-uid-10304/async-subagent-runs/aa8ef3bc-5b2b-4020-826e-53d683fdf10f/events.jsonl (486B) 
- 📄 <tmp>/pi-subagents-uid-10304/async-subagent-runs/aa8ef3bc-5b2b-4020-826e-53d683fdf10f/process-terminal.json (409B) head="{\n  \"version\": 1,\n  \"state\": \"unknown\",\n  \"runId\": \"aa8ef3bc-5b2b-4020-826e-53d683fdf10f\",\n  \"runnerProcessInstanceId\": \"6e56c4cc-ec26-4fc2-9bdc-24175bd777eb\",\n  \"reason\": \"runner-candidate-missing\",\n  \"instances\": [\n    {\n      \"kind\": \"ru"
- 📄 <tmp>/pi-subagents-uid-10304/async-subagent-runs/aa8ef3bc-5b2b-4020-826e-53d683fdf10f/recovery-descriptor.json (4433B) head="{\n  \"version\": 1,\n  \"launchContractDigest\": \"8b7f4bb82322da1138a8282d43b5d55492a93a7fbc92df6a0175afeec1afd5ba\",\n  \"runFanoutBudget\": {\n    \"version\": 1,\n    \"rootRunId\": \"2fd980a1-67b3-4bed-8f74-f85c7bc0cfa2\",\n    \"directory\": \"/data/user/0"
- 📄 <tmp>/pi-subagents-uid-10304/async-subagent-runs/aa8ef3bc-5b2b-4020-826e-53d683fdf10f/run-fanout-budget.json (242B) head="{\"version\":1,\"rootRunId\":\"2fd980a1-67b3-4bed-8f74-f85c7bc0cfa2\",\"directory\":\"/data/data/com.pipocket.pipoc/cache/pi-subagents-uid-10304/run-fanout-budgets/2fd980a1-67b3-4bed-8f74-f85c7bc0cfa2-3de87176-df87-468b-b8c1-450d1ddc0357\",\"limit\":64"
- 📄 <tmp>/pi-subagents-uid-10304/async-subagent-runs/aa8ef3bc-5b2b-4020-826e-53d683fdf10f/runner.stderr.log (0B) head=""
- 📄 <tmp>/pi-subagents-uid-10304/async-subagent-runs/aa8ef3bc-5b2b-4020-826e-53d683fdf10f/runner.stdout.log (0B) head=""
- 📁 <tmp>/pi-subagents-uid-10304/nested-subagent-events
- 📁 <tmp>/pi-subagents-uid-10304/nested-subagent-events/.route-index
- 📁 <tmp>/pi-subagents-uid-10304/nested-subagent-events/.route-index/roots
- 📁 <tmp>/pi-subagents-uid-10304/nested-subagent-events/05d9afb2-9b9d-4545-9b5d-d29de2b3801d-b9e3b6ee-36b8-44cc-91f0-1d74fdfc81b4
- 📁 <tmp>/pi-subagents-uid-10304/nested-subagent-events/05d9afb2-9b9d-4545-9b5d-d29de2b3801d-b9e3b6ee-36b8-44cc-91f0-1d74fdfc81b4/controls
- 📁 <tmp>/pi-subagents-uid-10304/nested-subagent-events/05d9afb2-9b9d-4545-9b5d-d29de2b3801d-b9e3b6ee-36b8-44cc-91f0-1d74fdfc81b4/events
- 📄 <tmp>/pi-subagents-uid-10304/nested-subagent-events/05d9afb2-9b9d-4545-9b5d-d29de2b3801d-b9e3b6ee-36b8-44cc-91f0-1d74fdfc81b4/route.json (148B) head="{\n  \"rootRunId\": \"05d9afb2-9b9d-4545-9b5d-d29de2b3801d\",\n  \"capabilityToken\": \"b9e3b6ee-36b8-44cc-91f0-1d74fdfc81b4\",\n  \"createdAt\": 1791681087847\n}"
- 📁 <tmp>/pi-subagents-uid-10304/nested-subagent-events/2fd980a1-67b3-4bed-8f74-f85c7bc0cfa2-1d5473f7-337a-46bd-ad86-92bcf0d99099
- 📁 <tmp>/pi-subagents-uid-10304/nested-subagent-events/2fd980a1-67b3-4bed-8f74-f85c7bc0cfa2-1d5473f7-337a-46bd-ad86-92bcf0d99099/controls
- 📁 <tmp>/pi-subagents-uid-10304/nested-subagent-events/2fd980a1-67b3-4bed-8f74-f85c7bc0cfa2-1d5473f7-337a-46bd-ad86-92bcf0d99099/events
- 📄 <tmp>/pi-subagents-uid-10304/nested-subagent-events/2fd980a1-67b3-4bed-8f74-f85c7bc0cfa2-1d5473f7-337a-46bd-ad86-92bcf0d99099/route.json (148B) head="{\n  \"rootRunId\": \"2fd980a1-67b3-4bed-8f74-f85c7bc0cfa2\",\n  \"capabilityToken\": \"1d5473f7-337a-46bd-ad86-92bcf0d99099\",\n  \"createdAt\": 1791677744714\n}"
- 📁 <tmp>/pi-subagents-uid-10304/nested-subagent-events/3f9be6e4-36bc-443c-a84b-4aac5018da1c-f1ca4b04-d631-40eb-bc8f-7069ce89511a
- 📁 <tmp>/pi-subagents-uid-10304/nested-subagent-events/3f9be6e4-36bc-443c-a84b-4aac5018da1c-f1ca4b04-d631-40eb-bc8f-7069ce89511a/controls
- 📁 <tmp>/pi-subagents-uid-10304/nested-subagent-events/3f9be6e4-36bc-443c-a84b-4aac5018da1c-f1ca4b04-d631-40eb-bc8f-7069ce89511a/events
- 📄 <tmp>/pi-subagents-uid-10304/nested-subagent-events/3f9be6e4-36bc-443c-a84b-4aac5018da1c-f1ca4b04-d631-40eb-bc8f-7069ce89511a/route.json (148B) head="{\n  \"rootRunId\": \"3f9be6e4-36bc-443c-a84b-4aac5018da1c\",\n  \"capabilityToken\": \"f1ca4b04-d631-40eb-bc8f-7069ce89511a\",\n  \"createdAt\": 1791681196090\n}"
- 📁 <tmp>/pi-subagents-uid-10304/nested-subagent-events/5133c329-39d8-46f0-836e-e8dabf03bd74-8edb55c5-800c-47aa-83ec-e8ac099dbc07
- 📁 <tmp>/pi-subagents-uid-10304/nested-subagent-events/5133c329-39d8-46f0-836e-e8dabf03bd74-8edb55c5-800c-47aa-83ec-e8ac099dbc07/controls

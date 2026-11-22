# RPC readiness diagnostic candidate

**FACT**: `readiness-candidate-v2.patch` is an isolated candidate against the lifecycle baseline in `READINESS-PATCH-VERIFY.json`. `git -c core.autocrlf=false apply --check` and an isolated apply produced matching post-images. The earlier `readiness-candidate.patch` did not reproduce exact post-images with the machine's default line-ending configuration.

**FACT**: The candidate leaves process state separate from readiness: an asynchronous, generation-bound `get_state` probe marks checking, ready or unresponsive; stop and process exit cancel its retry timer and mark offline. It does not declare the process dead when RPC is unresponsive. The engine page reports connection state and the signature bar no longer labels a merely running process as ready.

**FACT**: `READINESS-TESTS.json` links a successful static analysis and 35 host tests, including a real EngineService subprocess with a controlled JSONL responder and a synchronous-stop race. `red.log` is the earlier failing exploratory test, while the final test corrects an invalid dynamic enum-name access.

**UNKNOWN**: No final build, device, UI screenshot, long-running background overhead, or complete integration suite is established here. This patch must be reviewed and tested with the final candidate before acceptance.

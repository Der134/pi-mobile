# Request-driven readiness candidate after review

**FACT**: `readiness-candidate-v6.patch` is an isolated candidate against the lifecycle baseline. `READINESS-PATCH-VERIFY.json` binds original and resulting bytes and records the isolated apply check; `SOURCE-COMPARISON.json` binds the source, runtime fixtures and lock files before and after the final test run.

**FACT**: `READINESS-TESTS.json` records `No issues found!` and 53 host tests. The previous r5 analyzer reported one informational issue despite exit 0; that evidence is retained in `../request-driven-r5/` and the final check additionally requires the clean text. The Flutter external package cache was not individually byte-frozen.

**FACT**: Earlier response failure and wrong-command cases, and reentrant foreground checking, are reproduced in `../review-r4-red.log` and pass in `../review-r4-green.log`. The candidate distinguishes a failed or malformed `get_state` response from a timeout, reserves an in-flight probe before notifying observers, and preserves generation and request order. Earlier red/green records cover synchronous stop, a late old-generation response, request ordering, real resume/reconcile pairing, and foreground/background transitions.

**FACT**: A successful check does not start fixed idle polling. A timed-out business request triggers one bounded `get_state` check instead of treating the business timeout itself as a connectivity failure. Failed checks are retried while the app is foreground; scheduled retries stop in background. Resuming and reconcile share a check. The UI calls a successful check the last successful connection.

**INFERENCE**: The retired periodic design could show a stale ready result for approximately 15 seconds plus a 30-second timeout when timers run on schedule. This candidate instead does not actively detect a later idle failure until another request or foreground check; the displayed result is historical and can age indefinitely.

**UNKNOWN**: Final APK, device behavior, screen layout, full product suite and measured energy consumption are not established. The status and retry behavior in a real Android process remain to be verified.

# Request-driven RPC status candidate

**FACT**: `readiness-candidate-v3.patch` targets the frozen lifecycle baseline. `READINESS-PATCH-VERIFY.json` records the complete source and resulting hashes, and isolated check/apply reproduced all post-images. It remains an unaccepted candidate.

**FACT**: The engine checks connectivity at startup and when returning to the foreground. Once a check succeeds, it does not poll periodically while idle. An actual `get_state` timeout marks the connection unresponsive and schedules a foreground retry; backgrounding cancels the scheduled retry. A successful later request supersedes an older probe by epoch. The screen labels a successful observation as the most recent successful connection, rather than claiming current readiness.

**FACT**: `READINESS-TESTS.json` records successful static analysis and 44 host tests. Additional original evidence in the parent directory includes `listener-red.log` / `listener-green.log` for the two synchronous-stop timer bugs, `stale-generation.log` for an old-generation late frame, `driven-red.log` / `driven-green.log` for idle/background checks, and `epoch-green.log` for a newer success surviving an older probe timeout.

**INFERENCE**: In the retired periodic candidate, a subsequent stall could remain labelled ready for approximately the 15-second delay plus the 30-second request timeout, assuming the scheduler runs on time. Under this request-driven candidate, an idle engine can remain labelled with the *last* successful observation indefinitely until another check occurs; this is a historical observation, not a guarantee of current availability.

**UNKNOWN**: This directory does not establish final build/device behavior, actual screen layout, end-to-end UI acceptance, measured power consumption, or the complete integration suite. Retry attempts continue while an engine is unresponsive and the app remains in the foreground; measured resource and power cost remain open.

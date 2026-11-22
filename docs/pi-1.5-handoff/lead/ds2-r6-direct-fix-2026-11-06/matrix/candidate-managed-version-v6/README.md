# Managed-tool probe diagnostic candidate v6

**FACT**: This directory contains diagnostic lens assets bound to the lifecycle integration APK identified in `PACKAGE-VERIFY.json`. It is not a release or device acceptance. The only changed archive member is `npm/node_modules/pi-lens/dist/index.js`.

**FACT**: In the App's direct Android engine process, the candidate checks the two fixed managed TypeScript tools against the 139 fixed tool files, rejects unlisted files, binds the plugin and tools to the same canonical private root, and verifies the two native-tool links and their target hash. It reads files asynchronously in chunks and rechecks file identities. Other process and tool paths keep the existing version probe.

**FACT**: `managed-candidate-results.json` records the actual frozen plugin's Windows-host entry: the original invokes the version subprocess, while the candidate returns the same managed paths without that subprocess. It records extra-file, existing-file and cache-after-modification rejection, failure-to-success metadata, timers and RSS. The host process impersonates only the Android platform branch; POSIX identity and genuine Android links are not established by that experiment. Windows symlink creation was denied with error 1314.

**FACT**: `managed-race-results.json` records a controlled modification of a previously hashed file while remaining entries are checked: v4 incorrectly accepts; v6 rejects. `unmanaged-results.json` records that both original and v6 retain the real non-Android Node version probe.

**UNKNOWN**: Real Android correct-link and rejection behavior, real LSP startup, memory/latency on devices and phone/tablet acceptance need direct observations. Checks reduce but do not eliminate concurrent same-UID mutation between the final check and execution.

# Source/APK checker narrow correction

**FACT**: The original sealed DS5 checker and delivery are unchanged. The patch targets only `scripts/verify_final_apk.py`. Source SHA256 is recorded in `evidence/CHECKER-TESTS.json`; patch `9a40be9aa454d895548a9868ac4efb3b4304437a4fe452dc3b7dcd4598df882c` applied after a successful `git apply --check`. Its after-image matches `verify_final_apk.py` byte for byte, SHA256 `70a1c49e84ee2011bf1c352e572001ade0f376adf1dc30d958cb3fdc26574622`.

Changes:

1. Require expected certificate and assetVersion at invocation; omission is an argument error (exit 2).
2. Reject nonzero aapt status even if it emitted apparently usable identity text. Require the complete single expected signer list rather than merely finding an expected signer among others.
3. Bind all five source engine/lens assets, including `lens-assets-manifest.json`, and the three checked-in engine native libraries `libnode.so`, `libbash.so`, `libast_grep.so`. Each is compared with its corresponding APK member; no comparison with the device is implied. Duplicate APK names and missing members/source files fail.
4. Rename `threeWayBinding` to `sourceApkBinding` (assets plus nativeLibraries). No third observation is invented.

**FACT**: The 20-case matrix passed. Two real positive executions (before and after mutations) verified the actual provisional APK with real SDK aapt/apksigner, five source asset bindings and three source native bindings. Wrong package, versionCode, certificate, assetVersion and changed npm bytes failed with their specific reasons. Missing expected certificate/assetVersion rejected before checks. Lens-manifest and each of three native-byte mutations passed under the original checker and failed under the corrected checker; original no-certificate invocation also passed. These are real APK/source tests, with mutations restricted to the owned D tree.

**FACT**: The aapt exit-status red/green uses an explicitly injected fault: real aapt is executed and its actual stdout retained; only the returned status passed to the checker is changed from 0 to 7. The old checker accepts, the corrected checker fails specifically with `aapt badging failed`. Its `.injected.json` files distinguish this controlled branch test from a natural aapt failure. It does not count as a natural SDK error observation.

**FACT**: Positive source inputs come from DS5's two asset17 after-images and FINAL16 source ZIP's npm/lens assets, lens manifest and three native files. They are not extracted from the tested APK. `sourceInputs` records every input's full SHA256 and size. All eight source files were restored exactly after negatives; sealed checker and DS5 manifest hashes remain unchanged.

**FACT**: All invocations use the project D entry; the actual child temporary-file probe landed under `D:\PiAndroidTemp\temp`. The unique task root was `D:\PiAndroidTemp\workspaces\leader-ds5-checker-2da5719a65a84e82871a8a7d875872f1`. Evidence was copied durably before native PowerShell deletion by that exact path, then directory absence verified (`CLEANUP.json`). The volume change is recorded without attributing concurrent activity. No build, device operation, model request, credentials or ACL operation occurred.

**UNKNOWN**: This correction does not prove a final signed release, Android installation, runtime/tool execution, upgrade recovery, package-wide license closure or device identity. Generated Flutter/JNI libraries outside the three checked-in engine natives are not source-bound here. A release build that deliberately transforms these three native inputs must supply the actual frozen post-transform inputs and prove that transformation separately; this checker will not silently accept different bytes.

Independent rerun (creates a new unique D tree and preserves prior evidence):

```powershell
& 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/Use-ProjectTemp.cmd' python -X utf8 -B 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds5-phase-a-review-2026-11-06/independent/checker-fix/run_checks.py'
```

Required read-only inputs are the exact DS5 directory, FINAL16 ZIP and SDK/JDK paths named in the runner and checker. Rerunning records new evidence separately; applying the delivered patch is only for a fresh owned copy that includes DS5's original `scripts/ops.py` companion.

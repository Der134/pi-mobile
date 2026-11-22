# Final checker: input-stability closeout

**FACT**: `files/scripts/verify_final_apk.py` is the cumulative candidate, SHA256 `2c7a0414013e5adf2669711e824f745a85c7d7df81bf5157f3bcc34b24a3395f` (9,225 B). `patches/verify-final-apk.patch` applies to the original sealed DS5 `scripts/verify_final_apk.py`, SHA256 `1412cb9feea01f129abe2928e3a08c6fe81d50668dbb30ef32f79d29a0e8b1bc`. Both check and apply exited 0; applied after-image was compared byte for byte with the candidate. The original `ops.py` companion was copied unchanged. The earlier `independent/checker-fix/` evidence tree was not modified.

**FACT**: The final gate rereads the APK and every successfully read source binding (five assets plus three native libraries) before computing PASS. `finalInputRecheck` preserves the first hashes/sizes and records the final hashes/sizes or the actual file-access error. Changed input fails with `input changed during checks: <label>`; disappeared/unreadable input fails with `input unavailable during final recheck: <label>`. The original `apkFile` and asset/native source hashes remain intact.

**FACT**: `LATEST.json` points to the eight-case final-candidate run. Two real positive runs used the actual DS5 provisional APK copied into the unique owned D tree and source bytes assembled from DS5 after-images plus FINAL16 ZIP, not from the tested APK. Six late-change tests covered APK, engine manifest and native library, with a rewrite and a disappearance for each. Every case had nine recheck records and the correct first APK hash. Each negative exited 1 for its exact target reason; first target hashes were also independently checked against the injection event. All source/APK bytes were restored and the sealed APK hash remained unchanged.

**FACT**: Fault timing is explicit: the test hook acts immediately before the candidate's final `sha_file` read, after real aapt, real apksigner and archive/source binding checks. It modifies/removes only the D-owned copy. For the APK this is its second `sha_file` invocation; for source inputs this is their first file-hash invocation because the earlier binding hashes already-read bytes. Per-case `.injection.json` records initial/final hashes, size, action and time. These are controlled race tests, not a claim that a natural external mutation was observed.

**FACT**: All eight final tests passed; no build, device, model, real credential or ACL operation was performed. Native PowerShell deleted only `D:\PiAndroidTemp\workspaces\leader-checker-final-ab647ba958ec4047b213741a4017913d` after the evidence copy, and absence was verified. Cleanup stdout/stderr and owner record are preserved.

**UNKNOWN**: The first final-run cleanup did not sample free space before deletion, so its reclaimed-space delta cannot be established. Its cleanup metadata says so; the runner now samples both sides for future reruns without attributing concurrent volume activity. This does not affect observed directory absence. No additional test run is claimed for this recorder-only change.

**UNKNOWN**: End-of-check rereads detect the demonstrated changes and disappearances; they do not provide an atomic filesystem snapshot or prevent changes after the final observation. Final artifact custody still requires the enclosing frozen-manifest and end-of-delivery checks. Device runtime, final release identity and recovery acceptance remain outside this checker.

Rerun the eight final tests into a new owned D root and a new evidence directory:

```powershell
& 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/Use-ProjectTemp.cmd' python -X utf8 -B 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds5-phase-a-review-2026-11-06/checks/checker-final/run_final.py'
```

**FACT**: Earlier 20-case evidence applies to the preceding narrow after-image `70a1c49e...`; those 20 cases were not repeated for this final candidate. Final-candidate execution is exactly the eight cases above.

# DS5 Stage A independent artifact checks

**FACT**: `verify_ds5.py` was executed through `Use-ProjectTemp.cmd`; `RESULT.json` records the child environment and direct archive reads. It performs no extraction, build, model request, device command or installation. No task temporary tree was needed.

**FACT**: DS5 manifest SHA256 is `aa875c83e739c35a00baaaf701955b1df32d8358739eb5bd31e50deaa4c7c4f2`. Both reads matched 191/191 listed files, 213,414,786 listed bytes. Disk total is 193 files; only `SHA256.json` and `DELIVERY-VALIDATION.json` are unlisted, as declared. DS-R-04 manifest `d047bb0a6b9564b86fddc77156633bbbe576e2be7fd20b0c364c98904cb060a2` matched 32/32 twice (33 disk files including its manifest).

**FACT**: Provisional APK `11a781eade3e504d7453637524f7800eebc9040b595de0ae2d4363cabdc5307f` has 644 members, clean ZIP CRC, no duplicate names and only `arm64-v8a`. Direct aapt output identifies `com.pipocket.pipoc.ds5precheck.debug`, versionCode 253, versionName `1.4.4-debug`. Direct apksigner verification exits 0 and records one Android Debug signer with SHA256 `b6cde0ba10e046583dd2d7de3457f94e93017c04dba47b5a18dbec23f2e7ffc3`. The raw stdout/stderr files are alongside this report.

**FACT**: APK pi.tgz is exactly provisional asset17 `74b423ee11749049bf69b7cfd92d21929557286077f16f4ac5010b2b1b48b749`; its 6,422 regular files have no traversal, duplicate, symlink or special members. Compared with source16: six changed paths, five added bundle chunks, five removed chunks and 6,411 unchanged files. Its 82 bundle files equal DS4's `ddbd6a225e4132d478063864795819375137982d55d8a7449a7a23d453aacf87` archive byte for byte. Npm remains source16 and contains 15,529 files plus 1,757 directories (17,286 total), with no duplicate/unsafe/special members. Lens tgz, lens manifest and native `libast_grep.so` also match source16. These prove asset composition, not device execution.

**FACT**: DS-R P3-02 has an exact explanation. DS5 `SOURCE-MANIFEST.tsv` records 622 source files, each matching the sealed ZIP's bytes and size. All recorded extracted-Windows modes are `0666`. The actual TSV bytes use CRLF and hash to `ba95f09f4ae5747cdc476ed95f6ed9fd5c1ecc9e30cab3b4783ce79e149a289e`; the script computes its tree hash before Windows text-file newline conversion. Decoding the TSV, applying `splitlines()`, joining with LF and appending one final LF reproduces `e9d63fc9b508f0d763c89a6e22c1d65c919d999b1c7ffa84bad8cf25acd9a51c` exactly. This is a fingerprint of the recorded extracted Windows tree; substituting ZIP external_attr modes is a different recipe. `RESULT.json` includes a separately recomputable file-map digest independent of modes.

**FACT**: The local archived formal release APK `ca0176ef4d3b2f433b6ae5d317615184b3e20428d434d26d04719dd469d74bf7` contains `{assetVersion:12, piVersion:"1.3.0"}`, manifest SHA256 `58b23097d92ce212e3626a0df7980665eb28ba975427c620ec967cc2be7984a4`. See `LOCAL-RELEASE-MANIFEST.json`. This is not the source16 baseline and does not establish the current installed tablet identity.

**UNKNOWN**: Build and repack experiments were not rerun here; raw worker evidence and their output bindings were checked. No runtime/tool functionality, actual device identity, upgrade recovery or final release acceptance follows from this artifact review. Parent leader separately handles the incorrect lower-version/uninstall recovery plan; DS-R's earlier no-P2 statement must not be read as acceptance of that plan.

Rerun only this read-only verification:

```powershell
& 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/Use-ProjectTemp.cmd' python -X utf8 -B 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds5-phase-a-review-2026-11-06/independent/verify_ds5.py'
```

**FACT**: That command writes only this independent evidence directory. It requires the original DS5, DS-R-04, FINAL16 and DS4 paths, Python, SDK build-tools 36.0.0 and JDK22 referenced by the script; it does not reconstruct missing inputs. All worker sealed inputs remain read-only.

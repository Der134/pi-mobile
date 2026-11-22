# DS3-R2 tests (reproducible)

Host-only; never touches a device and never makes a real model call.

## Rebuild and run

1. Extract the sealed candidate-script-source.zip
   (SHA256 37aeed0d5450afa9d41016414a1586eb6eee902303083c464e884253391356fd) to
   <scratch>/work/.
2. Apply patches/DS3-R2-baseline-narrow.patch then
   patches/DS3-R2-lifecycle-additions.patch with
   `git -c core.autocrlf=false apply --check` then `apply`.
3. The tree must equal checks/post-image-r2.json file by file.
4. Put this tests/ directory and a sealed R1b tree at <scratch>/r1b/ next to <scratch>/work/.
   Then:
   - python -B tests/repro_r2.py --tree <scratch>/r1b --kind r1b --out reds-before.json
   - python -B tests/repro_r2.py --tree <scratch>/work --kind r2 --out reds-after.json
   - python -B tests/run_negatives.py <scratch>/work <negatives.json>
   - python -B tests/run_cli_suite_r2.py   (cross-process CLI + breakpoints; SIMULATED)
   - node tests/faux-metadata-check.mjs <new-log-dir>       (9 checks)
   - node tests/faux-equivalence-check.mjs <new-dir>        (10/10 byte identity vs original)
   - python -B tests/phase_crash_driver.py <cfg> <world> <tag>  (used by the crash test)

Expected: reds-before 14/14 with 6 defect reproductions; reds-after 16/16 with 0 defects;
negatives 37/37; CLI suite 41/41; faux metadata 9/9; equivalence 10/10.
SIMULATED labels are never device evidence, and host approvals are protocol simulations,
not a real human visual review.

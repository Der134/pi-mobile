# DS3-R1 tests (reproducible)

All tests are host-only; they never touch a device and never make a real model call.

## Rebuild the patched tree from the sealed baseline

1. Extract the sealed `candidate-script-source.zip`
   (SHA256 37aeed0d5450afa9d41016414a1586eb6eee902303083c464e884253391356fd) to
   `<scratch>/work/`.
2. From `<scratch>/work/`, apply `patches/DS3-R1-baseline-narrow.patch`
   then `patches/DS3-R1-lifecycle-additions.patch` with
   `git -c core.autocrlf=false apply --check` then `apply`.
3. The result must equal `checks/post-image.json` file by file.

## Run

Place this `tests/` directory next to `work/` inside `<scratch>/`
(the scripts use the parent directory's `work/`), then:

- `python -B tests/repro_reds.py --tree <scratch>/sealed --out reds-before.json`
  (sealed = baseline + the old additive lifecycle files, unpatched) and
  `--tree <scratch>/work --out reds-after.json`.
- `python -B tests/run_negatives.py <scratch>/work <out.json>` — sealed 37 negatives.
- `python -B tests/run_cli_suite.py` — cross-process CLI C/D/E positive + negative
  runs through the real CLI with the file-backed scripted transport (SIMULATED).
- `node tests/faux-metadata-check.mjs <new-log-dir>` — real invocation of the
  derived controlled faux server; checks the derived metadata and the absence of
  request/response bodies and credentials.

Expected results: `checks/reds-before.json` 9/9 defects, `checks/reds-after.json`
0/9, `checks/negatives-37.json` 37/37, `checks/cli-suite.json` 50/50,
`checks/faux-metadata-check.json` 10/10. The SIMULATED label is never device evidence.

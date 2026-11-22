# DS3-after-lead16-R2

Host-side delivery for the R2 rework of the DS3 lifecycle script (C truncation stages,
D background/resume, E engine identity). It is NOT device evidence.

Facts: sealed 37ae baseline + two cumulative patches -> 51-file post-image (checks/
post-image-r2.json, tree sha in checks/final-verification.json); leader repro reproduced
then fixed; 37/37 sealed negatives; 41/41 cross-process CLI checks; 9/9 faux metadata;
10/10 original-vs-derived response byte identity; reds 14/14 before (6 defects) -> 16/16
after (0 defects).

Read: docs/REPORT.md (what changed and why), docs/OPEN-ITEMS.json (device C/D/E, early
truncation OPEN items, stale frame, subagent, 512K, real human visual review),
docs/DS6-RUNBOOK-R2.md (device execution), docs/TESTS-README.md (reproduction).

Verify: python -B tests/verify_hashes.py . (or any sha256 tool) against SHA256.json;
all numbers in docs/REPORT.md trace to checks/*.json and logs/.

The device closure is DS6's: no device command was executed here, host approvals are
protocol simulations, and SIMULATED results are never device PASS.

# Independent DS3-R2 host test audit

FACT: This directory contains this review's own SIMULATED host reports, Python CLI stdout/stderr and counterexample drivers. No device, ADB or network test was run. It does not close device acceptance.

FACT: The copied product tree matched all 51 entries in the sealed post-image manifest. The reviewed CLI suite and phase driver matched the sealed test bytes. The original CLI suite was run unchanged: exit 0, 41/41 checks, empty stderr (audit-suite-run.json and cli-suite-r2.json).

FACT: The leader directory-only patch passed git apply --check and apply, both exit 0. Its post-image exactly matched repro_r2-corrected.py, SHA256 a35a7f5b15bb9640c4e0b9316492fe71223f8a0e2cbb4dc006925ffc58eba19a. The corrected repro ran as __main__ with the actual r2 arguments: exit 0, 16/16 expectations. An audit hook guarded filesystem operations against the old task root. There were zero old-root attempts; the corrected source contained no old-root literal. The sentinel remained SHA256 b5eaa26da4877997030131df66942156f9b9406b6252696681a8207cfdb95487; no same-phase temporary child remained.

FACT: The phase driver test has a demonstrated false positive. Normal resume reached PAUSED_FOR_VISUAL_REVIEW / exit 3 at phaseIndex 6, with D3-D6 PASS and pending D-resumed-terminal. Changing only the resumed CLI tag to a foreign run made the actual new CLI process return BLOCKED / exit 4 before progress: phaseIndex 2 and no completed phases. All four original driver checks still passed (audit-cli-driver-gap.json).

INFERENCE: Add driver exit=0, resumed status=PAUSED_FOR_VISUAL_REVIEW / exit=3, D3-D6 completion, D7 pause and phaseIndex=6 assertions. The four no-resend assertions remain necessary.

FACT: phase_crash_driver.py calls preflight and _send_mode directly, then exits normally. It stages a restart boundary after the full send method returns. It does not demonstrate forced process death or the earlier persisted-send-only recovery branch.

UNKNOWN: The driver subprocess's stdout was not captured by the original test report; this archive does not invent a raw command log for that subprocess. The resume CLI argv and raw stdout/stderr are recorded. Fixture metadata and response equivalence were reviewed separately and are not network reruns from this audit.

FACT: Original sealed inputs were not changed. Product-source restoration was copied read-only from another independent review and independently checked against all sealed post-image hashes; baseline extraction was not repeated here.

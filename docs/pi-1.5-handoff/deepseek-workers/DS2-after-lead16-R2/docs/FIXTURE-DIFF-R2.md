# Final matrix fixture archive + exact diff (DS2 R2)

**FACT**: the fixture actually pushed to the device in R1 was `matrix-faux-pre.ts` (11,755 bytes, sha256 `8ea6f4c51a9bae5f23cabeb32892a69dffd73aaf9b795201828a12ea28ec3fe7`). The old D workspace still existed (its deletion had been refused); it was read **read-only**, its on-disk copy being 11,971 bytes with 216 CRLF pairs.

**FACT**: CRLF→LF normalisation reproduces the pushed bytes exactly — normalized 11755 B / sha256 `8ea6f4c51a9bae5f23cabeb32892a69dffd73aaf9b795201828a12ea28ec3fe7` equals the pushed sha `8ea6f4c51a9bae5f23cabeb32892a69dffd73aaf9b795201828a12ea28ec3fe7` (`normalizedMatchesPushed=true`).

**FACT**: diff against the original `matrix-faux.ts` (`3b8f43f2…`, 11,022 B) is 11 added lines and nothing else: a `session_start` block that calls the public extension API `pi.setActiveTools([...])` and logs a `pre_activation` event. No phase, assertion, threshold or tool name was removed or weakened (`diffLines=26`, all additions inside the existing `session_start` handler).

**FACT**: the archived normalised file is `patches/matrix-faux-r1-adapted.ts` and the diff is `patches/matrix-faux-r1.diff`.

**INFERENCE**: this adaptation is a *harness* workaround for the mid-run activation stall, not evidence that lazy mid-run activation works. R2 therefore re-runs the unmodified fixture to reproduce and diagnose the stall (see REPORT.md).

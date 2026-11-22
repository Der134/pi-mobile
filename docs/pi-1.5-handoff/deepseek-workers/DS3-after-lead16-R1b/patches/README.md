# DS3-R1 patches

Apply order on a fresh extraction of the sealed baseline
candidate-script-source.zip (SHA256 37aeed0d5450afa9d41016414a1586eb6eee902303083c464e884253391356fd):

1. DS3-R1-baseline-narrow.patch — narrow fixes to 6 existing sealed script files
   (cases.py, device.py, expectations.py, fakeworld.py, layout.py, session_probe.py).
2. DS3-R1-lifecycle-additions.patch — new files: C/D/E lifecycle cases, CLI, process
   identity, derived faux-server copy, disconnect contract, fixture type map,
   R1 config sample.

Both patches were verified with:

    git -c core.autocrlf=false apply --check <patch>
    git -c core.autocrlf=false apply <patch>

on a fresh extraction of the sealed zip; the resulting tree is byte-identical to the
isolated work tree used for all tests, twice (deterministic). See
checks/patch-verification.json for the hashes and the file lists.

Do not apply these patches over a tree that already contains other cumulative
patches; they target the exact 37ae baseline.

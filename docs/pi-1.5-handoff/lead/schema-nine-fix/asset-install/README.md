# Real Dart installation probe

FACT: `asset-install-probe.dart` imports the real shared `engine_asset_transaction.dart` read-only and runs with the existing App package configuration. Source/config/archive SHA256 and sizes are in `INPUTS.json`; actual Dart invocation, exit 0 and elapsed time are in `COMMAND.json` and raw stdout/stderr.

FACT: A new, isolated support fixture installs the original W3 pi 1.5.0 / assetVersion 13 archive, then candidate pi 1.5.0 / assetVersion 14, with the unchanged shared npm archive. Both correct versions return `isBundleInstalled=true`, opposite versions are rejected, and both synthetic pi-home files stay byte-identical after each transaction. Source: `DART-INSTALL.json`.

FACT: All 50 installed schema-package files match the candidate archive verification. All 45 runtime JavaScript files also match the runtime tree and provenance; the installed patch sidecar matches the runtime, archive and provenance. Source: `INSTALLED-VERIFICATION.json`. Three critical files were copied directly from the installed tree into `installed-files/`.

FACT: The primary script and `run-probe.py` reproduce the two real archive installations in a fresh fixture; `verify-installed-package.py` adds the full 50-file package verification. Run the primary test before the verification script; the fixture must not exist before the primary run. The input asset-verification file existed before the archives were read. All input hashes stayed unchanged during this probe.

UNKNOWN: This Windows host result does not verify Android extraction, device lifecycle, signed APK installation, or user data migration. Those require final device/package evidence.


import re, json
from pathlib import Path
ROOT = Path(r'D:/PiAndroidTemp/workspaces/DS1-after-lead16-R1-20261106-045537')
src = ROOT/'repo/app/test/host/leader_settings_closeout_test.dart'
dst = ROOT/'repo/app/test/host/ds1_r1_real_pair_probe_test.dart'
text = src.read_text(encoding='utf-8')
old = "  }, timeout: const Timeout(Duration(seconds: 120)));"
assert text.count(old) == 1, text.count(old)
new = "  }, timeout: Timeout(Duration(seconds: int.tryParse(Platform.environment['DS1_ISO_BUDGET_SEC'] ?? '') ?? 120)));"
text2 = text.replace(old, new)
header = ("// PROBE COPY (DS1-after-lead16-R1): identical to app/test/host/leader_settings_closeout_test.dart\n"
          "// except that the first case's own budget comes from DS1_ISO_BUDGET_SEC so the real asset16\n"
          "// install can be made to outlive its budget in seconds instead of minutes. No assertion changed.\n"
          "// This is framework-timing evidence with the real product path, not a device or performance result.\n")
text2 = header + text2
dst.write_text(text2, encoding='utf-8')
assert 'DS1_ISO_BUDGET_SEC' in dst.read_text(encoding='utf-8')
rec = {'source': str(src).replace('\\','/'), 'probeCopy': str(dst).replace('\\','/'),
       'seam': "first case timeout: const 120 s -> Timeout(DS1_ISO_BUDGET_SEC or 120 s)",
       'assertionsChanged': False, 'bytes': dst.stat().st_size}
(ROOT/'checks'/'REAL-PAIR-PROBE.json').write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps(rec, ensure_ascii=False))

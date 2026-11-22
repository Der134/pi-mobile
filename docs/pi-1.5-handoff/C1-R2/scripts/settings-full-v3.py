from run import *
s=(ROOT/'settings-smoke.py').read_text(encoding='utf-8-sig').replace("'settings-host-smoke'","'settings-host-full-v3'").replace("C1_R2_SUPPORT=str(ROOT/'runtime/settings-support'),CI='true'", "C1_R2_SUPPORT=str(ROOT/'runtime/settings-support-full-v3'),C1_R2_EVIDENCE=str(OUT/'settings-manager-v3'),CI='true'")
exec(s)

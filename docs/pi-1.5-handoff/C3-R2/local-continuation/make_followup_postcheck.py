import pathlib
out=pathlib.Path(__file__).parent
s=(out/'verify_phone_after.py').read_text(encoding='utf8')
s=s.replace("out=pathlib.Path(__file__).parent/'phone-case-ime-fixed'","out=pathlib.Path(__file__).parent/'phone-case-followup'")
s=s.replace("('W4-CHILD-OK','parent done','3837e69b','完成','失败')","('W4-CHILD-OK','parent done','background acknowledged','完成','失败')")
(out/'verify_phone_followup_after.py').write_text(s,encoding='utf8')

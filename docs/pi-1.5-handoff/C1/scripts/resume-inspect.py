from run import *
print('input_count',len(json.loads((OUT/'INPUTS.json').read_text())))
print('W4 raw',json.dumps(json.loads((OUT/'W4-RAW-RECHECK.json').read_text()),ensure_ascii=False)[:5000])
print('oauth', (OUT/'oauth/boundary.json').read_text())
print('i-decode',(OUT/'i/independent-decode.json').read_text())

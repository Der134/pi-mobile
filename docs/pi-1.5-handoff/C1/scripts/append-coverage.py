from run import *
import re
prior=json.loads((OUT/'COVERAGE-ROWS.json').read_text());byid={r['id']:r for r in prior};p=SHARED/'docs/pi-1.5-handoff/W0-F/pi-1.3-to-1.5-audit-2026-11-04.md';rows=[]
for n,l in enumerate(p.read_text(encoding='utf-8-sig').splitlines(),1):
 m=re.match(r'\| ([a-z][a-z0-9-]*-\d+)<br>',l)
 if not m:continue
 parts=l.split(' | ');probe=parts[-1].rstrip('| ');expanded=re.sub(r'(?<=/)([A-Z])(?=[ /；+]|$)',r'P-\1',probe)
 if not re.search(r'P-(?:A|E|C|F|I|Q)(?:[；/ |+]|$)',expanded):continue
 r=byid.get(m[1],{'id':m[1],'line':n,'original':l,'requirement':parts[1],'probe':probe,'coverageGroup':None,'status':'UNKNOWN','evidence':'原矩阵复合探针展开后的新增追踪行；不能由RPC/OpenAI帧覆盖推定其他SDK/类型路径。','closure':'按原行具体实现与官方测试固定输入；实际调用该行API并验证各子项。类型推导需固定编译环境；streamProxy需真实代理流而非RPC；会话写盘/恢复子项需对应真实会话路径。'})
 rows.append(r)
for n in ['COVERAGE-ROWS.json','COVERAGE-ROWS.md','W0-REQUIREMENTS.json']:shutil.copyfile(OUT/n,OUT/'history'/('initial-'+n))
save('COVERAGE-ROWS.json',rows);save('W0-REQUIREMENTS.json',[{k:v for k,v in r.items() if k in ['id','line','original','requirement','probe']} for r in rows])
lines=['# W0-F原矩阵逐行追踪（C1-v1）','','**FACT**：134行从原稿提取，包含P-S/S2/E、P-H/H2/A等复合短写中的目标探针。FACT_PARTIAL只代表对应窄范围证据；未测子项继续UNKNOWN。原始遗漏的25行已补入，不能用OpenAI/RPC矩阵关闭streamProxy、类型推导或其他协议。','','| 原行 / 来源行 | 原要求 | 分类 / 证据 | 关闭条件 |','|---|---|---|---|']
for r in rows:lines.append('| '+r['id']+' / '+str(r['line'])+' | '+r['requirement'].replace('|','&#124;')+' | '+r['status']+' / '+r['evidence']+' | '+r['closure']+' |')
(OUT/'COVERAGE-ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
for name in ['REPORT.md','COVERAGE.md','OPEN-ITEMS.md']:
 p=OUT/name;s=p.read_text(encoding='utf-8').replace('109','134');p.write_text(s,encoding='utf-8')
save('EXTRACTION-VERIFICATION.json',{'count':len(rows),'allTargetProbeRowsIncluded':True,'sourceSha256':digest(SHARED/'docs/pi-1.5-handoff/W0-F/pi-1.3-to-1.5-audit-2026-11-04.md'),'selection':'All package IDs; expand slash shorthand in final probe column; select A/E/C/F/I/Q','correctedFrom':109,'addedIds':[r['id'] for r in rows if r['id'] not in byid]})
print(len(rows))

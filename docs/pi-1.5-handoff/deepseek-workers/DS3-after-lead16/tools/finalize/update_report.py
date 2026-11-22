from pathlib import Path
p=Path(r'F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS3-after-lead16\REPORT.md')
s=p.read_text(encoding='utf8')
a='交付目录 469 文件、约 154.7 MB（含 raw/redacted wire 与失败历史）；SHA256.json 为非自包含清单（不含自身），交付后双读校验。'
b='交付目录约 483 个文件、约 154.9 MB（含 raw/redacted wire 与失败历史）；SHA256.json 为非自包含清单（不含自身），写后双次读取稳定、482/482 文件哈希复算一致（checks/SEAL-VERIFICATION.json）。'
assert a in s, 'count line not found'
s=s.replace(a,b)
a2='- **FACT**：HOST TEMP 清理见 OPERATIONS.jsonl 末行与 checks/cleanup.json；删除对象严格限定我自己创建的 %TEMP%/pipocket-ds3-after-lead16-20261106T0236 解析绝对路径；若策略拒绝即停并保留原因，换壳/改名/拆分重试均禁止。'
b2='- **FACT**：HOST TEMP 清理：一次性原生 Remove-Item 删除前已核验解析路径严格位于系统 TEMP 且等于自有根，结果 outcome=deleted、删除后复读 verifiedAfter=false；记录见 OPERATIONS.jsonl 的 host-temp-cleanup 行与 checks/cleanup.json；未换壳/改名/拆分/重试。'
assert a2 in s, 'cleanup line not found'
s=s.replace(a2,b2)
p.write_text(s,encoding='utf8',newline='')
print('report updated')

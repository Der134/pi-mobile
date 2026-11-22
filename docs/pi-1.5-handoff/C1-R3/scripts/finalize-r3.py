from run import *
for name in ['coverage-r3.py','audit-delivery-r3.py','docs-r3.py']:
 r=run('delivery-'+name[:-3],['python',str(ROOT/name)],ROOT);assert r['exitCode']==0
notes='''
**FACT（收尾回读）**：双仓HEAD均与开工一致，共享App跟踪输入无字节变化。发现4项非主基线证据文件变化：C2模拟器日志/工具矩阵、C3续做报告/变更清单；完整前后hash与当前快照见END-STATE.json和INPUT-DRIFT-COMPARISON.json。不认定写入者，不覆盖这些材料。

**FACT**：C3较新续做记录已有其候选手机局部证据；本轮直接从candidate-source.zip读出的归并器SHA为426bf156e8ccffff887f5683caa9752fdf7148a6bc3a28bb09d184de3183d1c9，与本候选24e216cdbf946eb60dde15bee7b5f6f55444710919107d5243e5d21c89d33391不同，所以不能把其APK运行当成本候选通过。C2的两份Android lens补丁已单独记录完整hash，未应用到C1。

**FACT**：BASELINE-CHAIN.json另存七步check/apply及每步manifest/资产完整hash；final-files仅含逐项核对的七文件，不能以全量覆盖方式混入startup。Dart实际解析的64个包目录、2269个源/元数据/工具文件另存FINAL-DART-DEPENDENCIES.json。
'''
for name in ['REPORT.md','C3-INTERFACE.md']:
 with (OUT/name).open('a',encoding='utf8') as f:f.write(notes)
with (OUT/'TYPES.md').open('a',encoding='utf8') as f:f.write('\n**FACT**：首次目录保留错误解包留下的额外嵌套目录，FINAL-types-node_modules.json如实记录全部文件；它不是有效模块解析路径。新目录使用正常归档布局，实际被解析的@types/node/index.d.ts两处SHA均为9f55299850d4f0921e79b6bf344b47c420ce0f507b9dcf593e532b09ea7eeea1。@types/node实际版本为22.19.19，不按归档顶层目录名猜测补丁版本。\n')
deps=json.loads((OUT/'FINAL-DEPENDENCIES.json').read_text());deps.append({'directory':'Dart package_config resolved sources','manifest':'FINAL-DART-DEPENDENCIES.json','manifestSha256':digest(OUT/'FINAL-DART-DEPENDENCIES.json')});save('FINAL-DEPENDENCIES.json',deps)
binding=json.loads((OUT/'C3-BINDING.json').read_text());binding['comparison']='INPUT-DRIFT-COMPARISON.json';binding['baselineStages']='BASELINE-CHAIN.json';binding['dependencyManifestSha256']=digest(OUT/'FINAL-DEPENDENCIES.json');save('C3-BINDING.json',binding)
rows=json.loads((OUT/'COVERAGE-ROWS.json').read_text(encoding='utf8'))
next(x for x in rows if x['id']=='coding-agent-115')['evidence']+=['reference-r3/description-boundary.json','logs/description-boundary-r3.command.json'];save('COVERAGE-ROWS.json',rows)
for p in ROOT.iterdir():
 if p.is_file() and p.suffix in ['.py','.mjs','.ts'] and ('r3' in p.name or p.name in ['run.py','launch.py','bootstrap-r2.py']):shutil.copyfile(p,OUT/'scripts'/p.name)
print('final documentation and dependencies bound')

import copy,hashlib,json,zipfile
from pathlib import Path
out=Path(__file__).resolve().parent
prior=out.parent/'C4-R1'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
load=lambda p:json.loads(p.read_text(encoding='utf8'))
fixed=load(out.parent/'C1-R5/consumers/FIELD-44.json')
fields=load(prior/'FIELD-44.json')
assert [(r['index'],r['pointer']) for r in fields['rows']]==[(r['index'],r['pointer']) for r in fixed['rows']]
binding=load(out/'hint-fix/APK-BINDING.json')
installed=load(out/'tablet/INSTALLED-LATEST-APK.json')
assert installed['sha256']==binding['sha256']
for stage in ['saved','cleared']:
    assert load(out/('tablet/models-latest-'+stage+'.verify.json'))['semanticEquality']
original=zipfile.ZipFile(out.parent/'C3-R4/final-v2/candidate-source.zip')
final=zipfile.ZipFile(out/'hint-fix/candidate-source.zip')
changes=[];assets=[]
for name in original.namelist():
    if name.endswith('/'):continue
    same=original.read(name)==final.read(name)
    if not same:changes.append(name)
    if name.startswith('app/assets/engine/'):assets.append({'path':name,'sha256':hashlib.sha256(final.read(name)).hexdigest(),'byteEqual':same})
product_changes=[n for n in changes if n.startswith('app/lib/')]
assert set(product_changes)=={'app/lib/ui/providers_page.dart','app/lib/ui/chat_page.dart','app/lib/local_commands.dart'}
assert len(assets)==25 and all(r['byteEqual'] for r in assets)
source_map={'classification':'FACT','baselineSourceSha256':sha(out.parent/'C3-R4/final-v2/candidate-source.zip'),
 'finalSourceSha256':sha(out/'hint-fix/candidate-source.zip'),'changedProductPaths':product_changes,
 'changedExistingTestPaths':[n for n in changes if n.startswith('app/test/')],
 'productFiles':[{'path':n,'sha256':hashlib.sha256(final.read(n)).hexdigest()} for n in product_changes],'assets':assets,
 'finalApkSha256':binding['sha256'],'deviceApkSha256':installed['sha256'],
 'newTests':[n for n in final.namelist() if n not in original.namelist() and not n.endswith('/')],
 'sourceMemberCount':len([n for n in final.namelist() if not n.endswith('/')])}
(out/'FINAL-CONSUMER-BINDING.json').write_text(json.dumps(source_map,indent=2),encoding='utf8')
fields['summary'].update({'mobileCandidateFormVerified':True,'latestComparedSourceSha256':binding['sourceArchiveSha256'],
 'latestComparedApkSha256':binding['sha256'],'relatedLifecycleDefectsSeparatelyReproducedAndFixed':2,
 'inheritedEvidenceBase':'../C4-R1','inheritedFieldListSha256':sha(prior/'FIELD-44.json'),
 'confirmedAppDefectsFromDescriptionCount':0,'guiEditorVerified':False})
for row in fields['rows']:
    row['appPage'].update({'consumer':'Final C4-R2 existing provider form and existing model picker',
      'sourceEvidence':'FINAL-CONSUMER-BINDING.json; ../C4-R1/consumer-audit/REPORT.md; consumer-fix/provider-form-lifecycle.patch',
      'latestSourceArchiveSha256':binding['sourceArchiveSha256'],
      'latestSourceMapping':'Provider form and model picker lifetime fixed; websearch hint corrected. Schema/ref/document/field controls unchanged. 25 engine assets byte equal.',
      'deviceScope':'Latest tablet standalone debug: Base URL save/clear via SettingsManager with full fake models preservation. Model picker display/search/selection has separately scoped evidence. Neither is an independent GUI edit of this schema path.'})
    row['rawJsonEntry']['sourceEvidence']='../C4-R1/consumer-audit/REPORT.md; FINAL-CONSUMER-BINDING.json'
    row['disposition']['unknown']='Exact nested-field GUI/hint support contract and external GUI hover pixels remain unestablished; existing form does not consume schema/ref descriptions.'
    row['disposition']['covered'].append('final existing tablet provider form save/clear preserves full seeded models object; not a dedicated edit of this path')
    row['relatedLifecycleFix']='consumer-fix/ and model-fix/: two independently reproduced existing-page lifetime defects, not inferred from missing description and not counted per path'
    if row['index'] in [2,3,4]:
        row['appPage']['indirectContainerEvidence']='picker-audit/DELTA.json binds earlier display/search/red selection; tablet/latest-picker-verification.json binds final successful selection and SettingsManager reread. Evidence is limited to providers/models/modelOverrides container effects; exact44 does not include name/id scalar rows.'
(out/'FIELD-44.json').write_text(json.dumps(fields,indent=2,ensure_ascii=False),encoding='utf8')
lines=['# C4-R2：44 路径逐项处置','',
 '**FACT**：索引和路径与 C1-R5、冻结 R1 一一相同；1 元字段、21 容器、4 ref、18 标量/联合。完整节点、ref 链、真实语言服务请求结果、文档原行及期望依据见 FIELD-44.json；继承原始证据根为 ../C4-R1。',
 '', '**FACT**：最终 App 仍用静态 ProviderSpec/EnvField/UI 文案；没有 models 原始 JSON 或 schema-aware 移动编辑入口。平板验证现有 OpenAI Base URL 的保存/清空及模型配置保留；没有新增44控件。外部语言服务与生成文档分别列示，不由此宣称 App 消费 schema。',
 '', '**INFERENCE**：下表均处置为固定上游说明限制及现有产品支持边界；推翻条件是具体已支持入口/提示契约及真实缺失复现。独立发现的表单生命周期缺陷单列在 PRODUCT-DIFF.md，不按44行扩计。',
 '', '| 原序号 | schema 路径 | 类别及结构提示 | 文档依据 | 真实消费者结果及处置 |','|---|---|---|---|---|']
for row in fields['rows']:
    obs=row['externalSchemaAwareEditor']['observations']
    hint=json.dumps(row['resolvedHints'],ensure_ascii=False,separators=(',',':')).replace('|','\\|')
    doc=row['generatedReference']['kind']
    desc=f"FACT：App 静态表单无此独立控件；LSP {len(obs)} 位置，实际原响应见JSON。INFERENCE：说明限制/支持边界；UNKNOWN：独立GUI契约及悬浮像素。"
    lines.append(f"| {row['index']} | `{row['pointer']}` | FACT：{row['primaryCategory']}；`{hint}` | FACT：{doc}；原行及父行见JSON | {desc} |")
(out/'FIELD-44.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
rows=load(prior/'TWO-ROWS.json')
for row in rows:
    row['actualAppConsumer'].update({'sourceArchive':'C4-R2/consumer-fix/candidate-source.zip','sourceArchiveSha256':binding['sourceArchiveSha256'],
      'latestComparedSourceArchive':'C4-R2/consumer-fix/candidate-source.zip','latestComparedSourceArchiveSha256':binding['sourceArchiveSha256'],
      'latestConsumerFilesAndEngineAssetsByteEqual':False,'latestComparedApkSha256':binding['sha256'],
      'consumerDelta':'Provider form and model picker lifetime fixed; websearch hint corrected; schema/document/ref controls unchanged; 25 engine assets equal.',
      'tablet':'Actual latest standalone debug save/clear plus picker selection and fake config reread; see INSTALLED-LATEST-APK, models-latest-*, latest-picker-verification.json',
      'tabletBaseSha256':installed['sha256'],'candidateInstall':'C4-R2 authorized standalone debug, device-pulled and hash bound'})
    row['remaining']={'classification':'UNKNOWN','evidenceNeeded':['External GUI hover pixels if required by supported scope','C1 explicit support scope for nested fields; no original table status promotion']}
    row['c1StatusChanged']=False
    row['evidence']=['FIELD-44.json','FIELD-44.md','FINAL-CONSUMER-BINDING.json','PRODUCT-DIFF.md','tablet/models-final-saved.verify.json','tablet/models-final-cleared.verify.json','EXTERNAL-CONSUMER-BINDING.json','../C4-R1/editor-audit/REPORT.md']
(out/'TWO-ROWS.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
(out/'TWO-ROWS.md').write_text('# C4-R2：原编号两行对照\n\n| 原编号/owner | FACT 已核准 | UNKNOWN/待合并 |\n|---|---|---|\n| coding-agent-098 / C1-C4 | 固定生成文档81项及44映射沿用哈希未变证据；最终现有App表单写回/清空保留模型字段 | 嵌套字段支持契约由C1核准；不把生成文档当App消费、不改原FACT_PARTIAL |\n| coding-agent-115 / C1-C4 | 真实VS Code1.144.1语言服务71位置，原始hover/completion/ref结果逐行保留；二次核实服务器/schema字节相同；App静态提示边界及最终页面验证 | 外部GUI悬浮像素未测；不新增移动编辑器、不改原FACT_PARTIAL |\n',encoding='utf8')
print('ASSEMBLED 2 original rows and 44 unchanged paths; final source/APK/assets bound')

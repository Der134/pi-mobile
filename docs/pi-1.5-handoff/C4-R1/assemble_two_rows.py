from pathlib import Path
import hashlib, json

OUT = Path(__file__).resolve().parent
HANDOFF = OUT.parent
source = HANDOFF/'C1-R4/followup-20261105-a1dca478/OPEN-ITEMS.json'
original = json.loads(source.read_text(encoding='utf-8-sig'))
fields = json.loads((OUT/'FIELD-44.json').read_text(encoding='utf-8'))
editor = json.loads((OUT/'editor-audit/EXECUTION.json').read_text(encoding='utf-8'))
latest = json.loads((OUT/'checks/LATEST-V2-BINDING.json').read_text(encoding='utf-8'))
rows = []
for ident in ['coding-agent-098','coding-agent-115']:
    row = next(r for r in original if r['id'] == ident)
    rows.append({
        'id':ident,'owner':'C1 / C4','classification':'FACT',
        'originalStatus':row['status'],'c1StatusChanged':False,
        'requirementVerbatim':row['requirement'],
        'sourceOpenItemsSha256':hashlib.sha256(source.read_bytes()).hexdigest(),
        'schemaSha256':fields['summary']['schemaSha256'],
        'generatedReferenceSha256':fields['summary']['generatedReferenceSha256'],
        'actualAppConsumer':{'entry':'settings -> provider credentials -> catalog -> empty credential/Base URL form; default-model picker is settings, not models.json editor',
            'schemaConsumption':'none in audited source','rawModelsJsonEntry':'not identified; extension multiline dialog has no models/schema association',
            'sourceArchive':'C3-R4/final/candidate-source.zip',
            'sourceArchiveSha256':'d0080c440087f945bf3687206f2f11f8a69ef9a4442da068cea18dfc6b17159e',
            'latestComparedSourceArchive':'C3-R4/final-v2/candidate-source.zip',
            'latestComparedSourceArchiveSha256':latest['latestFrozenSourceSha256'],
            'latestConsumerFilesAndEngineAssetsByteEqual':True,
            'latestComparedApkSha256':latest['latestApkSha256'],
            'tablet':'official 1.4.4/253 pi1.3.0 asset12 read-only form evidence; no save',
            'tabletBaseSha256':'ca0176ef4d3b2f433b6ae5d317615184b3e20428d434d26d04719dd469d74bf7',
            'phone':'not operated by C4','candidateInstall':'refused; no alternative retry'},
        'actualExternalConsumer':{'name':'installed VS Code JSON language service','version':editor['installedVersion'],
            'serverSha256':editor['serverSha256'],'scope':'44 schema paths, 71 ref-expanded instance positions; not GUI screenshot'},
        'observed':('81 top-level provider/model/modelOverride/compat fields have generated rows; 44 special paths map to 12 exact rows/30 parent rows/2 introductions'
                    if ident.endswith('098') else
                    '71 key hovers return contents:[empty string]; 71 target-key completion documents empty; 30 value positions have structural candidates; 9 described controls return descriptions'),
        'classificationDecision':{'classification':'INFERENCE','result':'fixed upstream explanation limitations and existing App support boundary; no 44-App-defect claim',
            'falsifier':'existing supported product entry plus approved exact hint/field contract and real missing-result reproduction'},
        'remaining':{'classification':'UNKNOWN','evidenceNeeded':['candidate mobile field save/reread after install condition and renewed device handoff',
            'GUI editor screenshot if that is part of supported scope','C1 support-scope decision for nested fields; no silent original-table status promotion']},
        'evidence':['FIELD-44.json','FIELD-44.md','consumer-audit/REPORT.md','schema-audit/FULL-FIELD-COVERAGE.json',
            'editor-audit/REPORT.md','editor-audit/raw-protocol.jsonl','tablet/REPORT.md','tablet/CLOSEOUT.json'],
    })
(OUT/'TWO-ROWS.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
lines=['# C1原编号两行回交','',
    '**FACT**：仅生成本C4交接增量，未修改C1任一整表、owner或计数。原R4行内容和status保存在TWO-ROWS.json；C1-R5消费者交接及44条编号均沿用。','',
    '| 原编号 | 固定资产/实际消费者证据 | 处置与剩余边界 |','|---|---|---|']
for row in rows:
    lines.append(f"| {row['id']} | **FACT** {row['observed']}；App既有表单不消费schema/生成文档；正式平板空表单截图已取、无保存。见FIELD-44及各分项REPORT。 | **INFERENCE** 固定资产说明限制与现有App支持边界，不能计44个App错误；**UNKNOWN** 候选设备写回与GUI像素，安装拒绝未重试；原{row['originalStatus']}保留，交C1核准支持范围后合并。 |")
lines += ['', '**FACT**：powerline RPC适配及真实配置跨进程竞态属于原C4功能任务，单列main-task/，不挪入098/115凑数量；宿主、编辑器语言服务、正式平板与未执行候选设备条件分别列证。','']
(OUT/'TWO-ROWS.md').write_text('\n'.join(lines),encoding='utf-8')
print('TWO_ROWS',len(rows),'C1_TABLE_UNCHANGED')
